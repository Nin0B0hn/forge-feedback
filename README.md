# forge-feedback

> Reusable feedback ticket module for FastAPI applications. Users file
> bug reports, suggestions and questions through a React FAB widget;
> submissions are auto-classified by keywords, persisted to PostgreSQL
> and surfaced via REST, a React admin page and a terminal CLI.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE.txt)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)

---

## What's included

- **Backend** (`src/forge_feedback/`) — FastAPI router factory,
  SQLAlchemy model, Pydantic schemas, keyword classifier, pure
  service layer. Settings-free; the host app injects
  `get_db` and `get_current_user` via callables.
- **Frontend** (`packages/feedback-widget/`) — React widget (FAB +
  form), admin page with filter/CSV export, and a
  `useFeedbackApi` hook. No monorepo imports; only `react`,
  `react-dom` and `lucide-react` as peer deps.
- **CLI** (`src/forge_feedback/cli.py` -> `feedback-tickets`) —
  Terminal tool for listing, filtering, showing details, and
  setting status. Reads `FEEDBACK_DB_URL` or talks to the REST API
  (`FEEDBACK_API_URL` + `FEEDBACK_TOKEN`).
- **Alembic migration** (`migrations/versions/001_initial.py`) — creates
  the `feedback_tickets` table in a fresh PostgreSQL database.

## Quick start (Backend)

```python
from fastapi import Depends, FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from forge_feedback import create_feedback_router
from myapp.auth import get_current_user  # returns object with id + name
from myapp.db import get_db               # yields AsyncSession

app = FastAPI()

feedback_router = create_feedback_router(
    get_current_user=get_current_user,
    get_db=get_db,
)
app.include_router(feedback_router, prefix="/api/v1")
```

Then apply the migration:

```bash
alembic upgrade head
```

## Quick start (Frontend)

```tsx
import { FeedbackWidget } from 'forge-feedback-widget';

export function AppShell() {
  return (
    <FeedbackWidget
      apiUrl={process.env.NEXT_PUBLIC_API_URL!}
      getAuthToken={() => localStorage.getItem('token')}
    />
  );
}
```

The admin page (`FeedbackAdminPage`) accepts the same props and
renders a list + detail panel + CSV export.

## Quick start (CLI)

```bash
export FEEDBACK_DB_URL="postgresql://user:pass@localhost:5432/mydb"
feedback-tickets                    # list all tickets
feedback-tickets --status new       # only new
feedback-tickets show 1a3772e7      # ticket details
feedback-tickets set 1a3772e7 resolved
feedback-tickets stats
```

Alternatively via the running REST API:

```bash
export FEEDBACK_API_URL="https://my-app.example/api"
export FEEDBACK_TOKEN="$(cat ~/.token)"
feedback-tickets stats
```

## Dependencies

| Area    | Runtime                                          | Dev                                                              |
|---------|--------------------------------------------------|------------------------------------------------------------------|
| Python  | `fastapi`, `pydantic`, `sqlalchemy`, `asyncpg`   | `pytest`, `pytest-asyncio`, `httpx`, `alembic`, `psycopg2-binary` |
| TS/JS   | `react`, `react-dom`, `lucide-react` (peer)      | `typescript`, `tsup`                                             |

PostgreSQL is required as backing store (array types, `gen_random_uuid()`).

## License

MIT — see [LICENSE.txt](LICENSE.txt).
