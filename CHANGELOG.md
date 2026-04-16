# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] — Rebranded from velocityadapt-feedback

Forked from velocityadapt-feedback and rebranded as forge-feedback.

- Relicensed from EUPL-1.2 to MIT
- Renamed package from `velocityadapt_feedback` to `forge_feedback`
- Made classifier keywords configurable via `ClassifierConfig`
- Replaced domain-specific categories with generic software categories
- Removed all project-specific branding

### Included from original extraction

- **Backend**
  - SQLAlchemy model `FeedbackTicket` with dedicated `FeedbackBase`
  - Keyword-based classifier (`classify_feedback`) for category,
    priority, tags, component, and reproduction steps
  - Framework-independent service layer
    (`create_ticket`, `list_tickets`, `update_ticket`)
  - FastAPI router factory `create_feedback_router()` with
    `POST /feedback`, `GET /feedback`, and `PATCH /feedback/{id}`
  - `FeedbackAuthor` protocol as abstraction over host app user models
  - Optional `on_created` hook for audit-log integration
  - Post-create pipeline with file-inbox and GitHub issue sink
- **Frontend** (`packages/feedback-widget`)
  - `FeedbackWidget` — floating action button + compact form
  - `FeedbackAdminPage` — list with filters, detail panel, CSV export
  - `useFeedbackApi` hook (POST/GET/PATCH)
- **CLI**
  - `feedback-tickets` terminal tool with `list`, `show`, `set`,
    `close`, `stats`
- **Migration** `001_initial.py` — creates `feedback_tickets` table
