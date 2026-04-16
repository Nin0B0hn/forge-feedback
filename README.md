# velocityadapt-feedback

> Reusable feedback ticket module for FastAPI applications. Users file
> bug reports, suggestions and questions through a React FAB widget;
> submissions are auto-classified by keywords, persisted to PostgreSQL
> and surfaced via REST, a React admin page and a terminal CLI.

[![License: EUPL-1.2](https://img.shields.io/badge/License-EUPL--1.2-blue.svg)](https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)

---

## Was ist drin

- **Backend** (`src/velocityadapt_feedback/`) — FastAPI Router-Factory,
  SQLAlchemy Model, Pydantic Schemas, Keyword-Klassifizierer, reiner
  Service-Layer. Settings-frei; die Host-App injiziert
  `get_db` und `get_current_user` per Callable.
- **Frontend** (`packages/feedback-widget/`) — React Widget (FAB +
  Formular), Admin-Page mit Filter/CSV-Export und ein
  `useFeedbackApi`-Hook. Keine Monorepo-Imports; nur `react`,
  `react-dom` und `lucide-react` als peer deps.
- **CLI** (`src/velocityadapt_feedback/cli.py` → `feedback-tickets`) —
  Terminal-Werkzeug zum Listen, Filtern, Detail-Anzeigen und
  Status-Setzen. Liest `FEEDBACK_DB_URL` oder spricht die REST-API
  (`FEEDBACK_API_URL` + `FEEDBACK_TOKEN`).
- **Alembic-Migration** (`migrations/versions/001_initial.py`) — erzeugt
  die `feedback_tickets`-Tabelle in einer frischen PostgreSQL-Datenbank.

## Schnellstart (Backend)

```python
from fastapi import Depends, FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from velocityadapt_feedback import create_feedback_router
from myapp.auth import get_current_user  # returns object with id + name
from myapp.db import get_db               # yields AsyncSession

app = FastAPI()

feedback_router = create_feedback_router(
    get_current_user=get_current_user,
    get_db=get_db,
)
app.include_router(feedback_router, prefix="/api/v1")
```

Anschließend die Migration anwenden:

```bash
alembic upgrade head
```

## Schnellstart (Frontend)

```tsx
import { FeedbackWidget } from '@velocityadapt/feedback-widget';

export function AppShell() {
  return (
    <FeedbackWidget
      apiUrl={process.env.NEXT_PUBLIC_API_URL!}
      getAuthToken={() => localStorage.getItem('token')}
    />
  );
}
```

Die Admin-Page (`FeedbackAdminPage`) akzeptiert dieselben Props und
rendert eine Liste + Detail-Panel + CSV-Export.

## Schnellstart (CLI)

```bash
export FEEDBACK_DB_URL="postgresql://user:pass@localhost:5432/mydb"
feedback-tickets                    # alle Tickets listen
feedback-tickets --status new       # nur neue
feedback-tickets show 1a3772e7      # Detail eines Tickets
feedback-tickets set 1a3772e7 resolved
feedback-tickets stats
```

Alternativ über die laufende REST-API:

```bash
export FEEDBACK_API_URL="https://my-app.example/api"
export FEEDBACK_TOKEN="$(cat ~/.token)"
feedback-tickets stats
```

## Abhängigkeiten

| Bereich | Laufzeit | Dev |
|---------|----------|-----|
| Python  | `fastapi`, `pydantic`, `sqlalchemy`, `asyncpg` | `pytest`, `pytest-asyncio`, `httpx`, `alembic`, `psycopg2-binary` |
| TS/JS   | `react`, `react-dom`, `lucide-react` (peer)    | `typescript`, `tsup` |

PostgreSQL wird als Backing-Store vorausgesetzt (Array-Typen,
`gen_random_uuid()`).

## Lizenz

EUPL-1.2 — siehe [LICENSE.txt](LICENSE.txt) und [NOTICE.md](NOTICE.md).

## Herkunft

Dieses Paket wurde aus dem BMFTR-geförderten Forschungsprojekt
**VelocityAdapt** extrahiert. Details siehe [NOTICE.md](NOTICE.md).
