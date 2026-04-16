# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""Console-script wrapper exposing the tickets CLI.

The ``feedback-tickets`` entry point in ``pyproject.toml`` routes to
``velocityadapt_feedback.cli:main``. That name resolves to the
extracted ``tickets.py`` module (copied verbatim from the monorepo's
``scripts/tickets.py``) — see ``extract-feedback-module.py``.
"""

from velocityadapt_feedback._tickets_cli import main

__all__ = ["main"]
