"""Account-scoped workspace repository prototype.

This module demonstrates tenant-scoped SQL access for development and tests.
It is NOT an authentication system: callers must supply an account_id obtained
from a verified server-side identity provider. Never accept account_id from a
browser form or query parameter. Production must use managed storage and
independent authorization review.
"""
from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _account(value: str) -> str:
    result = str(value).strip()
    if not result or len(result) > 200:
        raise ValueError("A verified account identifier is required.")
    return result


def _connect(path: str | Path) -> sqlite3.Connection:
    target = Path(path).expanduser()
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_tenant_workspace(db_path: str | Path) -> None:
    with _connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tenant_projects (
                project_id TEXT PRIMARY KEY,
                account_id TEXT NOT NULL,
                project_name TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_tenant_projects_owner "
            "ON tenant_projects(account_id, updated_at DESC)"
        )


def create_tenant_project(
    account_id: str,
    project_name: str,
    description: str = "",
    *,
    db_path: str | Path,
) -> dict[str, Any]:
    owner = _account(account_id)
    name, detail = str(project_name).strip(), str(description).strip()
    if not name or len(name) > 120:
        raise ValueError("Project name must contain 1 to 120 characters.")
    if len(detail) > 2000:
        raise ValueError("Project description must not exceed 2,000 characters.")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    record = {
        "project_id": str(uuid.uuid4()),
        "account_id": owner,
        "project_name": name,
        "description": detail,
        "created_at": now,
        "updated_at": now,
    }
    initialize_tenant_workspace(db_path)
    with _connect(db_path) as conn:
        conn.execute(
            """INSERT INTO tenant_projects
               (project_id, account_id, project_name, description, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            tuple(record.values()),
        )
    return record


def list_tenant_projects(account_id: str, *, db_path: str | Path) -> list[dict[str, Any]]:
    owner = _account(account_id)
    initialize_tenant_workspace(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            """SELECT project_id, account_id, project_name, description, created_at, updated_at
               FROM tenant_projects WHERE account_id = ?
               ORDER BY updated_at DESC, project_id""",
            (owner,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_tenant_project(
    account_id: str, project_id: str, *, db_path: str | Path
) -> dict[str, Any] | None:
    owner = _account(account_id)
    try:
        project = str(uuid.UUID(str(project_id)))
    except (ValueError, TypeError, AttributeError):
        return None
    initialize_tenant_workspace(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            """SELECT project_id, account_id, project_name, description, created_at, updated_at
               FROM tenant_projects WHERE account_id = ? AND project_id = ?""",
            (owner, project),
        ).fetchone()
    return dict(row) if row else None


def update_tenant_project(
    account_id: str,
    project_id: str,
    *,
    project_name: str,
    description: str,
    db_path: str | Path,
) -> dict[str, Any]:
    owner = _account(account_id)
    current = get_tenant_project(owner, project_id, db_path=db_path)
    if current is None:
        raise KeyError("Project not found.")
    name, detail = str(project_name).strip(), str(description).strip()
    if not name or len(name) > 120:
        raise ValueError("Project name must contain 1 to 120 characters.")
    if len(detail) > 2000:
        raise ValueError("Project description must not exceed 2,000 characters.")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        cursor = conn.execute(
            """UPDATE tenant_projects SET project_name = ?, description = ?, updated_at = ?
               WHERE account_id = ? AND project_id = ?""",
            (name, detail, now, owner, current["project_id"]),
        )
        if cursor.rowcount != 1:
            raise KeyError("Project not found.")
    result = get_tenant_project(owner, current["project_id"], db_path=db_path)
    assert result is not None
    return result
