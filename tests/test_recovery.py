import hashlib

import pytest

from lumencad.recovery import run_recovery_audit
from lumencad.storage import ProjectStore


def test_recovery_audit_verifies_artifacts_and_revision_chain(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer", "subject", "Recovery test")
    store.add_artifact("issuer", "subject", project, "part.stl", b"mesh", "model/stl")

    report = run_recovery_audit(store, "issuer", "subject")

    assert report["mode"] == "READ_ONLY"
    assert report["status"] == "HEALTHY"
    assert report["projects_checked"] == 1
    assert report["revisions_checked"] == 2
    assert report["artifacts_checked"] == 1
    assert report["bytes_verified"] == 4
    assert report["issues"] == []


def test_recovery_audit_reports_missing_or_corrupt_artifact(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer", "subject", "Recovery test")
    artifact = store.add_artifact("issuer", "subject", project, "part.stl", b"mesh", "model/stl")
    with store._connect() as db:
        row = db.execute("SELECT storage_name FROM artifacts WHERE id = ?", (artifact,)).fetchone()
    (store.blob_root / row["storage_name"]).write_bytes(b"changed")

    report = run_recovery_audit(store, "issuer", "subject")

    assert report["status"] == "REVIEW_REQUIRED"
    assert report["issues"][0]["kind"] == "ARTIFACT_READ_OR_INTEGRITY_FAILURE"


def test_recovery_audit_is_owner_scoped(tmp_path):
    store = ProjectStore(tmp_path)
    store.create_project("issuer-a", "subject-a", "Private")
    report = run_recovery_audit(store, "issuer-b", "subject-b")
    assert report["projects_checked"] == 0
    assert report["status"] == "HEALTHY"


def test_recovery_plan_is_review_only_and_never_executes_restore(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("issuer", "subject", "Plan test")
    store.add_artifact("issuer", "subject", project, "part.stl", b"mesh", "model/stl")
    audit = run_recovery_audit(store, "issuer", "subject")

    from lumencad.recovery import build_recovery_plan
    plan = build_recovery_plan(audit)

    assert plan["status"] == "ELIGIBLE_FOR_REVIEW"
    assert plan["mode"] == "PLAN_ONLY"
    assert plan["restore_executed"] is False
    assert plan["automatic_overwrite"] is False
    assert plan["trusted_backup_signature_verified"] is False
    assert plan["operator_approval_required"] is True


def test_recovery_plan_blocks_when_audit_has_integrity_issues():
    from lumencad.recovery import build_recovery_plan
    plan = build_recovery_plan({
        "mode": "READ_ONLY",
        "status": "REVIEW_REQUIRED",
        "issues": [{"kind": "HASH_MISMATCH"}],
        "projects": [{"project_id": "p1", "status": "DEGRADED"}],
    })
    assert plan["status"] == "BLOCKED"
    assert plan["restore_executed"] is False
    assert plan["blocking_issues"][0]["kind"] == "HASH_MISMATCH"


def test_recovery_plan_rejects_non_read_only_audit():
    from lumencad.recovery import build_recovery_plan
    with pytest.raises(ValueError, match="read-only"):
        build_recovery_plan({"mode": "REPAIR", "issues": [], "projects": []})
