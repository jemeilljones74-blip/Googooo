"""Managed PostgreSQL + private S3-compatible object storage persistence backend.

The bucket must remain private and use an organization-approved encryption/retention policy. This module never creates buckets, databases, access policies, or billing resources.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import uuid
from datetime import datetime, timezone

from lumencad.storage import owner_key
from lumencad.project_dna import build_manifest, canonical_json, sha256_hex

_SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ -]{0,119}$")


class CloudProjectStore:
    """PostgreSQL metadata with private, conditional-write S3-compatible object blobs."""

    def __init__(self, database_url: str, bucket_name: str):
        required = (
            "LUMENCAD_S3_ENDPOINT",
            "LUMENCAD_S3_ACCESS_KEY_ID",
            "LUMENCAD_S3_SECRET_ACCESS_KEY",
        )
        missing = [name for name in required if not os.environ.get(name)]
        if not database_url or not bucket_name or missing:
            names = ["DATABASE_URL", "LUMENCAD_S3_BUCKET", *missing]
            raise ValueError("Missing required storage configuration: " + ", ".join(names))
        import boto3
        import psycopg

        self._psycopg = psycopg
        self._s3 = boto3.client(
            "s3",
            endpoint_url=os.environ["LUMENCAD_S3_ENDPOINT"],
            region_name=os.environ.get("LUMENCAD_S3_REGION", "us-east-1"),
            aws_access_key_id=os.environ["LUMENCAD_S3_ACCESS_KEY_ID"],
            aws_secret_access_key=os.environ["LUMENCAD_S3_SECRET_ACCESS_KEY"],
        )
        self._bucket_name = bucket_name
        self._database_url = database_url

    @classmethod
    def from_environment(cls) -> "CloudProjectStore":
        return cls(
            os.environ.get("DATABASE_URL", ""),
            os.environ.get("LUMENCAD_S3_BUCKET", ""),
        )

    def _connect(self):
        return self._psycopg.connect(self._database_url)

    def initialize_schema(self) -> None:
        with self._connect() as db:
            with db.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS lumencad_projects (
                        id UUID PRIMARY KEY,
                        owner_key CHAR(64) NOT NULL,
                        title VARCHAR(160) NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
                    )
                """)
                cur.execute("""
                    CREATE INDEX IF NOT EXISTS lumencad_projects_owner_created
                    ON lumencad_projects(owner_key, created_at DESC)
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS lumencad_artifacts (
                        id UUID PRIMARY KEY,
                        project_id UUID NOT NULL REFERENCES lumencad_projects(id) ON DELETE CASCADE,
                        display_name VARCHAR(120) NOT NULL,
                        storage_name VARCHAR(80) NOT NULL UNIQUE,
                        content_type VARCHAR(160) NOT NULL,
                        size_bytes BIGINT NOT NULL CHECK(size_bytes >= 0),
                        sha256 CHAR(64) NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
                    )
                """)
                cur.execute("""
                    CREATE INDEX IF NOT EXISTS lumencad_artifacts_project_created
                    ON lumencad_artifacts(project_id, created_at)
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS lumencad_project_revisions (
                        id UUID PRIMARY KEY,
                        project_id UUID NOT NULL REFERENCES lumencad_projects(id) ON DELETE CASCADE,
                        parent_revision_id UUID,
                        created_at TIMESTAMPTZ NOT NULL,
                        manifest_json TEXT NOT NULL,
                        manifest_sha256 CHAR(64) NOT NULL
                    )
                """)
                cur.execute("""
                    CREATE INDEX IF NOT EXISTS lumencad_revisions_project_created
                    ON lumencad_project_revisions(project_id, created_at DESC)
                """)
                cur.execute("""
                    SELECT p.id FROM lumencad_projects p
                    WHERE NOT EXISTS (
                        SELECT 1 FROM lumencad_project_revisions r WHERE r.project_id = p.id
                    )
                """)
                for (existing_project_id,) in cur.fetchall():
                    self._record_revision(cur, str(existing_project_id))

    @staticmethod
    def _record_revision(cur, project_id: str) -> str:
        cur.execute("SELECT id, title FROM lumencad_projects WHERE id = %s", (project_id,))
        project = cur.fetchone()
        if project is None:
            raise ValueError("Project does not exist")
        cur.execute(
            """SELECT id FROM lumencad_project_revisions WHERE project_id = %s
               ORDER BY created_at DESC, id DESC LIMIT 1""",
            (project_id,),
        )
        parent = cur.fetchone()
        cur.execute(
            """SELECT id, display_name, content_type, size_bytes, sha256
               FROM lumencad_artifacts WHERE project_id = %s ORDER BY id""",
            (project_id,),
        )
        descriptors = [
            {"id": str(row[0]), "name": row[1], "content_type": row[2],
             "size_bytes": row[3], "sha256": row[4].strip()}
            for row in cur.fetchall()
        ]
        revision_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc)
        created_at_text = created_at.isoformat(timespec="microseconds").replace("+00:00", "Z")
        manifest = build_manifest(
            str(project[0]), project[1], descriptors,
            revision_id=revision_id,
            parent_revision_id=str(parent[0]) if parent else None,
            created_at=created_at_text,
        )
        manifest_json = canonical_json(manifest).decode("utf-8")
        manifest_digest = sha256_hex(manifest_json.encode("utf-8"))
        cur.execute(
            """INSERT INTO lumencad_project_revisions
               (id, project_id, parent_revision_id, created_at, manifest_json, manifest_sha256)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (revision_id, project_id, str(parent[0]) if parent else None,
             created_at, manifest_json, manifest_digest),
        )
        return revision_id

    def list_revisions(self, issuer: str, subject: str, project_id: str) -> list[dict]:
        with self._connect() as db:
            with db.cursor() as cur:
                cur.execute(
                    "SELECT id FROM lumencad_projects WHERE id = %s AND owner_key = %s",
                    (project_id, owner_key(issuer, subject)),
                )
                if cur.fetchone() is None:
                    raise PermissionError("Project does not exist or access is denied")
                cur.execute(
                    """SELECT id, parent_revision_id, created_at, manifest_json, manifest_sha256
                       FROM lumencad_project_revisions WHERE project_id = %s
                       ORDER BY created_at, id""",
                    (project_id,),
                )
                rows = cur.fetchall()
        revisions = []
        for row in rows:
            manifest_json = row[3]
            if sha256_hex(manifest_json.encode("utf-8")) != str(row[4]).strip():
                raise IOError("Stored project revision integrity check failed")
            revisions.append({
                "id": str(row[0]), "parent_revision_id": str(row[1]) if row[1] else None,
                "created_at": self._timestamp(row[2]), "manifest": json.loads(manifest_json),
                "manifest_sha256": str(row[4]).strip(),
            })
        return revisions

    def read_latest_revision(self, issuer: str, subject: str, project_id: str) -> dict | None:
        with self._connect() as db:
            with db.cursor() as cur:
                cur.execute(
                    "SELECT id FROM lumencad_projects WHERE id = %s AND owner_key = %s",
                    (project_id, owner_key(issuer, subject)),
                )
                if cur.fetchone() is None:
                    raise PermissionError("Project does not exist or access is denied")
                cur.execute(
                    """SELECT id, parent_revision_id, created_at, manifest_json, manifest_sha256
                       FROM lumencad_project_revisions WHERE project_id = %s
                       ORDER BY created_at DESC, id DESC LIMIT 1""",
                    (project_id,),
                )
                row = cur.fetchone()
        if row is None:
            return None
        manifest_json = row[3]
        manifest_bytes = manifest_json.encode("utf-8")
        if sha256_hex(manifest_bytes) != str(row[4]).strip():
            raise IOError("Stored project revision integrity check failed")
        return {"id": str(row[0]), "parent_revision_id": str(row[1]) if row[1] else None,
                "created_at": self._timestamp(row[2]), "manifest": json.loads(manifest_json),
                "manifest_sha256": str(row[4]).strip()}

    @staticmethod
    def _dict(cursor, row):
        return dict(zip((column.name for column in cursor.description), row))

    @staticmethod
    def _timestamp(value):
        return value.isoformat() if isinstance(value, datetime) else str(value)

    def create_project(self, issuer: str, subject: str, title: str) -> str:
        if not title.strip() or len(title) > 160:
            raise ValueError("Project title must contain 1–160 characters")
        project_id = str(uuid.uuid4())
        with self._connect() as db:
            with db.cursor() as cur:
                cur.execute(
                    "INSERT INTO lumencad_projects(id, owner_key, title) VALUES (%s, %s, %s)",
                    (project_id, owner_key(issuer, subject), title.strip()),
                )
                self._record_revision(cur, project_id)
        return project_id

    def list_projects(self, issuer: str, subject: str) -> list[dict]:
        with self._connect() as db:
            with db.cursor() as cur:
                cur.execute(
                    """SELECT id, title, created_at FROM lumencad_projects
                       WHERE owner_key = %s ORDER BY created_at DESC, id""",
                    (owner_key(issuer, subject),),
                )
                rows = [self._dict(cur, row) for row in cur.fetchall()]
        for row in rows:
            row["id"] = str(row["id"])
            row["created_at"] = self._timestamp(row["created_at"])
        return rows

    def add_artifact(self, issuer: str, subject: str, project_id: str,
                     display_name: str, payload: bytes, content_type: str) -> str:
        if not _SAFE_NAME.fullmatch(display_name) or display_name in {".", ".."}:
            raise ValueError("Artifact name contains unsupported characters")
        if not isinstance(payload, bytes):
            raise TypeError("Artifact payload must be bytes")
        if not content_type or len(content_type) > 160:
            raise ValueError("A valid content type is required")
        digest = hashlib.sha256(payload).hexdigest()
        artifact_id = str(uuid.uuid4())
        object_name = f"lumencad-artifacts/{artifact_id}.blob"
        with self._connect() as db:
            with db.cursor() as cur:
                cur.execute(
                    "SELECT id FROM lumencad_projects WHERE id = %s AND owner_key = %s",
                    (project_id, owner_key(issuer, subject)),
                )
                if cur.fetchone() is None:
                    raise PermissionError("Project does not exist or access is denied")
                # Conditional write prevents accidental overwrite.
                self._s3.put_object(Bucket=self._bucket_name, Key=object_name, Body=payload, ContentType=content_type, IfNoneMatch='*')
                try:
                    cur.execute(
                        """INSERT INTO lumencad_artifacts
                           (id, project_id, display_name, storage_name, content_type,
                            size_bytes, sha256)
                           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                        (artifact_id, project_id, display_name, object_name,
                         content_type, len(payload), digest),
                    )
                    self._record_revision(cur, project_id)
                except Exception:
                    self._s3.delete_object(Bucket=self._bucket_name, Key=object_name)
                    raise
        return artifact_id

    def list_artifacts(self, issuer: str, subject: str, project_id: str) -> list[dict]:
        with self._connect() as db:
            with db.cursor() as cur:
                cur.execute(
                    "SELECT id FROM lumencad_projects WHERE id = %s AND owner_key = %s",
                    (project_id, owner_key(issuer, subject)),
                )
                if cur.fetchone() is None:
                    raise PermissionError("Project does not exist or access is denied")
                cur.execute(
                    """SELECT id, display_name, content_type, size_bytes, sha256, created_at
                       FROM lumencad_artifacts WHERE project_id = %s
                       ORDER BY created_at, id""",
                    (project_id,),
                )
                rows = [self._dict(cur, row) for row in cur.fetchall()]
        for row in rows:
            row["id"] = str(row["id"])
            row["created_at"] = self._timestamp(row["created_at"])
        return rows

    def read_artifact(self, issuer: str, subject: str, artifact_id: str) -> tuple[dict, bytes]:
        with self._connect() as db:
            with db.cursor() as cur:
                cur.execute(
                    """SELECT a.id, a.display_name, a.storage_name, a.content_type,
                              a.size_bytes, a.sha256
                       FROM lumencad_artifacts a
                       JOIN lumencad_projects p ON p.id = a.project_id
                       WHERE a.id = %s AND p.owner_key = %s""",
                    (artifact_id, owner_key(issuer, subject)),
                )
                row = cur.fetchone()
                metadata = self._dict(cur, row) if row else None
        if metadata is None:
            raise PermissionError("Artifact does not exist or access is denied")
        response = self._s3.get_object(Bucket=self._bucket_name, Key=metadata["storage_name"])
        payload = response["Body"].read()
        if (len(payload) != metadata["size_bytes"]
                or hashlib.sha256(payload).hexdigest() != metadata["sha256"].strip()):
            raise IOError("Stored artifact integrity check failed")
        metadata["id"] = str(metadata["id"])
        return metadata, payload
