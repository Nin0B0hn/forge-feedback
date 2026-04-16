# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""GitHub Issues event sink for feedback tickets (BL-140, Phase 1 extension).

Creates a GitHub issue for every feedback ticket, turning the repo's
issue tracker into a durable, searchable, discussion-enabled feedback
inbox. Labels are derived from the ticket type, priority and category
so Claude can triage via ``gh issue list --label triage:pending``.

Design principles
-----------------
- **Settings-free**: accepts token + repo coordinates as arguments. No
  imports from ``app.config.settings``.
- **Best-effort**: every caller must wrap invocations in try/except so a
  GitHub outage never blocks a user submission.
- **Async**: uses httpx.AsyncClient to avoid stalling the FastAPI worker.
- **No side channel**: the GitHub issue number is returned to the caller
  so it can be mirrored into the local ``.claude-inbox`` JSON file.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

import httpx

from velocityadapt_feedback.auth import FeedbackAuthor
from velocityadapt_feedback.schemas import Classification, FeedbackCreate


GITHUB_API = "https://api.github.com"
REQUEST_TIMEOUT_SECONDS = 10.0


@dataclass(frozen=True)
class GitHubTarget:
    """Immutable bundle identifying the destination repository.

    ``repo_full_name`` is ``owner/repo`` as displayed in the GitHub URL.
    ``token`` is a personal access token or fine-grained PAT with
    ``Issues: write`` permission on the target repository.
    """

    repo_full_name: str
    token: str

    def validate(self) -> None:
        if "/" not in self.repo_full_name:
            raise ValueError(
                f"repo_full_name must be 'owner/repo', got {self.repo_full_name!r}"
            )
        if not self.token:
            raise ValueError("GitHub token must not be empty")


# ---------------------------------------------------------------------------
# Body formatting
# ---------------------------------------------------------------------------

def _format_issue_title(payload: FeedbackCreate) -> str:
    type_prefix = {
        "bug": "[BUG]",
        "suggestion": "[IDEA]",
        "question": "[Q]",
    }.get(payload.type.value, "[?]")
    title = payload.title.strip() or "(kein Titel)"
    return f"{type_prefix} {title}"[:250]  # GitHub caps at 256 chars


def _format_issue_body(
    ticket_id: uuid.UUID,
    author: FeedbackAuthor,
    payload: FeedbackCreate,
    classification: Classification,
) -> str:
    author_name = getattr(author, "name", None) or str(author.id)
    tags_str = ", ".join(classification.tags) if classification.tags else "—"

    lines: list[str] = [
        f"**Autor**: {author_name}",
        f"**Typ**: `{payload.type.value}`",
        f"**Prioritaet**: `{classification.priority.value}`",
        f"**Kategorie**: `{classification.category}`",
        f"**Tags**: {tags_str}",
        f"**Ticket-ID**: `{ticket_id}`",
        "",
        "## Beschreibung",
        "",
        payload.description.strip(),
    ]
    if classification.affected_component:
        lines.insert(4, f"**Betroffene Komponente**: `{classification.affected_component}`")
    if classification.reproduction_steps:
        lines.extend([
            "",
            "## Reproduktionsschritte (auto-extrahiert)",
            "",
            classification.reproduction_steps,
        ])
    lines.extend([
        "",
        "---",
        "",
        "_Automatisch erstellt vom VelocityAdapt Feedback-Widget (BL-140). "
        "Bearbeitung erfolgt durch Claude-Triage (BL-143) — siehe "
        "`scripts/claude-inbox.py` und das `triage:pending` Label._",
    ])
    return "\n".join(lines)


def _derive_labels(
    payload: FeedbackCreate, classification: Classification
) -> list[str]:
    labels = [
        f"feedback:{payload.type.value}",
        f"priority:{classification.priority.value}",
        "triage:pending",
    ]
    if classification.category and classification.category != "other":
        labels.append(f"category:{classification.category}")
    return labels


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def create_feedback_issue(
    target: GitHubTarget,
    ticket_id: uuid.UUID,
    author: FeedbackAuthor,
    payload: FeedbackCreate,
    classification: Classification,
    *,
    http_client: httpx.AsyncClient | None = None,
) -> dict:
    """Create a GitHub issue for a new feedback ticket.

    Returns the parsed issue object from the GitHub API response. Raises
    ``httpx.HTTPStatusError`` on non-2xx responses — the caller is
    responsible for swallowing the exception to keep the ticket-create
    request non-blocking.

    A reusable ``http_client`` can be passed in to share the connection
    pool across invocations; otherwise a new short-lived client is used.
    """
    target.validate()

    body = _format_issue_body(ticket_id, author, payload, classification)
    issue_payload = {
        "title": _format_issue_title(payload),
        "body": body,
        "labels": _derive_labels(payload, classification),
    }
    url = f"{GITHUB_API}/repos/{target.repo_full_name}/issues"
    headers = {
        "Authorization": f"Bearer {target.token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    if http_client is not None:
        resp = await http_client.post(
            url, json=issue_payload, headers=headers,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    else:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            resp = await client.post(url, json=issue_payload, headers=headers)

    resp.raise_for_status()
    return resp.json()
