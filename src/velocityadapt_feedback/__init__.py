# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""velocityadapt-feedback — reusable feedback ticket module for FastAPI.

See ``README.md`` for usage. The public API below is the single
supported surface — internal module layout may change across versions.
"""

from velocityadapt_feedback.auth import FeedbackAuthor
from velocityadapt_feedback.classifier import classify_feedback
from velocityadapt_feedback.enums import (
    FeedbackCategory,
    FeedbackPriority,
    FeedbackStatus,
    FeedbackType,
)
from velocityadapt_feedback.models import FeedbackBase, FeedbackTicket
from velocityadapt_feedback.router import create_feedback_router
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

__version__ = "0.1.0a1"

__all__ = [
    "__version__",
    "FeedbackAuthor",
    "FeedbackBase",
    "FeedbackCategory",
    "FeedbackPriority",
    "FeedbackStatus",
    "FeedbackTicket",
    "FeedbackType",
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
