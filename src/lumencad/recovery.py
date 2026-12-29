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


def build_recovery_plan(audit_report: dict) -> dict:
    """Create a non-destructive recovery recommendation from an audit report.

    This function never restores, overwrites, deletes, or promotes artifacts.
    A clean current-state audit is necessary but not sufficient: a trusted
    backup/manifest signature and an operator-approved restore are still
    required before any recovery action.
    """
    if not isinstance(audit_report, dict):
        raise TypeError("audit_report must be a dictionary")
    if audit_report.get("mode") != "READ_ONLY":
        raise ValueError("Recovery planning requires a read-only audit")
    issues = audit_report.get("issues")
    projects = audit_report.get("projects")
    if not isinstance(issues, list) or not isinstance(projects, list):
        raise ValueError("Audit report is missing issues or projects")
    project_states = []
    for project in projects:
        if not isinstance(project, dict) or not project.get("project_id"):
            raise ValueError("Invalid project entry in audit report")
        project_states.append({
            "project_id": str(project["project_id"]),
            "status": str(project.get("status", "UNKNOWN")),
            "revision_count": int(project.get("revision_count", 0)),
            "artifact_count": int(project.get("artifact_count", 0)),
        })
    ready = audit_report.get("status") == "HEALTHY" and not issues and bool(project_states)
    return {
        "schema": "LUMEN-CAD-recovery-plan-v1",
        "mode": "PLAN_ONLY",
        "status": "ELIGIBLE_FOR_REVIEW" if ready else "BLOCKED",
        "restore_executed": False,
        "automatic_overwrite": False,
        "trusted_backup_signature_verified": False,
        "operator_approval_required": True,
        "projects": project_states,
        "blocking_issues": list(issues),
        "next_required_actions": (
            ["Verify trusted backup signature and provenance",
             "Compare candidate recovery artifacts with the trusted manifest",
             "Obtain explicit operator approval",
             "Restore to a separate staging location",
             "Re-run integrity and application tests before promotion"]
            if ready else
            ["Resolve audit issues or create a verified backup",
             "Re-run the read-only recovery audit"]
        ),
    }
