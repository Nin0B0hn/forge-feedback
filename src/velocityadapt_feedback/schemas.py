# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""Pydantic schemas for the feedback module API boundary."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from velocityadapt_feedback.enums import (
    FeedbackPriority,
    FeedbackStatus,
    FeedbackType,
)


class Classification(BaseModel):
    category: str
    priority: FeedbackPriority
    tags: list[str] | None = None
    affected_component: str | None = None
    reproduction_steps: str | None = None


class FeedbackCreate(BaseModel):
    type: FeedbackType = FeedbackType.SUGGESTION
    title: str = Field(..., max_length=200)
    description: str
    screenshot_url: str | None = None
    project_id: uuid.UUID | None = None


class FeedbackUpdate(BaseModel):
    status: FeedbackStatus | None = None
    resolution_note: str | None = None


class FeedbackRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    type: FeedbackType
    title: str
    description: str
    category: str | None = None
    priority: FeedbackPriority
    tags: list[str] | None = None
    affected_component: str | None = None
    status: FeedbackStatus
    created_at: datetime | None = None
    author_name: str | None = None


class FeedbackCreateResponse(BaseModel):
    id: uuid.UUID
    classification: Classification
