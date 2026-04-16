# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""Enumerations for the feedback ticket system."""

from __future__ import annotations

from enum import Enum


class FeedbackType(str, Enum):
    BUG = "bug"
    SUGGESTION = "suggestion"
    QUESTION = "question"


class FeedbackStatus(str, Enum):
    NEW = "new"
    TRIAGED = "triaged"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    WONT_FIX = "wont_fix"


class FeedbackPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FeedbackCategory(str, Enum):
    VIEWER = "viewer"
    SIMULATION = "simulation"
    CHAT = "chat"
    DATA = "data"
    UI = "ui"
    AUTH = "auth"
    PERFORMANCE = "performance"
    OTHER = "other"


TERMINAL_STATUSES = frozenset({FeedbackStatus.RESOLVED, FeedbackStatus.CLOSED})
