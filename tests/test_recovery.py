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
