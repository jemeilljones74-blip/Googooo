"""Non-destructive integrity audit and signed, verified recovery-copy preparation.

Preparation is read-only: it never mutates source projects or restores over them.
The returned archive can be passed to the existing restore flow, which creates a
separate project. Private signing keys are never accepted by this module.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from io import BytesIO
from typing import Any, Mapping
from zipfile import ZIP_DEFLATED, ZipFile

from lumencad.backup import FORMAT, MANIFEST_NAME, inspect_backup
from lumencad.project_dna import canonical_json, sha256_hex, verify_manifest


def run_recovery_audit(store: Any, issuer: str, subject: str) -> dict:
    """Verify every owner-visible artifact and revision chain; return a JSON report."""
    started = datetime.now(timezone.utc).isoformat()
    report = {
        "schema": "LUMEN-CAD-recovery-audit-v1",
        "started_at": started,
        "mode": "READ_ONLY",
        "projects_checked": 0,
        "revisions_checked": 0,
        "artifacts_checked": 0,
        "bytes_verified": 0,
        "issues": [],
        "projects": [],
    }
    projects = store.list_projects(issuer, subject)
    report["projects_checked"] = len(projects)

    for project in projects:
        project_id = str(project["id"])
        project_report = {
            "project_id": project_id, "title": project.get("title", ""),
            "revision_count": 0, "artifact_count": 0, "verified_count": 0,
            "status": "HEALTHY",
        }
        try:
            revisions = store.list_revisions(issuer, subject, project_id)
            project_report["revision_count"] = len(revisions)
            report["revisions_checked"] += len(revisions)
            previous_id = None
            for revision in revisions:
                if revision.get("parent_revision_id") != previous_id:
                    raise IOError("Revision lineage is discontinuous")
                manifest = revision.get("manifest", {})
                if manifest.get("revision", {}).get("id") != revision.get("id"):
                    raise IOError("Revision manifest identity mismatch")
                if manifest.get("revision", {}).get("parent_revision_id") != revision.get("parent_revision_id"):
                    raise IOError("Revision manifest parent identity mismatch")
                previous_id = revision.get("id")
            if not revisions:
                report["issues"].append({
                    "project_id": project_id, "kind": "MISSING_REVISION_HISTORY",
                    "detail": "Project has no persisted revision snapshots.",
                })
                project_report["status"] = "DEGRADED"

            artifacts = store.list_artifacts(issuer, subject, project_id)
            project_report["artifact_count"] = len(artifacts)
            for artifact in artifacts:
                report["artifacts_checked"] += 1
                try:
                    metadata, payload = store.read_artifact(issuer, subject, str(artifact["id"]))
                    digest = hashlib.sha256(payload).hexdigest()
                    if (len(payload) != metadata["size_bytes"]
                            or digest != str(metadata["sha256"]).strip()):
                        raise IOError("Artifact size or SHA-256 mismatch")
                    project_report["verified_count"] += 1
                    report["bytes_verified"] += len(payload)
                except (FileNotFoundError, OSError, IOError, PermissionError) as exc:
                    report["issues"].append({
                        "project_id": project_id, "artifact_id": str(artifact.get("id", "")),
                        "kind": "ARTIFACT_READ_OR_INTEGRITY_FAILURE", "detail": str(exc),
                    })
                    project_report["status"] = "DEGRADED"
        except (OSError, IOError, PermissionError, ValueError, KeyError) as exc:
            report["issues"].append({
                "project_id": project_id, "kind": "PROJECT_METADATA_OR_REVISION_FAILURE",
                "detail": str(exc),
            })
            project_report["status"] = "DEGRADED"
        report["projects"].append(project_report)

    report["finished_at"] = datetime.now(timezone.utc).isoformat()
    report["status"] = "HEALTHY" if not report["issues"] else "REVIEW_REQUIRED"
    return report


def prepare_recovery_copy(
    store: Any, issuer: str, subject: str, project_id: str,
    signed_manifest: Mapping[str, Any], trusted_public_key_b64: str,
) -> dict:
    """Build an in-memory recovery archive only after signed DNA and source bytes verify.

    The signed manifest must correspond to an immutable revision already stored
    for this owner. No source project, artifact, or revision is changed.
    """
    if not isinstance(signed_manifest, Mapping):
        raise TypeError("A signed Project DNA manifest is required")
    verify_manifest(signed_manifest, trusted_public_key_b64)
    source_projects = {
        str(project["id"]): project for project in store.list_projects(issuer, subject)
    }
    project = source_projects.get(str(project_id))
    if project is None:
        raise PermissionError("Project does not exist or access is denied")
    unsigned_manifest = {key: value for key, value in signed_manifest.items() if key != "signature"}
    if unsigned_manifest.get("project", {}).get("id") != str(project_id):
        raise ValueError("Signed Project DNA project identity does not match the source")
    if unsigned_manifest.get("project", {}).get("title") != project.get("title"):
        raise ValueError("Signed Project DNA title does not match the source")

    revisions = store.list_revisions(issuer, subject, str(project_id))
    revision_id = unsigned_manifest.get("revision", {}).get("id")
    trusted_revision = next((row for row in revisions if row.get("id") == revision_id), None)
    if trusted_revision is None:
        raise ValueError("Signed manifest does not identify a stored source revision")
    if canonical_json(trusted_revision.get("manifest")) != canonical_json(unsigned_manifest):
        raise ValueError("Signed manifest does not match the immutable stored revision")

    source_artifacts = store.list_artifacts(issuer, subject, str(project_id))
    expected = unsigned_manifest.get("artifacts")
    if not isinstance(expected, list) or len(expected) != len(source_artifacts) or not expected:
        raise ValueError("Signed manifest artifact inventory is missing or incomplete")
    expected_by_id = {item.get("id"): item for item in expected if isinstance(item, Mapping)}
    if len(expected_by_id) != len(expected):
        raise ValueError("Signed manifest contains duplicate or invalid artifact IDs")

    archive_entries = []
    verified_bytes = 0
    for artifact in source_artifacts:
        artifact_id = str(artifact["id"])
        descriptor = expected_by_id.get(artifact_id)
        if descriptor is None:
            raise ValueError(f"Source artifact {artifact_id} is absent from signed Project DNA")
        metadata, payload = store.read_artifact(issuer, subject, artifact_id)
        digest = hashlib.sha256(payload).hexdigest()
        observed = {
            "id": artifact_id, "name": metadata["display_name"],
            "content_type": metadata["content_type"], "size_bytes": len(payload),
            "sha256": digest,
        }
        signed = {key: descriptor.get(key) for key in observed}
        if observed != signed:
            raise ValueError(f"Source artifact evidence does not match signed Project DNA: {metadata['display_name']}")
        if len(payload) != metadata["size_bytes"] or digest != metadata["sha256"]:
            raise IOError(f"Source artifact integrity check failed: {metadata['display_name']}")
        archive_entries.append({
            "id": artifact_id, "name": metadata["display_name"],
            "content_type": metadata["content_type"], "size_bytes": len(payload),
            "sha256": digest, "payload": payload,
        })
        verified_bytes += len(payload)
    if set(expected_by_id) != {str(item["id"]) for item in source_artifacts}:
        raise ValueError("Signed Project DNA contains artifacts absent from the source project")

    backup_manifest = {
        "format": FORMAT,
        "project": {"id": str(project_id), "title": project["title"]},
        "artifacts": [
            {key: item[key] for key in ("id", "name", "content_type", "size_bytes", "sha256")}
            for item in archive_entries
        ],
        "project_dna": dict(signed_manifest),
    }
    output = BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr(MANIFEST_NAME, json.dumps(backup_manifest, sort_keys=True, separators=(",", ":")))
        for item in archive_entries:
            archive.writestr(item["name"], item["payload"])
    archive_bytes = output.getvalue()

    verified = inspect_backup(archive_bytes, trusted_public_key_b64)
    if not verified.get("dna_verified") or verified.get("artifact_count") != len(archive_entries):
        raise IOError("Prepared recovery copy failed independent archive verification")
    report = {
        "schema": "LUMEN-CAD-recovery-copy-v1",
        "status": "VERIFIED_COPY_READY_FOR_SEPARATE_RESTORE",
        "mode": "READ_ONLY_SOURCE",
        "source_project_id": str(project_id),
        "source_revision_id": revision_id,
        "artifact_count": len(archive_entries),
        "bytes_verified": verified_bytes,
        "signed_manifest_sha256": sha256_hex(canonical_json(dict(signed_manifest))),
        "archive_sha256": hashlib.sha256(archive_bytes).hexdigest(),
        "source_modified": False,
        "restore_performed": False,
    }
    return {"report": report, "archive_bytes": archive_bytes}


def verify_recovery_copy(archive_bytes: bytes, trusted_public_key_b64: str) -> dict:
    """Independently re-open and verify a prepared archive before separate restore."""
    inspected = inspect_backup(archive_bytes, trusted_public_key_b64)
    if not inspected.get("dna_verified"):
        raise ValueError("Recovery copy is not backed by a trusted signed Project DNA manifest")
    return {
        "schema": "LUMEN-CAD-recovery-copy-verification-v1",
        "status": "VERIFIED",
        "dna_verified": True,
        "artifact_count": inspected["artifact_count"],
        "archive_sha256": hashlib.sha256(archive_bytes).hexdigest(),
        "restore_performed": False,
    }
