# SPDX-FileCopyrightText: 2026 Nino Bohn
# SPDX-License-Identifier: MIT
#
# This file is part of forge-feedback, released under the
# MIT licence. See LICENSE.txt in
# the project root for the full licence text.

"""forge-feedback — reusable feedback ticket module for FastAPI.

See ``README.md`` for usage. The public API below is the single
supported surface — internal module layout may change across versions.
"""

from forge_feedback.auth import FeedbackAuthor
from forge_feedback.classifier import ClassifierConfig, classify_feedback
from forge_feedback.enums import (
    FeedbackCategory,
    FeedbackPriority,
    FeedbackStatus,
    FeedbackType,
)
from forge_feedback.models import FeedbackBase, FeedbackTicket
from forge_feedback.router import create_feedback_router
from forge_feedback.schemas import (
    Classification,
    FeedbackCreate,
    FeedbackCreateResponse,
    FeedbackRead,
    FeedbackUpdate,
)
from forge_feedback.service import (
    create_ticket,
    list_tickets,
    update_ticket,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "FeedbackAuthor",
    "FeedbackBase",
    "FeedbackCategory",
    "FeedbackPriority",
    "FeedbackStatus",
    "FeedbackTicket",
    "FeedbackType",
    "ClassifierConfig",
    "Classification",
    "FeedbackCreate",
    "FeedbackCreateResponse",
    "FeedbackRead",
    "FeedbackUpdate",
    "classify_feedback",
    "create_feedback_router",
    "create_ticket",
    "list_tickets",
    "update_ticket",
]
