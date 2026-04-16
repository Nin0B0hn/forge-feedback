# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""Keyword-based feedback auto-classifier.

Pure function, no I/O, no external dependencies. Derived from the original
``_classify_feedback`` in ``modules/i/router.py`` (BL-063/064). Tuned for
German and English user input.
"""

from __future__ import annotations

from velocityadapt_feedback.enums import FeedbackCategory, FeedbackPriority, FeedbackType
from velocityadapt_feedback.schemas import Classification

CATEGORY_KEYWORDS: dict[FeedbackCategory, tuple[str, ...]] = {
    FeedbackCategory.VIEWER: (
        "viewer", "3d", "cesium", "karte", "map", "gebaeude", "gebäude",
        "building", "layer",
    ),
    FeedbackCategory.SIMULATION: (
        "simulation", "mikroklima", "starkregen", "wind", "heatmap",
        "temperatur",
    ),
    FeedbackCategory.CHAT: (
        "vox", "chat", "ki", "cognita", "agent", "abfrage",
    ),
    FeedbackCategory.DATA: (
        "daten", "import", "sensor", "inkas", "gruendach", "gründach", "hq100",
    ),
    FeedbackCategory.UI: (
        "button", "sidebar", "panel", "tab", "menue", "menü", "anzeige",
        "darstellung",
    ),
    FeedbackCategory.AUTH: (
        "login", "keycloak", "passwort", "zugang", "berechtigung",
    ),
    FeedbackCategory.PERFORMANCE: (
        "langsam", "laden", "performance", "speicher", "memory", "crash",
    ),
}

HIGH_PRIORITY_TERMS: tuple[str, ...] = (
    "crash", "absturz", "geht nicht", "fehler", "error", "500", "kaputt",
    "blocked",
)
CRITICAL_PRIORITY_TERMS: tuple[str, ...] = (
    "kritisch", "dringend", "sofort", "critical",
)
LOW_PRIORITY_TERMS: tuple[str, ...] = (
    "waere schoen", "wäre schön", "koennte man", "könnte man", "idee",
    "vorschlag", "optional",
)

TAG_KEYWORDS: dict[str, tuple[str, ...]] = {
    "hochwasser": ("hochwasser", "hq100", "flut", "pegel"),
    "mikroklima": ("temperatur", "hitze", "uhi", "pet", "klima"),
    "gruendach": ("gruendach", "gründach", "dach", "begruenung", "begrünung", "retention"),
    "sensoren": ("sensor", "messung", "wetter", "pegel"),
    "3d-viewer": ("3d", "viewer", "cesium", "karte"),
    "szenario": ("szenario", "massnahme", "maßnahme", "simulation"),
}

REPRO_STEP_INDICATORS: tuple[str, ...] = (
    "wenn", "dann", "klicke", "oeffne", "öffne", "gehe", "waehle", "wähle",
    "nach",
)


def _detect_category(text: str) -> FeedbackCategory:
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return category
    return FeedbackCategory.OTHER


def _detect_priority(text: str) -> FeedbackPriority:
    if any(term in text for term in CRITICAL_PRIORITY_TERMS):
        return FeedbackPriority.CRITICAL
    if any(term in text for term in HIGH_PRIORITY_TERMS):
        return FeedbackPriority.HIGH
    if any(term in text for term in LOW_PRIORITY_TERMS):
        return FeedbackPriority.LOW
    return FeedbackPriority.MEDIUM


def _detect_tags(text: str) -> list[str]:
    return [tag for tag, keywords in TAG_KEYWORDS.items()
            if any(kw in text for kw in keywords)]


def _extract_reproduction_steps(description: str) -> str | None:
    sentences = description.split(".")
    steps = [
        s.strip() for s in sentences
        if any(indicator in s.lower() for indicator in REPRO_STEP_INDICATORS)
    ]
    if not steps:
        return None
    return "\n".join(f"{i + 1}. {s}" for i, s in enumerate(steps))


def classify_feedback(
    ticket_type: FeedbackType | str,
    title: str,
    description: str,
) -> Classification:
    """Classify a piece of feedback by matching keywords in title+description.

    Returns category, priority, tags, affected component and, for bugs,
    heuristically extracted reproduction steps.
    """
    text = f"{title} {description}".lower()
    category = _detect_category(text)
    tags = _detect_tags(text)
    repro: str | None = None
    ticket_type_value = (
        ticket_type.value if isinstance(ticket_type, FeedbackType) else ticket_type
    )
    if ticket_type_value == FeedbackType.BUG.value:
        repro = _extract_reproduction_steps(description)

    return Classification(
        category=category.value,
        priority=_detect_priority(text),
        tags=tags or None,
        affected_component=category.value if category != FeedbackCategory.OTHER else None,
        reproduction_steps=repro,
    )
