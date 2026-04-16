# SPDX-FileCopyrightText: 2026 Nino Bohn
# SPDX-License-Identifier: MIT
#
# This file is part of forge-feedback, released under the
# MIT licence. See LICENSE.txt in
# the project root for the full licence text.

"""Console-script wrapper exposing the tickets CLI.

The ``feedback-tickets`` entry point in ``pyproject.toml`` routes to
``forge_feedback.cli:main``. That name resolves to the
extracted ``tickets.py`` module (copied verbatim from the monorepo's
``scripts/tickets.py``) — see ``extract-feedback-module.py``.
"""

from forge_feedback._tickets_cli import main

__all__ = ["main"]
