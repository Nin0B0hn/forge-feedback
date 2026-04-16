# SPDX-FileCopyrightText: 2026 Nino Bohn
# SPDX-License-Identifier: MIT
#
# This file is part of forge-feedback, released under the
# MIT licence. See LICENSE.txt in
# the project root for the full licence text.

"""Author abstraction for the feedback module.

The feedback system must not import any concrete user model — instead it
defines a minimal ``FeedbackAuthor`` Protocol that any framework-specific
user object can satisfy structurally. The host application provides a
callable (typically a FastAPI ``Depends``) that resolves the current
request to an object matching this shape.
"""

from __future__ import annotations

import uuid
from typing import Protocol, Union, runtime_checkable

AuthorId = Union[uuid.UUID, str]


@runtime_checkable
class FeedbackAuthor(Protocol):
    """Structural contract for the user submitting feedback.

    Any object exposing ``id`` and ``name`` attributes satisfies this
    protocol — any ORM user model with ``id`` and ``name``.
    """

    id: AuthorId
    name: str
