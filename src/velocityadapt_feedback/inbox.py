# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""Claude-Inbox event sink for feedback tickets (BL-140, Phase 1).

Writes a self-contained JSON document per ticket into
``<repo_root>/.claude-inbox/tickets/<ticket_id>.json``. Each file is the
durable event payload consumed downstream by ``scripts/claude-inbox.py``
and scheduled Claude runs (BL-141, BL-142).

Design notes
------------
- Git-ignored directory so writes never race with developer commits.
- Atomic write via temp file + rename; crashed half-writes are invisible.
- Idempotent: the filename *is* the ticket id, so a re-delivery simply
  overwrites with identical content.
- Pure-stdlib, no config, no side effects other than filesystem. Safe
  to import from a request hook.
"""

from __future__ import annotations

import json
import os
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from velocityadapt_feedback.auth import FeedbackAuthor
from velocityadapt_feedback.schemas import Classification, FeedbackCreate


# Resolve the default inbox directory.
#
# Priority order:
#   1. Explicit FEEDBACK_INBOX_DIR env var — set in Docker so the container
#      writes into a bind-mounted host directory.
#   2. <repo_root>/.claude-inbox/tickets when running directly from a
#      source checkout (parents[5] from this file location).
#   3. <cwd>/.claude-inbox/tickets as a last-resort fallback — keeps the
#      import side-effect-free on container layouts where the source tree
#      is rooted at /app rather than inside a full repo checkout.
_THIS_FILE = Path(__file__).resolve()


def _detect_default_dir() -> Path:
    env_override = os.environ.get("FEEDBACK_INBOX_DIR")
    if env_override:
        return Path(env_override)
    try:
        return _THIS_FILE.parents[5] / ".claude-inbox" / "tickets"
    except IndexError:
        return Path.cwd() / ".claude-inbox" / "tickets"


DEFAULT_INBOX_DIR = _detect_default_dir()


def write_inbox_event(
    ticket_id: uuid.UUID,
    author: FeedbackAuthor,
    payload: FeedbackCreate,
    classification: Classification,
    *,
    inbox_dir: Path | None = None,
) -> Path:
    """Serialise a ticket-created event to the Claude-Inbox directory.

    Returns the absolute path of the file that was written.
    """
    target_dir = inbox_dir or DEFAULT_INBOX_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    event = {
        "schema_version": 1,
        "kind": "feedback.ticket.created",
        "ticket_id": str(ticket_id),
        "author_id": str(author.id),
        "author_name": getattr(author, "name", None) or str(author.id),
        "project_id": str(payload.project_id) if payload.project_id else None,
        "type": payload.type.value,
        "title": payload.title,
        "description": payload.description,
        "classification": classification.model_dump(mode="json"),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "pending",
    }

    target = target_dir / f"{ticket_id}.json"
    # Atomic write: temp file in the same directory, then rename.
    with tempfile.NamedTemporaryFile(
        "w",
        dir=str(target_dir),
        delete=False,
        suffix=".tmp",
        encoding="utf-8",
    ) as tmp:
        json.dump(event, tmp, ensure_ascii=False, indent=2)
        tmp_path = Path(tmp.name)
    os.replace(tmp_path, target)
    return target
