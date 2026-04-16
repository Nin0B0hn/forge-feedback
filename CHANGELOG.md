# Changelog

Alle wichtigen Änderungen an diesem Projekt werden in dieser Datei
dokumentiert.

Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
und das Projekt hält sich an [Semantic Versioning](https://semver.org/lang/de/).

## [0.1.0a1] — Initial extraction

Erster Snapshot aus dem VelocityAdapt-Monorepo. Enthält:

- **Backend**
  - SQLAlchemy-Model `FeedbackTicket` + dediziertes `FeedbackBase`.
  - Keyword-basierter Klassifizierer (`classify_feedback`) für Kategorie,
    Priorität, Tags, Komponente und Reproduktionsschritte.
  - Framework-unabhängiger Service-Layer
    (`create_ticket`, `list_tickets`, `update_ticket`).
  - FastAPI Router-Factory `create_feedback_router()` mit
    `POST /feedback`, `GET /feedback` und `PATCH /feedback/{id}`.
  - `FeedbackAuthor`-Protocol als Abstraktion über User-Modelle der
    Host-App.
  - Optionaler `on_created`-Hook für Audit-Log-Integration.
- **Frontend** (`packages/feedback-widget`)
  - `FeedbackWidget` — Floating Action Button + Kompakt-Formular,
    Klassifizierungs-Anzeige nach Submit.
  - `FeedbackAdminPage` — Liste mit Filter, Detail-Panel,
    Status-Aktionen, CSV-Export.
  - `useFeedbackApi` Hook (POST/GET/PATCH).
- **CLI**
  - `feedback-tickets` Terminal-Tool mit `list`, `show`, `set`,
    `close`, `stats`.
  - Funktioniert mit `FEEDBACK_DB_URL` (direkter DB-Zugriff) oder
    `FEEDBACK_API_URL` + `FEEDBACK_TOKEN` (REST-API).
- **Migration** `001_initial.py` — erzeugt `feedback_tickets`-Tabelle
  mit Indizes auf `status`, `type`, `author_id`.
