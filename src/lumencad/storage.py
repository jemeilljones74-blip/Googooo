"""Private, owner-scoped local persistence for LUMEN CAD projects.

The storage root must be a private persistent volume in hosted deployments.
This module intentionally exposes no public file paths and checks ownership
on every project and artifact read.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import tempfile
from contextlib import contextmanager
import uuid
from pathlib import Path
from typing import Iterable
from datetime import datetime, timezone

from lumencad.project_dna import build_manifest, canonical_json, sha256_hex


_SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ -]{0,119}$")


def owner_key(issuer: str, subject: str) -> str:
    if not issuer.strip() or not subject.strip():
        raise ValueError("A verified issuer and subject are required")
    return hashlib.sha256((issuer + "\0" + subject).encode("utf-8")).hexdigest()


class ProjectStore:
    """SQLite metadata plus private filesystem blobs on a persistent volume."""

    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()
        self.blob_root = self.root / "artifacts"
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.blob_root.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self.root, 0o700)
        os.chmod(self.blob_root, 0o700)
        self.database = self.root / "lumencad.sqlite3"
        self._initialize()
        if self.database.exists():
            os.chmod(self.database, 0o600)

    @classmethod
    def from_environment(cls):
        # Railway managed storage is selected only when all service settings exist.
        database_url = os.environ.get("DATABASE_URL")
        bucket_name = os.environ.get("LUMENCAD_S3_BUCKET")
        s3_settings = ("LUMENCAD_S3_ENDPOINT", "LUMENCAD_S3_ACCESS_KEY_ID", "LUMENCAD_S3_SECRET_ACCESS_KEY")
        if database_url or bucket_name or any(os.environ.get(k) for k in s3_settings):
            if not database_url or not bucket_name or not all(os.environ.get(k) for k in s3_settings):
                raise RuntimeError("DATABASE_URL and all LUMENCAD_S3_* settings must be configured together")
            from lumencad.cloud_storage import CloudProjectStore
            return CloudProjectStore(database_url, bucket_name)
        return cls(os.environ.get("LUMENCAD_DATA_DIR", ".lumencad-data"))

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.database, timeout=15)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connect() as db:
            db.execute("PRAGMA journal_mode = WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS projects (
                    id TEXT PRIMARY KEY,
                    owner_key TEXT NOT NULL,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
                );
                CREATE INDEX IF NOT EXISTS projects_owner_created
                    ON projects(owner_key, created_at DESC);
                CREATE TABLE IF NOT EXISTS artifacts (
                    id TEXT PRIMARY KEY,
                    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                    display_name TEXT NOT NULL,
                    storage_name TEXT NOT NULL UNIQUE,
                    content_type TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL CHECK(size_bytes >= 0),
                    sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
                );
                CREATE INDEX IF NOT EXISTS artifacts_project_created
                    ON artifacts(project_id, created_at);
                CREATE TABLE IF NOT EXISTS project_revisions (
                    id TEXT PRIMARY KEY,
                    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                    parent_revision_id TEXT,
                    created_at TEXT NOT NULL,
                    manifest_json TEXT NOT NULL,
                    manifest_sha256 TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS project_revisions_project_created
                    ON project_revisions(project_id, created_at DESC);
            """)
            missing = db.execute(
                """SELECT p.id FROM projects p
                   WHERE NOT EXISTS (
                       SELECT 1 FROM project_revisions r WHERE r.project_id = p.id
                   )"""
            ).fetchall()
            for row in missing:
                self._record_revision(db, row["id"])

    @staticmethod
    def _record_revision(db, project_id: str) -> str:
        project = db.execute(
            "SELECT id, title FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
        if project is None:
            raise ValueError("Project does not exist")
        parent = db.execute(
            """SELECT id FROM project_revisions WHERE project_id = ?
               ORDER BY created_at DESC, id DESC LIMIT 1""",
            (project_id,),
        ).fetchone()
        rows = db.execute(
            """SELECT id, display_name, content_type, size_bytes, sha256
               FROM artifacts WHERE project_id = ? ORDER BY id""",
            (project_id,),
        ).fetchall()
        descriptors = [
            {"id": row["id"], "name": row["display_name"],
             "content_type": row["content_type"], "size_bytes": row["size_bytes"],
             "sha256": row["sha256"]}
            for row in rows
        ]
        revision_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
        manifest = build_manifest(
            project["id"], project["title"], descriptors,
            revision_id=revision_id,
            parent_revision_id=parent["id"] if parent else None,
            created_at=created_at,
        )
        manifest_json = canonical_json(manifest).decode("utf-8")
        manifest_digest = sha256_hex(manifest_json.encode("utf-8"))
        db.execute(
            """INSERT INTO project_revisions
               (id, project_id, parent_revision_id, created_at, manifest_json, manifest_sha256)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (revision_id, project_id, parent["id"] if parent else None,
             created_at, manifest_json, manifest_digest),
        )
        return revision_id

    def list_revisions(self, issuer: str, subject: str, project_id: str) -> list[dict]:
        with self._connect() as db:
            project = db.execute(
                "SELECT id FROM projects WHERE id = ? AND owner_key = ?",
                (project_id, owner_key(issuer, subject)),
            ).fetchone()
            if project is None:
                raise PermissionError("Project does not exist or access is denied")
            rows = db.execute(
                """SELECT id, parent_revision_id, created_at, manifest_json, manifest_sha256
                   FROM project_revisions WHERE project_id = ?
                   ORDER BY created_at, id""",
                (project_id,),
            ).fetchall()
        revisions = []
        for row in rows:
            manifest_bytes = row["manifest_json"].encode("utf-8")
            if sha256_hex(manifest_bytes) != row["manifest_sha256"]:
                raise IOError("Stored project revision integrity check failed")
            revisions.append({
                "id": row["id"], "parent_revision_id": row["parent_revision_id"],
                "created_at": row["created_at"], "manifest": json.loads(row["manifest_json"]),
                "manifest_sha256": row["manifest_sha256"],
            })
        return revisions

    def read_latest_revision(self, issuer: str, subject: str, project_id: str) -> dict | None:
        with self._connect() as db:
            project = db.execute(
                "SELECT id FROM projects WHERE id = ? AND owner_key = ?",
                (project_id, owner_key(issuer, subject)),
            ).fetchone()
            if project is None:
                raise PermissionError("Project does not exist or access is denied")
            row = db.execute(
                """SELECT id, parent_revision_id, created_at, manifest_json, manifest_sha256
                   FROM project_revisions WHERE project_id = ?
                   ORDER BY created_at DESC, id DESC LIMIT 1""",
                (project_id,),
            ).fetchone()
        if row is None:
            return None
        manifest_bytes = row["manifest_json"].encode("utf-8")
        if sha256_hex(manifest_bytes) != row["manifest_sha256"]:
            raise IOError("Stored project revision integrity check failed")
        return {"id": row["id"], "parent_revision_id": row["parent_revision_id"],
                "created_at": row["created_at"], "manifest": json.loads(row["manifest_json"]),
                "manifest_sha256": row["manifest_sha256"]}

    def create_project(self, issuer: str, subject: str, title: str) -> str:
        if not title.strip() or len(title) > 160:
            raise ValueError("Project title must contain 1–160 characters")
        project_id = str(uuid.uuid4())
        with self._connect() as db:
            db.execute(
                "INSERT INTO projects(id, owner_key, title) VALUES (?, ?, ?)",
                (project_id, owner_key(issuer, subject), title.strip()),
            )
            self._record_revision(db, project_id)
        return project_id

    def list_projects(self, issuer: str, subject: str) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT id, title, created_at FROM projects "
                "WHERE owner_key = ? ORDER BY created_at DESC, id",
                (owner_key(issuer, subject),),
            ).fetchall()
        return [dict(row) for row in rows]

    def add_artifact(
        self, issuer: str, subject: str, project_id: str, display_name: str,
        payload: bytes, content_type: str,
    ) -> str:
        if not _SAFE_NAME.fullmatch(display_name) or display_name in {".", ".."}:
            raise ValueError("Artifact name contains unsupported characters")
        if not isinstance(payload, bytes):
            raise TypeError("Artifact payload must be bytes")
        if not content_type or len(content_type) > 160:
            raise ValueError("A valid content type is required")
        artifact_id = str(uuid.uuid4())
        storage_name = artifact_id + ".blob"
        destination = self.blob_root / storage_name
        digest = hashlib.sha256(payload).hexdigest()
        with self._connect() as db:
            project = db.execute(
                "SELECT id FROM projects WHERE id = ? AND owner_key = ?",
                (project_id, owner_key(issuer, subject)),
            ).fetchone()
            if project is None:
                raise PermissionError("Project does not exist or access is denied")
            fd, temp_name = tempfile.mkstemp(prefix=".upload-", dir=self.blob_root)
            try:
                with os.fdopen(fd, "wb") as handle:
                    handle.write(payload)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temp_name, destination)
                db.execute(
                    "INSERT INTO artifacts(id, project_id, display_name, storage_name, "
                    "content_type, size_bytes, sha256) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (artifact_id, project_id, display_name, storage_name,
                     content_type, len(payload), digest),
                )
                self._record_revision(db, project_id)
            except Exception:
                try:
                    os.unlink(temp_name)
                except FileNotFoundError:
                    pass
                destination.unlink(missing_ok=True)
                raise
        return artifact_id

    def list_artifacts(self, issuer: str, subject: str, project_id: str) -> list[dict]:
        with self._connect() as db:
            project = db.execute(
                "SELECT id FROM projects WHERE id = ? AND owner_key = ?",
                (project_id, owner_key(issuer, subject)),
            ).fetchone()
            if project is None:
                raise PermissionError("Project does not exist or access is denied")
            rows = db.execute(
                "SELECT id, display_name, content_type, size_bytes, sha256, created_at "
                "FROM artifacts WHERE project_id = ? ORDER BY created_at, id",
                (project_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def read_artifact(self, issuer: str, subject: str, artifact_id: str) -> tuple[dict, bytes]:
        with self._connect() as db:
            row = db.execute(
                "SELECT a.id, a.display_name, a.storage_name, a.content_type, "
                "a.size_bytes, a.sha256 FROM artifacts a "
                "JOIN projects p ON p.id = a.project_id "
                "WHERE a.id = ? AND p.owner_key = ?",
                (artifact_id, owner_key(issuer, subject)),
            ).fetchone()
        if row is None:
            raise PermissionError("Artifact does not exist or access is denied")
        path = (self.blob_root / row["storage_name"]).resolve()
        if path.parent != self.blob_root.resolve():
            raise PermissionError("Invalid artifact storage reference")
        payload = path.read_bytes()
        if len(payload) != row["size_bytes"] or hashlib.sha256(payload).hexdigest() != row["sha256"]:
            raise IOError("Stored artifact integrity check failed")
        return dict(row), payload
