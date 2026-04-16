# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

#!/usr/bin/env python3
"""CLI tool for managing feedback tickets.

This script is settings-free: it reads its database URL from ``FEEDBACK_DB_URL``
(falling back to ``DATABASE_URL``) and optionally talks to a live feedback
REST API via ``FEEDBACK_API_URL`` + ``FEEDBACK_TOKEN``. It has no imports from
the velocityadapt monorepo and is extracted verbatim by
``scripts/extract-feedback-module.py``.

Usage::

    python scripts/tickets.py                    # List all tickets
    python scripts/tickets.py --all              # List ALL tickets (incl. closed)
    python scripts/tickets.py --type bug         # Filter by type
    python scripts/tickets.py --status resolved  # Filter by status
    python scripts/tickets.py show <id>          # Show ticket details
    python scripts/tickets.py set <id> triaged   # Change status
    python scripts/tickets.py close <id>         # Close ticket
    python scripts/tickets.py stats              # Show statistics

Connection
----------
``FEEDBACK_DB_URL`` (preferred)
    Full psycopg2-compatible PostgreSQL URL. Bypasses the API entirely —
    the CLI queries ``feedback_tickets`` directly. Suitable for development
    where the operator has database credentials.

``DATABASE_URL`` (fallback)
    Same semantics as above. Velocityadapt sets this in ``.env``.

``FEEDBACK_API_URL`` + ``FEEDBACK_TOKEN``
    When no DB URL is present, the CLI calls the feedback REST API using
    the supplied bearer token. URL should point at the host without
    ``/api/v1/feedback`` suffix (e.g. ``http://localhost:8000``).
"""

from __future__ import annotations

import json
import os
import sys
import urllib.parse
import urllib.request
from typing import Any, Iterable


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def _resolve_db_url() -> str | None:
    # Prefer explicit FEEDBACK_DB_URL; accept velocityadapt-style DATABASE_URL.
    url = os.environ.get("FEEDBACK_DB_URL") or os.environ.get("DATABASE_URL")
    if url and url.startswith("postgresql+asyncpg://"):
        url = "postgresql://" + url[len("postgresql+asyncpg://") :]
    return url


def _resolve_api() -> tuple[str | None, str | None]:
    return (
        os.environ.get("FEEDBACK_API_URL"),
        os.environ.get("FEEDBACK_TOKEN"),
    )


PRIORITY_COLORS = {
    "critical": "\033[91m", "high": "\033[93m",
    "medium": "\033[33m", "low": "\033[90m",
}
STATUS_COLORS = {
    "new": "\033[94m", "triaged": "\033[93m", "in_progress": "\033[33m",
    "resolved": "\033[92m", "closed": "\033[90m", "wont_fix": "\033[90m",
}
TYPE_ICONS = {"bug": "[BUG]", "suggestion": "[IDEA]", "question": "[?]"}
RESET = "\033[0m"


# ---------------------------------------------------------------------------
# Data access — DB direct OR API
# ---------------------------------------------------------------------------

def _db_query(sql: str, params: Iterable[Any] | dict | None = None) -> list[dict]:
    import psycopg2  # type: ignore

    db_url = _resolve_db_url()
    if db_url is None:
        raise RuntimeError(
            "FEEDBACK_DB_URL (or DATABASE_URL) not set — cannot run in DB mode."
        )
    conn = psycopg2.connect(db_url)
    try:
        cur = conn.cursor()
        cur.execute(sql, params or {})
        if cur.description:
            cols = [d[0] for d in cur.description]
            return [dict(zip(cols, r)) for r in cur.fetchall()]
        conn.commit()
        return []
    finally:
        conn.close()


def _db_execute(sql: str, params: Iterable[Any] | dict | None = None) -> None:
    import psycopg2  # type: ignore

    db_url = _resolve_db_url()
    if db_url is None:
        raise RuntimeError(
            "FEEDBACK_DB_URL (or DATABASE_URL) not set — cannot run in DB mode."
        )
    conn = psycopg2.connect(db_url)
    try:
        cur = conn.cursor()
        cur.execute(sql, params or {})
        conn.commit()
    finally:
        conn.close()


