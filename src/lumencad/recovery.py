"""Non-destructive LUMEN CAD recovery audit.

This module only reads metadata and stored bytes. It never deletes, overwrites,
repairs, or imports data. Repair actions require a separate reviewed workflow.
"""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any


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
            "project_id": project_id,
            "title": project.get("title", ""),
            "revision_count": 0,
            "artifact_count": 0,
            "verified_count": 0,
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
                previous_id = revision.get("id")
            if not revisions:
                report["issues"].append({
                    "project_id": project_id,
                    "kind": "MISSING_REVISION_HISTORY",
                    "detail": "Project has no persisted revision snapshots.",
                })
                project_report["status"] = "DEGRADED"

            artifacts = store.list_artifacts(issuer, subject, project_id)
            project_report["artifact_count"] = len(artifacts)
            for artifact in artifacts:
                report["artifacts_checked"] += 1
                try:
                    metadata, payload = store.read_artifact(
                        issuer, subject, str(artifact["id"])
                    )
                    digest = hashlib.sha256(payload).hexdigest()
                    if (len(payload) != metadata["size_bytes"]
                            or digest != str(metadata["sha256"]).strip()):
                        raise IOError("Artifact size or SHA-256 mismatch")
                    project_report["verified_count"] += 1
                    report["bytes_verified"] += len(payload)
                except (FileNotFoundError, OSError, IOError, PermissionError) as exc:
                    report["issues"].append({
                        "project_id": project_id,
                        "artifact_id": str(artifact.get("id", "")),
                        "kind": "ARTIFACT_READ_OR_INTEGRITY_FAILURE",
                        "detail": str(exc),
                    })
                    project_report["status"] = "DEGRADED"
        except (OSError, IOError, PermissionError, ValueError, KeyError) as exc:
            report["issues"].append({
                "project_id": project_id,
                "kind": "PROJECT_METADATA_OR_REVISION_FAILURE",
                "detail": str(exc),
            })
            project_report["status"] = "DEGRADED"
        report["projects"].append(project_report)

    report["finished_at"] = datetime.now(timezone.utc).isoformat()
    report["status"] = "HEALTHY" if not report["issues"] else "REVIEW_REQUIRED"
    return report
