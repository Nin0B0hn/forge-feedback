# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""Post-create pipeline for feedback tickets.

Bundles the file-inbox write and the optional GitHub-issue-sink into a
single async helper that can be called from any context: HTTP request
handlers, agent tools, CLI scripts, background jobs.

All steps are best-effort — a failure in one step never prevents the
next step from running and never raises to the caller.

Usage::

    from velocityadapt_feedback.pipeline import run_post_create_pipeline

    await run_post_create_pipeline(
        ticket_id, author, payload, classification,
        github_repo="velocityadapt/project-docs",
        github_token="ghp_...",
    )
"""

from __future__ import annotations

import json
import logging
import os
import uuid
from pathlib import Path
from typing import Any, Optional

from velocityadapt_feedback.auth import FeedbackAuthor
from velocityadapt_feedback.github_sink import GitHubTarget, create_feedback_issue
from velocityadapt_feedback.inbox import write_inbox_event
from velocityadapt_feedback.schemas import Classification, FeedbackCreate

logger = logging.getLogger(__name__)


async def run_post_create_pipeline(
    ticket_id: uuid.UUID,
    author: FeedbackAuthor,
    payload: FeedbackCreate,
    classification: Classification,
    *,
    github_repo: Optional[str] = None,
    github_token: Optional[str] = None,
    inbox_dir: Optional[str] = None,
) -> dict[str, Any]:
    """Run the full post-create pipeline (inbox + GitHub sink).

    Parameters
    ----------
    ticket_id:
        UUID of the just-created ticket.
    author:
        The ticket author (needs ``.id`` and ``.name``).
    payload:
        The original ``FeedbackCreate`` request body.
    classification:
        The auto-classification result.
    github_repo:
        GitHub ``owner/repo`` for the issue sink. If *None*, falls back
        to the ``FEEDBACK_GITHUB_REPO`` env var. If neither is set, the
        GitHub step is skipped.
    github_token:
        GitHub PAT with ``Issues: Read and write``. If *None*, falls
        back to the ``GITHUB_TOKEN`` env var.
    inbox_dir:
        Override for the file-inbox directory. If *None*, the inbox
        module's auto-detection logic applies (env var or repo-root).

    Returns
    -------
    dict with keys ``inbox_path`` (Path | None) and
    ``github_issue`` (dict | None).
    """
    result: dict[str, Any] = {"inbox_path": None, "github_issue": None}

    # --- (1) File-inbox event -------------------------------------------
    inbox_path: Optional[Path] = None
    try:
        inbox_path = write_inbox_event(
            ticket_id, author, payload, classification,
        )
        result["inbox_path"] = inbox_path
        logger.info("feedback inbox event: %s", inbox_path)
    except Exception:
        logger.exception("feedback pipeline: inbox write failed")

    # --- (2) GitHub issue sink ------------------------------------------
    gh_repo = github_repo or os.environ.get("FEEDBACK_GITHUB_REPO")
    gh_token = github_token or os.environ.get("GITHUB_TOKEN")

    if gh_repo and gh_token:
        try:
            issue = await create_feedback_issue(
                GitHubTarget(repo_full_name=gh_repo, token=gh_token),
                ticket_id,
                author,
                payload,
                classification,
            )
            result["github_issue"] = issue
            logger.info(
                "feedback GitHub issue: #%s %s",
                issue.get("number"),
                issue.get("html_url"),
            )

            # Mirror issue metadata back into the inbox JSON so the
            # CLI / Claude triage can jump straight to the URL.
            if inbox_path is not None:
                try:
                    data = json.loads(inbox_path.read_text(encoding="utf-8"))
                    data["github_issue_number"] = issue.get("number")
                    data["github_issue_url"] = issue.get("html_url")
                    inbox_path.write_text(
                        json.dumps(data, ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                except Exception:
                    logger.exception(
                        "feedback pipeline: failed to mirror issue metadata"
                    )
        except Exception:
            logger.exception("feedback pipeline: GitHub sink failed")

    return result