def list_tickets(filters: dict) -> list[dict]:
    api_url, token = _resolve_api()
    if api_url and token:
        qs = urllib.parse.urlencode(filters) if filters else ""
        url = f"{api_url.rstrip('/')}/api/v1/feedback" + (f"?{qs}" if qs else "")
        req = urllib.request.Request(
            url, headers={"Authorization": f"Bearer {token}"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())

    where_parts: list[str] = []
    params: dict[str, Any] = {}
    if "status" in filters:
        where_parts.append("f.status = %(status)s")
        params["status"] = filters["status"]
    if "type" in filters:
        where_parts.append("f.type = %(type)s")
        params["type"] = filters["type"]
    where = (" AND " + " AND ".join(where_parts)) if where_parts else ""
    return _db_query(
        f"""
        SELECT f.id::text, f.type, f.title, f.description, f.category, f.priority,
               f.tags, f.affected_component, f.status,
               f.created_at::text, u.name AS author_name
        FROM feedback_tickets f
        LEFT JOIN users u ON u.id = f.author_id
        WHERE 1=1 {where}
        ORDER BY f.created_at DESC
        LIMIT 200
        """,
        params,
    )


def update_ticket_status(ticket_id: str, new_status: str) -> None:
    api_url, token = _resolve_api()
    if api_url and token:
        body = json.dumps({"status": new_status}).encode()
        req = urllib.request.Request(
            f"{api_url.rstrip('/')}/api/v1/feedback/{ticket_id}",
            data=body,
            method="PATCH",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
        )
        urllib.request.urlopen(req, timeout=10).read()
        return

    sets = ["status = %(status)s", "updated_at = now()"]
    params: dict[str, Any] = {"status": new_status, "id": ticket_id}
    if new_status in ("resolved", "closed"):
        sets.append("resolved_at = now()")
    _db_execute(
        f"UPDATE feedback_tickets SET {', '.join(sets)} WHERE id = %(id)s::uuid",
        params,
    )


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def print_ticket_row(t: dict) -> None:
    icon = TYPE_ICONS.get(t["type"], "[?]")
    pri_color = PRIORITY_COLORS.get(t.get("priority") or "", "")
    st_color = STATUS_COLORS.get(t.get("status") or "", "")
    tags = ", ".join(t["tags"]) if t.get("tags") else ""
    print(
        f"  {icon} {t['id'][:8]}  "
        f"{st_color}{t['status']:12}{RESET}  "
        f"{pri_color}{t['priority']:8}{RESET}  "
        f"{(t.get('category') or ''):12}  "
        f"{(t.get('title') or '')[:50]}"
    )
    if tags:
        print(f"              Tags: {tags}")


def _parse_filters(args: list[str]) -> dict:
    filters: dict[str, str] = {}
    if "--type" in args:
        filters["type"] = args[args.index("--type") + 1]
    if "--status" in args:
        filters["status"] = args[args.index("--status") + 1]
    return filters


def cmd_list(args: list[str]) -> None:
    tickets = list_tickets(_parse_filters(args))
    if not tickets:
        print("  Keine Tickets gefunden.")
        return

    print(f"\n  {'':2}{'ID':10}{'Status':14}{'Prio':10}{'Kategorie':14}Titel")
    print(f"  {'-' * 80}")
    for t in tickets:
        print_ticket_row(t)
    print(f"\n  {len(tickets)} Ticket(s)")


def _resolve_partial(ticket_id: str) -> dict | None:
    tickets = list_tickets({})
    return next((t for t in tickets if t["id"].startswith(ticket_id)), None)


def cmd_show(ticket_id: str) -> None:
    t = _resolve_partial(ticket_id)
    if not t:
        print(f"  Ticket '{ticket_id}' nicht gefunden.")
        return

    icon = TYPE_ICONS.get(t["type"], "[?]")
    pri_color = PRIORITY_COLORS.get(t.get("priority") or "", "")
    st_color = STATUS_COLORS.get(t.get("status") or "", "")

    print(f"\n  {icon} {t['title']}")
    print(f"  {'-' * 60}")
    print(f"  ID:         {t['id']}")
    print(f"  Typ:        {t['type']}")
    print(f"  Status:     {st_color}{t['status']}{RESET}")
    print(f"  Prioritaet: {pri_color}{t['priority']}{RESET}")
    print(f"  Kategorie:  {t.get('category')}")
    print(f"  Komponente: {t.get('affected_component') or '-'}")
    print(f"  Tags:       {', '.join(t.get('tags') or []) or '-'}")
    print(f"  Autor:      {t.get('author_name')}")
    print(f"  Erstellt:   {t.get('created_at')}")
    print(f"\n  Beschreibung:")
    print(f"  {t.get('description') or ''}")
    print()


def cmd_set(ticket_id: str, new_status: str) -> None:
    t = _resolve_partial(ticket_id)
    if not t:
        print(f"  Ticket '{ticket_id}' nicht gefunden.")
        return
    update_ticket_status(t["id"], new_status)
    st_color = STATUS_COLORS.get(new_status, "")
    print(f"  [OK] Ticket {t['id'][:8]} -> {st_color}{new_status}{RESET}")


def cmd_stats() -> None:
    tickets = list_tickets({})
    if not tickets:
        print("  Keine Tickets.")
        return

    by_status: dict[str, int] = {}
    by_type: dict[str, int] = {}
    by_priority: dict[str, int] = {}
    by_category: dict[str, int] = {}

    for t in tickets:
        by_status[t["status"]] = by_status.get(t["status"], 0) + 1
        by_type[t["type"]] = by_type.get(t["type"], 0) + 1
        by_priority[t["priority"]] = by_priority.get(t["priority"], 0) + 1
        category = t.get("category") or "—"
        by_category[category] = by_category.get(category, 0) + 1

    print(f"\n  Tickets gesamt: {len(tickets)}")
    print("\n  Nach Status:")
    for s, c in sorted(by_status.items(), key=lambda x: -x[1]):
        color = STATUS_COLORS.get(s, "")
        print(f"    {color}{s:15}{RESET} {c}")
    print("\n  Nach Typ:")
    for s, c in sorted(by_type.items(), key=lambda x: -x[1]):
        icon = TYPE_ICONS.get(s, "")
        print(f"    {icon} {s:13} {c}")
    print("\n  Nach Prioritaet:")
    for s, c in sorted(by_priority.items(), key=lambda x: -x[1]):
        color = PRIORITY_COLORS.get(s, "")
        print(f"    {color}{s:15}{RESET} {c}")
    print("\n  Nach Kategorie:")
    for s, c in sorted(by_category.items(), key=lambda x: -x[1]):
        print(f"    {s:15} {c}")
    print()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    args = sys.argv[1:]
    try:
        if not args or args[0].startswith("--"):
            cmd_list(args)
        elif args[0] == "show" and len(args) >= 2:
            cmd_show(args[1])
        elif args[0] == "set" and len(args) >= 3:
            cmd_set(args[1], args[2])
        elif args[0] == "close" and len(args) >= 2:
            cmd_set(args[1], "closed")
        elif args[0] == "stats":
            cmd_stats()
        else:
            print(__doc__)
    except RuntimeError as exc:
        print(f"  Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
