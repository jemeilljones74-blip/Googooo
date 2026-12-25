"""One-way migration from the local SQLite store to PostgreSQL + S3-compatible object storage.

Run only after a database and private bucket have been provisioned and backed
up. This script is intentionally not invoked by application startup.
"""
from __future__ import annotations

import argparse
import hashlib
import sqlite3
from pathlib import Path

from botocore.exceptions import ClientError

from lumencad.storage import ProjectStore
from lumencad.cloud_storage import CloudProjectStore


def migrate(source_dir: str) -> tuple[int, int]:
    # Refuse to let ProjectStore create a new empty source directory/database.
    source_root = Path(source_dir).expanduser().resolve()
    source_db = source_root / "lumencad.sqlite3"
    source_blobs = source_root / "artifacts"
    if not source_db.is_file() or not source_blobs.is_dir():
        raise FileNotFoundError(
            f"Expected an existing LUMEN CAD data directory with {source_db} and artifacts/"
        )
    source = ProjectStore(source_root)
    target = CloudProjectStore.from_environment()
    target.initialize_schema()
    db = sqlite3.connect(source.database)
    db.row_factory = sqlite3.Row
    projects = db.execute(
        "SELECT id, owner_key, title, created_at FROM projects ORDER BY created_at, id"
    ).fetchall()
    migrated_projects = 0
    migrated_artifacts = 0

    with target._connect() as remote:
        with remote.cursor() as cur:
            for project in projects:
                cur.execute(
                    """INSERT INTO lumencad_projects(id, owner_key, title, created_at)
                       VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO NOTHING""",
                    (project["id"], project["owner_key"], project["title"], project["created_at"]),
                )
                migrated_projects += cur.rowcount
                artifacts = db.execute(
                    """SELECT id, project_id, display_name, storage_name, content_type,
                              size_bytes, sha256, created_at
                       FROM artifacts WHERE project_id = ? ORDER BY created_at, id""",
                    (project["id"],),
                ).fetchall()
                for artifact in artifacts:
                    payload = (source.blob_root / artifact["storage_name"]).read_bytes()
                    if (len(payload) != artifact["size_bytes"]
                            or hashlib.sha256(payload).hexdigest() != artifact["sha256"]):
                        raise IOError(f"Source artifact integrity failed: {artifact['id']}")
                    object_name = f"lumencad-artifacts/{artifact['id']}.blob"
                    try:
                        target._s3.head_object(Bucket=target._bucket_name, Key=object_name)
                    except ClientError as exc:
                        status = exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
                        code = exc.response.get("Error", {}).get("Code")
                        if status != 404 and code not in {"404", "NoSuchKey", "NotFound"}:
                            raise
                        target._s3.put_object(
                            Bucket=target._bucket_name,
                            Key=object_name,
                            Body=payload,
                            ContentType=artifact["content_type"],
                            IfNoneMatch="*",
                        )
                    else:
                        # Reuse an object left by an interrupted migration only
                        # when its bytes exactly match the verified source.
                        existing_payload = target._s3.get_object(
                            Bucket=target._bucket_name, Key=object_name
                        )["Body"].read()
                        if (len(existing_payload) != len(payload)
                                or hashlib.sha256(existing_payload).hexdigest()
                                != hashlib.sha256(payload).hexdigest()):
                            raise IOError(
                                f"Destination object conflicts with source artifact: {artifact['id']}"
                            )
                    cur.execute(
                        """INSERT INTO lumencad_artifacts
                           (id, project_id, display_name, storage_name, content_type,
                            size_bytes, sha256, created_at)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                           ON CONFLICT (id) DO NOTHING""",
                        (artifact["id"], artifact["project_id"], artifact["display_name"],
                         object_name, artifact["content_type"], artifact["size_bytes"],
                         artifact["sha256"], artifact["created_at"]),
                    )
                    migrated_artifacts += cur.rowcount
    db.close()
    return migrated_projects, migrated_artifacts


def main():
    parser = argparse.ArgumentParser(description="Migrate local LUMEN CAD data to PostgreSQL/S3-compatible storage")
    parser.add_argument("--source-dir", required=True, help="Existing LUMENCAD_DATA_DIR")
    args = parser.parse_args()
    projects, artifacts = migrate(args.source_dir)
    print(f"Migration complete: {projects} projects, {artifacts} artifacts inserted.")


if __name__ == "__main__":
    main()
