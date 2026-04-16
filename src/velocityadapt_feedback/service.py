# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""Framework-independent service layer for feedback tickets.

No FastAPI imports, no authentication logic, no audit side effects here.
The host application wires these functions into its request/response
cycle (see ``router.py`` for the velocityadapt-specific factory).
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import select, text as sa_text
from sqlalchemy.ext.asyncio import AsyncSession

from velocityadapt_feedback.auth import AuthorId, FeedbackAuthor
from velocityadapt_feedback.classifier import classify_feedback
from velocityadapt_feedback.enums import (
    FeedbackPriority,
    FeedbackStatus,
    FeedbackType,
    TERMINAL_STATUSES,
)
from velocityadapt_feedback.models import FeedbackTicket
from velocityadapt_feedback.schemas import (
    Classification,
    FeedbackCreate,
    FeedbackRead,
    FeedbackUpdate,
)


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------

async def create_ticket(
    db: AsyncSession,
    payload: FeedbackCreate,
    author: FeedbackAuthor,
) -> tuple[uuid.UUID, Classification]:
    """Persist a new feedback ticket after auto-classifying its content.

    Returns the new ticket id and the classification assigned. The caller
    is responsible for committing the session.
    """
    classification = classify_feedback(
        ticket_type=payload.type,
        title=payload.title,
        description=payload.description,
    )

    ticket = FeedbackTicket(
        id=uuid.uuid4(),
        project_id=payload.project_id,
        author_id=_coerce_author_id(author.id),
        type=payload.type.value,
        title=payload.title,
        description=payload.description,
        screenshot_url=payload.screenshot_url,
        category=classification.category,
        priority=classification.priority.value,
        tags=classification.tags,
        affected_component=classification.affected_component,
        reproduction_steps=classification.reproduction_steps,
        status=FeedbackStatus.NEW.value,
    )
    db.add(ticket)
    await db.flush()
    return ticket.id, classification


# ---------------------------------------------------------------------------
# Read
# ---------------------------------------------------------------------------

async def list_tickets(
    db: AsyncSession,
    *,
    status: FeedbackStatus | None = None,
    ticket_type: FeedbackType | None = None,
    limit: int = 50,
    project_id: uuid.UUID | None = None,
    author_lookup_table: str = "users",
    author_name_column: str = "name",
) -> list[FeedbackRead]:
    """Return recent feedback tickets with an author display name joined in.

    The author join is expressed as raw SQL so the module stays portable:
    the caller can point at any table/column that holds a user's display
    name. In velocityadapt that is ``users.name``.
    """
    conditions = ""
    params: dict = {"lim": limit}
    if status is not None:
        conditions += " AND f.status = :st"
        params["st"] = status.value
    if ticket_type is not None:
        conditions += " AND f.type = :tp"
        params["tp"] = ticket_type.value
    if project_id is not None:
        conditions += " AND f.project_id = :pid"
        params["pid"] = str(project_id)

    sql = sa_text(f"""
        SELECT f.id, f.type, f.title, f.description, f.category, f.priority,
               f.tags, f.affected_component, f.status, f.created_at,
               u.{author_name_column} AS author_name
        FROM feedback_tickets f
        LEFT JOIN {author_lookup_table} u ON u.id = f.author_id
        WHERE 1=1 {conditions}
        ORDER BY f.created_at DESC
        LIMIT :lim
    """)
    result = await db.execute(sql, params)
    rows = result.fetchall()
    out: list[FeedbackRead] = []
    for r in rows:
        out.append(
            FeedbackRead(
                id=r[0],
                type=FeedbackType(r[1]),
                title=r[2],
                description=(r[3] or "")[:200],
                category=r[4],
                priority=FeedbackPriority(r[5]) if r[5] else FeedbackPriority.MEDIUM,
                tags=list(r[6]) if r[6] else None,
                affected_component=r[7],
                status=FeedbackStatus(r[8]),
                created_at=r[9],
                author_name=r[10],
            )
        )
    return out


async def get_ticket(
    db: AsyncSession, ticket_id: uuid.UUID
) -> FeedbackTicket | None:
    stmt = select(FeedbackTicket).where(FeedbackTicket.id == ticket_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------

async def update_ticket(
    db: AsyncSession,
    ticket_id: uuid.UUID,
    payload: FeedbackUpdate,
    actor: FeedbackAuthor,
) -> bool:
    """Apply a partial update to a ticket. Returns ``False`` if not found."""
    ticket = await get_ticket(db, ticket_id)
    if ticket is None:
        return False

    if payload.status is not None:
        ticket.status = payload.status.value
        if payload.status in TERMINAL_STATUSES:
            ticket.resolved_by = _coerce_author_id(actor.id)
            ticket.resolved_at = datetime.now(timezone.utc)
    if payload.resolution_note is not None:
        ticket.resolution_note = payload.resolution_note
    ticket.updated_at = datetime.now(timezone.utc)
    return True


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _coerce_author_id(value: AuthorId) -> uuid.UUID:
    if isinstance(value, uuid.UUID):
        return value
    return uuid.UUID(str(value))
