"""Non-financial LUMEN CAD offer catalog and project-request domain records.

This module deliberately contains no prices, payment methods, checkout logic,
or paid-entitlement mutation. Requests track requested work only.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import Literal
import uuid

RequestStatus = Literal[
    "draft", "submitted", "accepted", "in_progress", "delivered", "cancelled"
]

CATALOG_VERSION = "1.0"

@dataclass(frozen=True)
class Offer:
    key: str
    name: str
    offer_type: Literal["free", "one_time", "subscription", "contract"]
    summary: str
    availability: Literal["available", "not_purchasable", "sales_led"]
    limitations: tuple[str, ...]

OFFER_CATALOG: dict[str, Offer] = {
    "explorer": Offer(
        "explorer", "Explorer", "free",
        "Limited evaluation workflow and preview.",
        "available",
        ("Evaluation scope only; feature limits must match the deployed application.",),
    ),
    "project_package": Offer(
        "project_package", "Project Engineering Package", "one_time",
        "Reviewed, identified project deliverable with provenance files.",
        "not_purchasable",
        ("Offer definition only; paid checkout and paid delivery are not enabled.",),
    ),
    "studio_monthly": Offer(
        "studio_monthly", "Studio", "subscription",
        "Professional capacity and advanced workflows only as shipped.",
        "not_purchasable",
        ("Do not advertise capabilities that are not deployed and tested.",),
    ),
    "enterprise_contract": Offer(
        "enterprise_contract", "Enterprise", "contract",
        "Contract-defined seats, capabilities, and support when staffed.",
        "sales_led",
        ("Requires a separately reviewed commercial agreement.",),
    ),
}

_ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "draft": {"submitted", "cancelled"},
    "submitted": {"accepted", "cancelled"},
    "accepted": {"in_progress", "cancelled"},
    "in_progress": {"delivered", "cancelled"},
    "delivered": set(),
    "cancelled": set(),
}

@dataclass(frozen=True)
class ProjectRequest:
    """Non-financial request linking an authenticated owner, project and offer."""

    request_id: str
    owner_key: str
    project_id: str
    offer_key: str
    catalog_version: str
    deliverables: tuple[str, ...]
    status: RequestStatus
    created_at: str
    updated_at: str
    scope_summary: str = ""

    @classmethod
    def create(
        cls,
        *,
        owner_key: str,
        project_id: str,
        offer_key: str,
        deliverables: tuple[str, ...],
        scope_summary: str = "",
    ) -> "ProjectRequest":
        if not owner_key.strip() or not project_id.strip():
            raise ValueError("An authenticated owner key and project ID are required")
        if offer_key not in OFFER_CATALOG:
            raise ValueError("Unknown catalog offer")
        if not deliverables or any(not item.strip() for item in deliverables):
            raise ValueError("At least one non-empty deliverable is required")
        if any(len(item) > 160 for item in deliverables):
            raise ValueError("Deliverable names must be 160 characters or fewer")
        now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        return cls(
            request_id=str(uuid.uuid4()),
            owner_key=owner_key,
            project_id=project_id,
            offer_key=offer_key,
            catalog_version=CATALOG_VERSION,
            deliverables=tuple(deliverables),
            status="draft",
            created_at=now,
            updated_at=now,
            scope_summary=scope_summary[:2000],
        )

    def transition(self, new_status: RequestStatus) -> "ProjectRequest":
        if new_status not in _ALLOWED_TRANSITIONS[self.status]:
            raise ValueError(f"Invalid request status transition: {self.status} -> {new_status}")
        now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        return replace(self, status=new_status, updated_at=now)


class ProjectRequestStore:
    """SQLite persistence for non-financial project requests, scoped by owner key."""

    def __init__(self, database_path):
        import sqlite3
        from pathlib import Path

        self.database_path = str(Path(database_path))
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.database_path) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS project_requests (
                    request_id TEXT PRIMARY KEY,
                    owner_key TEXT NOT NULL,
                    project_id TEXT NOT NULL,
                    offer_key TEXT NOT NULL,
                    catalog_version TEXT NOT NULL,
                    deliverables_json TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    scope_summary TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE INDEX IF NOT EXISTS project_requests_owner_created
                ON project_requests(owner_key, created_at DESC)
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS project_request_events (
                    event_id TEXT PRIMARY KEY,
                    request_id TEXT NOT NULL REFERENCES project_requests(request_id),
                    owner_key TEXT NOT NULL,
                    from_status TEXT,
                    to_status TEXT NOT NULL,
                    occurred_at TEXT NOT NULL
                )
            """)

    def create(self, request: ProjectRequest) -> ProjectRequest:
        import json
        import sqlite3

        with sqlite3.connect(self.database_path) as db:
            db.execute(
                """INSERT INTO project_requests
                   (request_id, owner_key, project_id, offer_key, catalog_version,
                    deliverables_json, status, created_at, updated_at, scope_summary)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (request.request_id, request.owner_key, request.project_id,
                 request.offer_key, request.catalog_version,
                 json.dumps(request.deliverables), request.status,
                 request.created_at, request.updated_at, request.scope_summary),
            )
            db.execute(
                """INSERT INTO project_request_events
                   (event_id, request_id, owner_key, from_status, to_status, occurred_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (str(uuid.uuid4()), request.request_id, request.owner_key,
                 None, request.status, request.created_at),
            )
        return request

    def get(self, owner_key: str, request_id: str) -> ProjectRequest:
        import json
        import sqlite3

        with sqlite3.connect(self.database_path) as db:
            db.row_factory = sqlite3.Row
            row = db.execute(
                "SELECT * FROM project_requests WHERE request_id = ? AND owner_key = ?",
                (request_id, owner_key),
            ).fetchone()
        if row is None:
            raise PermissionError("Request does not exist or access is denied")
        return ProjectRequest(
            request_id=row["request_id"], owner_key=row["owner_key"],
            project_id=row["project_id"], offer_key=row["offer_key"],
            catalog_version=row["catalog_version"],
            deliverables=tuple(json.loads(row["deliverables_json"])),
            status=row["status"], created_at=row["created_at"],
            updated_at=row["updated_at"], scope_summary=row["scope_summary"],
        )

    def transition(self, owner_key: str, request_id: str, new_status: RequestStatus) -> ProjectRequest:
        import sqlite3

        with sqlite3.connect(self.database_path, timeout=15) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT status FROM project_requests WHERE request_id = ? AND owner_key = ?",
                (request_id, owner_key),
            ).fetchone()
            if row is None:
                raise PermissionError("Request does not exist or access is denied")
            current = row[0]
            if new_status not in _ALLOWED_TRANSITIONS[current]:
                raise ValueError(f"Invalid request status transition: {current} -> {new_status}")
            updated = self.get(owner_key, request_id).transition(new_status)
            db.execute(
                "UPDATE project_requests SET status = ?, updated_at = ? WHERE request_id = ? AND owner_key = ?",
                (updated.status, updated.updated_at, request_id, owner_key),
            )
            db.execute(
                """INSERT INTO project_request_events
                   (event_id, request_id, owner_key, from_status, to_status, occurred_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (str(uuid.uuid4()), request_id, owner_key, current,
                 new_status, updated.updated_at),
            )
        return updated

    def events(self, owner_key: str, request_id: str) -> list[dict]:
        import sqlite3

        with sqlite3.connect(self.database_path) as db:
            db.row_factory = sqlite3.Row
            owned = db.execute(
                "SELECT 1 FROM project_requests WHERE request_id = ? AND owner_key = ?",
                (request_id, owner_key),
            ).fetchone()
            if owned is None:
                raise PermissionError("Request does not exist or access is denied")
            rows = db.execute(
                """SELECT from_status, to_status, occurred_at
                   FROM project_request_events
                   WHERE request_id = ? AND owner_key = ?
                   ORDER BY occurred_at, event_id""",
                (request_id, owner_key),
            ).fetchall()
        return [dict(row) for row in rows]

    def list_for_owner(self, owner_key: str, limit: int = 50) -> list[ProjectRequest]:
        import json
        import sqlite3

        if not owner_key.strip():
            raise ValueError("An authenticated owner key is required")
        with sqlite3.connect(self.database_path) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute(
                """SELECT * FROM project_requests
                   WHERE owner_key = ? ORDER BY created_at DESC LIMIT ?""",
                (owner_key, max(1, min(int(limit), 200))),
            ).fetchall()
        return [
            ProjectRequest(
                request_id=row["request_id"], owner_key=row["owner_key"],
                project_id=row["project_id"], offer_key=row["offer_key"],
                catalog_version=row["catalog_version"],
                deliverables=tuple(json.loads(row["deliverables_json"])),
                status=row["status"], created_at=row["created_at"],
                updated_at=row["updated_at"], scope_summary=row["scope_summary"],
            )
            for row in rows
        ]
