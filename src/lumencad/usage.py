"""Idempotent usage ledger primitives for completed LUMEN CAD jobs.

This local ledger is a development integration boundary only. Production use
requires authenticated account IDs, durable private storage, and reconciliation
with a trusted billing provider.
"""
from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _connect(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_usage_ledger(db_path: str | Path) -> None:
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS usage_events (
                event_id TEXT PRIMARY KEY,
                account_id TEXT NOT NULL,
                project_id TEXT NOT NULL,
                job_id TEXT NOT NULL,
                idempotency_key TEXT NOT NULL UNIQUE,
                usage_type TEXT NOT NULL,
                units INTEGER NOT NULL CHECK(units > 0),
                status TEXT NOT NULL CHECK(status = 'completed'),
                completed_at TEXT NOT NULL,
                UNIQUE(account_id, job_id, usage_type)
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_usage_account_date "
            "ON usage_events(account_id, completed_at)"
        )


def record_completed_job(
    *,
    account_id: str,
    project_id: str,
    job_id: str,
    idempotency_key: str,
    usage_type: str,
    units: int,
    db_path: str | Path,
) -> dict[str, Any]:
    """Record a completed billable event once; retries return the original event."""
    values = {
        "account_id": str(account_id).strip(),
        "project_id": str(project_id).strip(),
        "job_id": str(job_id).strip(),
        "idempotency_key": str(idempotency_key).strip(),
        "usage_type": str(usage_type).strip(),
    }
    if any(not value for value in values.values()):
        raise ValueError("Account, project, job, idempotency, and usage identifiers are required.")
    if isinstance(units, bool) or not isinstance(units, int) or units <= 0:
        raise ValueError("Usage units must be a positive integer.")

    initialize_usage_ledger(db_path)
    with _connect(db_path) as conn:
        existing = conn.execute(
            "SELECT * FROM usage_events WHERE idempotency_key = ?",
            (values["idempotency_key"],),
        ).fetchone()
        if existing:
            row = dict(existing)
            expected = (
                values["account_id"], values["project_id"], values["job_id"],
                values["usage_type"], units,
            )
            actual = (
                row["account_id"], row["project_id"], row["job_id"],
                row["usage_type"], row["units"],
            )
            if actual != expected:
                raise ValueError("Idempotency key was already used for a different usage event.")
            return row

        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        event_id = str(uuid.uuid4())
        try:
            conn.execute(
                """
                INSERT INTO usage_events
                (event_id, account_id, project_id, job_id, idempotency_key,
                 usage_type, units, status, completed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'completed', ?)
                """,
                (
                    event_id, values["account_id"], values["project_id"],
                    values["job_id"], values["idempotency_key"],
                    values["usage_type"], units, now,
                ),
            )
        except sqlite3.IntegrityError as exc:
            raise ValueError("This job has already been recorded for this account and usage type.") from exc
        row = conn.execute(
            "SELECT * FROM usage_events WHERE event_id = ?", (event_id,)
        ).fetchone()
        return dict(row)


def get_account_usage(
    account_id: str,
    *,
    db_path: str | Path,
) -> list[dict[str, Any]]:
    """Return completed usage events for one account, newest first."""
    account = str(account_id).strip()
    if not account:
        raise ValueError("Account identifier is required.")
    initialize_usage_ledger(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT event_id, account_id, project_id, job_id, usage_type,
                   units, status, completed_at
            FROM usage_events
            WHERE account_id = ?
            ORDER BY completed_at DESC, event_id
            """,
            (account,),
        ).fetchall()
    return [dict(row) for row in rows]
