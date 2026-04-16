# SPDX-FileCopyrightText: 2026 Nino Bohn
# SPDX-License-Identifier: MIT
#
# This file is part of forge-feedback, released under the
# MIT licence. See LICENSE.txt in
# the project root for the full licence text.

"""Keyword-based feedback auto-classifier.

Pure function, no I/O, no external dependencies. Matches keywords in
title + description against configurable dictionaries. Ships with
sensible defaults for generic software projects (German + English).

Custom domains can override keyword sets via ``ClassifierConfig``.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from forge_feedback.enums import FeedbackCategory, FeedbackPriority, FeedbackType
from forge_feedback.schemas import Classification

# ---------------------------------------------------------------------------
# Default keyword sets — generic software projects (DE + EN)
# ---------------------------------------------------------------------------

DEFAULT_CATEGORY_KEYWORDS: dict[FeedbackCategory, tuple[str, ...]] = {
    FeedbackCategory.FRONTEND: (
        "frontend", "ui", "page", "view", "component", "widget", "layout",
        "seite", "ansicht", "darstellung",
    ),
    FeedbackCategory.API: (
        "api", "endpoint", "rest", "graphql", "request", "response",
        "schnittstelle",
    ),
    FeedbackCategory.DATABASE: (
        "database", "datenbank", "migration", "query", "sql", "table",
        "tabelle",
    ),
    FeedbackCategory.AI: (
        "ai", "ki", "chat", "agent", "llm", "prompt", "model",
    ),
    FeedbackCategory.DATA: (
        "daten", "data", "import", "export", "csv", "upload", "sync",
    ),
    FeedbackCategory.UI: (
        "button", "sidebar", "panel", "tab", "menue", "menü", "menu",
        "modal", "dialog", "form", "formular",
    ),
    FeedbackCategory.AUTH: (
        "login", "auth", "passwort", "password", "zugang", "berechtigung",
        "permission", "token", "session",
    ),
    FeedbackCategory.PERFORMANCE: (
        "langsam", "slow", "laden", "loading", "performance", "speicher",
        "memory", "crash", "timeout",
    ),
    FeedbackCategory.INTEGRATION: (
        "integration", "webhook", "plugin", "third-party", "external",
        "anbindung",
    ),
}

DEFAULT_HIGH_PRIORITY_TERMS: tuple[str, ...] = (
    "crash", "absturz", "geht nicht", "doesn't work", "fehler", "error",
    "500", "kaputt", "broken", "blocked",
)
DEFAULT_CRITICAL_PRIORITY_TERMS: tuple[str, ...] = (
    "kritisch", "dringend", "sofort", "critical", "urgent", "emergency",
)
DEFAULT_LOW_PRIORITY_TERMS: tuple[str, ...] = (
    "waere schoen", "wäre schön", "nice to have", "koennte man",
    "könnte man", "idee", "idea", "vorschlag", "suggestion", "optional",
)

DEFAULT_TAG_KEYWORDS: dict[str, tuple[str, ...]] = {}

DEFAULT_REPRO_STEP_INDICATORS: tuple[str, ...] = (
    "wenn", "dann", "klicke", "oeffne", "öffne", "gehe", "waehle", "wähle",
    "nach", "when", "then", "click", "open", "go to", "select", "navigate",
)


# ---------------------------------------------------------------------------
# Configuration dataclass
# ---------------------------------------------------------------------------

@dataclass
class ClassifierConfig:
    """Override keyword sets for domain-specific classification.

    Pass an instance to ``classify_feedback()`` to customise category
    detection, priority thresholds, tag extraction and reproduction-step
    indicators. Any field left at its default uses the built-in generic
    keyword set.
    """

    category_keywords: dict[FeedbackCategory, tuple[str, ...]] = field(
        default_factory=lambda: dict(DEFAULT_CATEGORY_KEYWORDS),
    )
    high_priority_terms: tuple[str, ...] = DEFAULT_HIGH_PRIORITY_TERMS
    critical_priority_terms: tuple[str, ...] = DEFAULT_CRITICAL_PRIORITY_TERMS
    low_priority_terms: tuple[str, ...] = DEFAULT_LOW_PRIORITY_TERMS
    tag_keywords: dict[str, tuple[str, ...]] = field(
        default_factory=lambda: dict(DEFAULT_TAG_KEYWORDS),
    )
    repro_step_indicators: tuple[str, ...] = DEFAULT_REPRO_STEP_INDICATORS


_DEFAULT_CONFIG = ClassifierConfig()


# ---------------------------------------------------------------------------
# Detection helpers
# ---------------------------------------------------------------------------

def _detect_category(
    text: str,
    keywords: dict[FeedbackCategory, tuple[str, ...]],
) -> FeedbackCategory:
    for category, kws in keywords.items():
        if any(kw in text for kw in kws):
            return category
    return FeedbackCategory.OTHER


def _detect_priority(text: str, config: ClassifierConfig) -> FeedbackPriority:
    if any(term in text for term in config.critical_priority_terms):
        return FeedbackPriority.CRITICAL
    if any(term in text for term in config.high_priority_terms):
        return FeedbackPriority.HIGH
    if any(term in text for term in config.low_priority_terms):
        return FeedbackPriority.LOW
    return FeedbackPriority.MEDIUM


def _detect_tags(
    text: str,
    tag_keywords: dict[str, tuple[str, ...]],
) -> list[str]:
    return [
        tag for tag, keywords in tag_keywords.items()
        if any(kw in text for kw in keywords)
    ]


def _extract_reproduction_steps(
    description: str,
    indicators: tuple[str, ...],
) -> str | None:
    sentences = description.split(".")
    steps = [
        s.strip() for s in sentences
        if any(indicator in s.lower() for indicator in indicators)
    ]
    if not steps:
        return None
    return "\n".join(f"{i + 1}. {s}" for i, s in enumerate(steps))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def classify_feedback(
    ticket_type: FeedbackType | str,
    title: str,
    description: str,
    *,
    config: ClassifierConfig | None = None,
) -> Classification:
    """Classify feedback by matching keywords in title + description.

    Parameters
    ----------
    ticket_type:
        The feedback type (bug, suggestion, question).
    title:
        Short summary provided by the user.
    description:
        Full description provided by the user.
    config:
        Optional override for keyword sets. When *None*, uses built-in
        defaults suitable for generic software projects.

    Returns
    -------
    Classification with category, priority, tags, affected component,
    and (for bugs) heuristically extracted reproduction steps.
    """
    cfg = config or _DEFAULT_CONFIG
    text = f"{title} {description}".lower()
    category = _detect_category(text, cfg.category_keywords)
    tags = _detect_tags(text, cfg.tag_keywords)
    repro: str | None = None
    ticket_type_value = (
        ticket_type.value if isinstance(ticket_type, FeedbackType) else ticket_type
    )
    if ticket_type_value == FeedbackType.BUG.value:
        repro = _extract_reproduction_steps(description, cfg.repro_step_indicators)

    return Classification(
        category=category.value,
        priority=_detect_priority(text, cfg),
        tags=tags or None,
        affected_component=category.value if category != FeedbackCategory.OTHER else None,
        reproduction_steps=repro,
    )
