# SPDX-FileCopyrightText: 2026 Nino Bohn
# SPDX-License-Identifier: MIT
#
# This file is part of forge-feedback, released under the
# MIT licence. See LICENSE.txt in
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
    FRONTEND = "frontend"
    API = "api"
    DATABASE = "database"
    AI = "ai"
    DATA = "data"
    UI = "ui"
    AUTH = "auth"
    PERFORMANCE = "performance"
    INTEGRATION = "integration"
    OTHER = "other"


TERMINAL_STATUSES = frozenset({FeedbackStatus.RESOLVED, FeedbackStatus.CLOSED})
