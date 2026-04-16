# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""FastAPI router factory for the feedback module.

The factory pattern mirrors the fiware library (commit 2f86c25): the
module defines routes but leaves framework wiring to the host. Callers
pass in the ``get_current_user`` and ``get_db`` dependencies plus an
optional ``on_created`` observer callback (used in velocityadapt for
audit logging). No monorepo imports live in this file.
"""

from __future__ import annotations

import uuid
from typing import Awaitable, Callable, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from velocityadapt_feedback.auth import FeedbackAuthor
from velocityadapt_feedback.enums import FeedbackStatus, FeedbackType
from velocityadapt_feedback.schemas import (
    Classification,
    FeedbackCreate,
    FeedbackCreateResponse,
    FeedbackRead,
    FeedbackUpdate,
)
from velocityadapt_feedback.service import (
    create_ticket,
    list_tickets,
    update_ticket,
)

# Hook signature: async callable invoked after a successful create.
# Receives (request, db, ticket_id, author, payload, classification). The
# ``request`` and ``db`` arguments let host apps reuse their request-scoped
# audit helpers (velocityadapt's ``app.audit.audit`` needs both). The
# classification is passed through so hooks can forward it to downstream
# event sinks without re-running the classifier or re-querying the DB.
# Hosts that don't need specific arguments can ignore them.
OnCreatedHook = Callable[
    [Request, AsyncSession, uuid.UUID, FeedbackAuthor, FeedbackCreate, Classification],
    Awaitable[None],
]


def create_feedback_router(
    *,
    get_current_user: Callable[..., FeedbackAuthor | Awaitable[FeedbackAuthor]],
    get_db: Callable[..., AsyncSession | Awaitable[AsyncSession]],
    on_created: Optional[OnCreatedHook] = None,
    author_lookup_table: str = "users",
    author_name_column: str = "name",
) -> APIRouter:
    """Build a ready-to-mount feedback APIRouter.

    Parameters
    ----------
    get_current_user:
        Host-provided FastAPI dependency that returns an object satisfying
        the :class:`FeedbackAuthor` protocol.
    get_db:
        Host-provided dependency yielding an ``AsyncSession``.
    on_created:
        Optional awaitable invoked after successful ticket creation.
        Used by velocityadapt to emit audit-log entries.
    author_lookup_table, author_name_column:
        Table/column used to join the author display name into the list
        endpoint. Defaults match velocityadapt's ``users.name``.
    """
    router = APIRouter(tags=["feedback"])

    @router.post(
        "/feedback",
        status_code=status.HTTP_201_CREATED,
        summary="Submit feedback (bug report, suggestion, or question)",
        response_model=FeedbackCreateResponse,
    )
    async def create_feedback(
        request: Request,
        payload: FeedbackCreate,
        db: AsyncSession = Depends(get_db),
        current_user: FeedbackAuthor = Depends(get_current_user),
    ) -> FeedbackCreateResponse:
        ticket_id, classification = await create_ticket(db, payload, current_user)
        await db.commit()
        if on_created is not None:
            await on_created(request, db, ticket_id, current_user, payload, classification)
        return FeedbackCreateResponse(id=ticket_id, classification=classification)

    @router.get(
        "/feedback",
        summary="List feedback tickets",
        response_model=list[FeedbackRead],
    )
    async def list_feedback(
        status_filter: Optional[FeedbackStatus] = Query(default=None, alias="status"),
        type_filter: Optional[FeedbackType] = Query(default=None, alias="type"),
        project_id: Optional[uuid.UUID] = Query(default=None),
        limit: int = Query(default=50, ge=1, le=200),
        db: AsyncSession = Depends(get_db),
        _current_user: FeedbackAuthor = Depends(get_current_user),
    ) -> list[FeedbackRead]:
        return await list_tickets(
            db,
            status=status_filter,
            ticket_type=type_filter,
            project_id=project_id,
            limit=limit,
            author_lookup_table=author_lookup_table,
            author_name_column=author_name_column,
        )

    @router.patch(
        "/feedback/{ticket_id}",
        summary="Update feedback ticket status or resolution note",
    )
    async def patch_feedback(
        ticket_id: uuid.UUID,
        payload: FeedbackUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: FeedbackAuthor = Depends(get_current_user),
    ) -> dict:
        updated = await update_ticket(db, ticket_id, payload, current_user)
        if not updated:
            raise HTTPException(status_code=404, detail="Feedback ticket not found")
        await db.commit()
        return {"updated": True}

    return router
