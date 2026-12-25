from __future__ import annotations

import time

import pytest

from lumencad.auth import principal_from_verified_claims
from lumencad.security import append_audit_event, verify_audit_log
from lumencad.storage import ProjectStore


def _claims(**overrides):
    claims = {
        "iss": "https://identity.example.test/",
        "sub": "user-123",
        "email": "owner@example.test",
        "exp": int(time.time()) + 3600,
    }
    claims.update(overrides)
    return claims


def test_principal_uses_verified_issuer_and_subject_not_email():
    principal = principal_from_verified_claims(_claims(email="changed@example.test"))
    assert principal.issuer == "https://identity.example.test/"
    assert principal.subject == "user-123"
    assert principal.email == "changed@example.test"


@pytest.mark.parametrize(
    "claims",
    [
        {"iss": "", "sub": "user-123", "exp": int(time.time()) + 3600},
        {"iss": "https://identity.example.test/", "sub": "", "exp": int(time.time()) + 3600},
        {"iss": "https://identity.example.test/", "sub": "user-123", "exp": int(time.time()) - 1},
        {"iss": "https://identity.example.test/", "sub": "user-123", "exp": True},
    ],
)
def test_principal_rejects_missing_or_invalid_identity_claims(claims):
    with pytest.raises(ValueError):
        principal_from_verified_claims(claims)


@pytest.mark.parametrize(
    ("issuer", "subject"),
    [
        ("https://other-issuer.example.test/", "user-123"),
        ("https://identity.example.test/", "different-user"),
    ],
)
def test_project_access_is_denied_when_either_owner_component_differs(
    tmp_path, issuer, subject
):
    store = ProjectStore(tmp_path)
    project_id = store.create_project(
        "https://identity.example.test/", "user-123", "Owner-only project"
    )
    artifact_id = store.add_artifact(
        "https://identity.example.test/",
        "user-123",
        project_id,
        "private-model.stl",
        b"verified artifact bytes",
        "model/stl",
    )

    assert store.list_projects(issuer, subject) == []
    with pytest.raises(PermissionError):
        store.list_artifacts(issuer, subject, project_id)
    with pytest.raises(PermissionError):
        store.read_artifact(issuer, subject, artifact_id)
    with pytest.raises(PermissionError):
        store.list_revisions(issuer, subject, project_id)


def test_audit_event_can_record_download_metadata_without_file_contents(tmp_path):
    audit_path = tmp_path / "audit.jsonl"
    key = "non-payment-regression-test-key-0123456789"
    event = {
        "action": "artifact.download",
        "actor_owner_key": "owner-key",
        "project_id": "project-123",
        "artifact_id": "artifact-456",
        "sha256": "a" * 64,
        "size_bytes": 24,
        "outcome": "authorized",
        "correlation_id": "request-789",
    }

    append_audit_event(audit_path, event, key)
    assert verify_audit_log(audit_path, key)
    record_text = audit_path.read_text(encoding="utf-8")
    assert "verified artifact bytes" not in record_text
    assert '"action": "artifact.download"' in record_text


def test_audit_event_tampering_is_detected(tmp_path):
    audit_path = tmp_path / "audit.jsonl"
    key = "non-payment-regression-test-key-0123456789"
    append_audit_event(audit_path, {"action": "artifact.download", "size_bytes": 10}, key)
    append_audit_event(audit_path, {"action": "artifact.download", "size_bytes": 20}, key)

    rows = audit_path.read_text(encoding="utf-8").splitlines()
    rows[0] = rows[0].replace('"size_bytes": 10', '"size_bytes": 999')
    audit_path.write_text("\n".join(rows) + "\n", encoding="utf-8")

    assert not verify_audit_log(audit_path, key)
