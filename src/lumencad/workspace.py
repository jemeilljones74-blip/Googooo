"""Local project registry for the LUMEN CAD development workspace.

This stores project metadata only. It is not multi-tenant storage, an account
system, or a substitute for durable encrypted customer document storage.
"""
from __future__ import annotations

import os
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STATUSES = {"draft", "in_review", "customer_accepted", "archived"}
DEFAULT_DB = "lumencad-workspace.sqlite3"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _db_path(db_path: str | Path | None) -> Path:
    raw = db_path if db_path is not None else os.environ.get("LUMENCAD_WORKSPACE_DB", DEFAULT_DB)
    path = Path(raw).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _connect(db_path: str | Path | None) -> sqlite3.Connection:
    connection = sqlite3.connect(_db_path(db_path), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_workspace(db_path: str | Path | None = None) -> None:
    """Create the local metadata registry if it does not already exist."""
    with _connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                project_id TEXT PRIMARY KEY,
                project_name TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL CHECK(status IN
                    ('draft', 'in_review', 'customer_accepted', 'archived')),
                revision INTEGER NOT NULL DEFAULT 1 CHECK(revision >= 1),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_projects_updated ON projects(updated_at DESC)"
        )


def create_project(
    project_name: str,
    description: str = "",
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Create a project metadata record and return it."""
    name = str(project_name).strip()
    detail = str(description).strip()
    if not name or len(name) > 120:
        raise ValueError("Project name must contain 1 to 120 characters.")
    if len(detail) > 2000:
        raise ValueError("Project description must not exceed 2,000 characters.")
    if any(ord(char) < 32 and char not in "\t\n\r" for char in name + detail):
        raise ValueError("Project metadata contains unsupported control characters.")
    now = _utc_now()
    record = {
        "project_id": str(uuid.uuid4()),
        "project_name": name,
        "description": detail,
        "status": "draft",
        "revision": 1,
        "created_at": now,
        "updated_at": now,
    }
    initialize_workspace(db_path)
    with _connect(db_path) as connection:
        connection.execute(
            """INSERT INTO projects
            (project_id, project_name, description, status, revision, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            tuple(record.values()),
        )
    return record


def list_projects(db_path: str | Path | None = None) -> list[dict[str, Any]]:
    """List project metadata, newest updates first."""
    initialize_workspace(db_path)
    with _connect(db_path) as connection:
        rows = connection.execute(
            """SELECT project_id, project_name, description, status, revision,
                      created_at, updated_at
               FROM projects ORDER BY updated_at DESC, project_id"""
        ).fetchall()
    return [dict(row) for row in rows]


def get_project(project_id: str, db_path: str | Path | None = None) -> dict[str, Any] | None:
    """Retrieve a project by its opaque UUID."""
    try:
        normalized = str(uuid.UUID(str(project_id)))
    except (ValueError, TypeError, AttributeError):
        return None
    initialize_workspace(db_path)
    with _connect(db_path) as connection:
        row = connection.execute(
            """SELECT project_id, project_name, description, status, revision,
                      created_at, updated_at
               FROM projects WHERE project_id = ?""",
            (normalized,),
        ).fetchone()
    return dict(row) if row else None


def update_project(
    project_id: str,
    *,
    expected_revision: int,
    project_name: str | None = None,
    description: str | None = None,
    status: str | None = None,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Update metadata using optimistic concurrency to prevent silent overwrites."""
    current = get_project(project_id, db_path)
    if current is None:
        raise KeyError("Project not found.")
    if isinstance(expected_revision, bool) or expected_revision != current["revision"]:
        raise ValueError("Project changed since it was opened; reload before updating.")
    name = current["project_name"] if project_name is None else str(project_name).strip()
    detail = current["description"] if description is None else str(description).strip()
    next_status = current["status"] if status is None else str(status).strip()
    if not name or len(name) > 120:
        raise ValueError("Project name must contain 1 to 120 characters.")
    if len(detail) > 2000:
        raise ValueError("Project description must not exceed 2,000 characters.")
    if next_status not in STATUSES:
        raise ValueError("Unsupported project status.")
    if any(ord(char) < 32 and char not in "\t\n\r" for char in name + detail):
        raise ValueError("Project metadata contains unsupported control characters.")
    now = _utc_now()
    with _connect(db_path) as connection:
        cursor = connection.execute(
            """UPDATE projects
               SET project_name = ?, description = ?, status = ?,
                   revision = revision + 1, updated_at = ?
               WHERE project_id = ? AND revision = ?""",
            (name, detail, next_status, now, current["project_id"], expected_revision),
        )
        if cursor.rowcount != 1:
            raise ValueError("Project changed since it was opened; reload before updating.")
    updated = get_project(current["project_id"], db_path)
    assert updated is not None
    return updated
