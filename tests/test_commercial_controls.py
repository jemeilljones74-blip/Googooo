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


def test_offer_catalog_has_four_explicit_non_payment_offer_definitions():
    from lumencad.commercial import OFFER_CATALOG

    assert set(OFFER_CATALOG) == {
        "explorer", "project_package", "studio_monthly", "enterprise_contract"
    }
    assert OFFER_CATALOG["explorer"].availability == "available"
    assert OFFER_CATALOG["project_package"].availability == "not_purchasable"
    assert OFFER_CATALOG["studio_monthly"].availability == "not_purchasable"
    assert OFFER_CATALOG["enterprise_contract"].availability == "sales_led"
    assert all(not hasattr(offer, "price") for offer in OFFER_CATALOG.values())


def test_project_request_status_transitions_are_controlled():
    from lumencad.commercial import ProjectRequest

    request = ProjectRequest.create(
        owner_key="verified-owner-key",
        project_id="project-123",
        offer_key="project_package",
        deliverables=("reviewed-profile.scad", "provenance.json"),
        scope_summary="Prepare the reviewed deliverable.",
    )
    assert request.status == "draft"
    submitted = request.transition("submitted")
    accepted = submitted.transition("accepted")
    active = accepted.transition("in_progress")
    delivered = active.transition("delivered")
    assert delivered.status == "delivered"
    with pytest.raises(ValueError):
        delivered.transition("in_progress")
    with pytest.raises(ValueError):
        request.transition("delivered")


def test_project_request_rejects_unknown_offer_and_empty_deliverable():
    from lumencad.commercial import ProjectRequest

    with pytest.raises(ValueError):
        ProjectRequest.create(
            owner_key="owner", project_id="project", offer_key="unknown",
            deliverables=("file.scad",),
        )
    with pytest.raises(ValueError):
        ProjectRequest.create(
            owner_key="owner", project_id="project", offer_key="explorer",
            deliverables=("",),
        )


def test_project_request_store_persists_owner_scoped_status_history(tmp_path):
    from lumencad.commercial import ProjectRequest, ProjectRequestStore

    store = ProjectRequestStore(tmp_path / "requests.sqlite3")
    request = ProjectRequest.create(
        owner_key="owner-a",
        project_id="project-a",
        offer_key="project_package",
        deliverables=("reviewed.scad",),
    )
    store.create(request)
    submitted = store.transition("owner-a", request.request_id, "submitted")
    assert store.get("owner-a", request.request_id).status == "submitted"
    assert [item.request_id for item in store.list_for_owner("owner-a")] == [request.request_id]
    assert store.list_for_owner("owner-b") == []
    assert submitted.status == "submitted"
    events = store.events("owner-a", request.request_id)
    assert [event["to_status"] for event in events] == ["draft", "submitted"]
    with pytest.raises(PermissionError):
        store.get("owner-b", request.request_id)
    with pytest.raises(PermissionError):
        store.events("owner-b", request.request_id)


def test_project_request_store_rejects_invalid_status_transition(tmp_path):
    from lumencad.commercial import ProjectRequest, ProjectRequestStore

    store = ProjectRequestStore(tmp_path / "requests.sqlite3")
    request = ProjectRequest.create(
        owner_key="owner-a",
        project_id="project-a",
        offer_key="explorer",
        deliverables=("preview.png",),
    )
    store.create(request)
    with pytest.raises(ValueError):
        store.transition("owner-a", request.request_id, "delivered")
    assert store.get("owner-a", request.request_id).status == "draft"


def test_ui_download_wrapper_emits_hmac_audit_event(tmp_path, monkeypatch):
    import json
    from unittest.mock import patch

    from lumencad import app
    from lumencad.security import verify_audit_log

    key = "test-audit-key-with-at-least-32-bytes-long"
    log_path = tmp_path / "audit.jsonl"
    monkeypatch.setenv("LUMEN_AUDIT_HMAC_KEY", key)
    monkeypatch.setenv("LUMEN_AUDIT_LOG", str(log_path))
    session = {
        "lumencad_audit_issuer": "https://issuer.example.test/",
        "lumencad_audit_subject": "subject-1",
        "lumencad_audit_project_id": "project-1",
    }
    with patch.object(app.st, "session_state", session), patch.object(
        app.st, "download_button", return_value=True
    ) as download:
        app._audited_download_button(
            "Download model", b"STL bytes", "model.stl", "model/stl"
        )
        kwargs = download.call_args.kwargs
        assert callable(kwargs["on_click"])
        kwargs["on_click"](*kwargs["args"])

    assert verify_audit_log(log_path, key)
    event = json.loads(log_path.read_text(encoding="utf-8"))["event"]
    assert event["action"] == "generated_artifact.download"
    assert event["project_id"] == "project-1"
    assert event["artifact_id"] == "model.stl"
    assert event["size_bytes"] == len(b"STL bytes")

def test_project_request_store_survives_process_restart(tmp_path):
    """A separate interpreter process must recover request and status history."""
    import json
    import os
    import subprocess
    import sys

    database = tmp_path / "requests.sqlite3"
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    create_script = """
import json, os, sys
sys.path.insert(0, os.environ["PROJECT_ROOT"])
from lumencad.commercial import ProjectRequest, ProjectRequestStore
store = ProjectRequestStore(os.environ["REQUEST_DB"])
request = ProjectRequest.create(
    owner_key="owner-restart",
    project_id="project-restart",
    offer_key="project_package",
    deliverables=("reviewed.scad",),
)
store.create(request)
store.transition("owner-restart", request.request_id, "submitted")
print(json.dumps({"request_id": request.request_id}))
"""
    created = subprocess.run(
        [sys.executable, "-c", create_script],
        cwd=project_root,
        env={**os.environ, "PROJECT_ROOT": project_root, "REQUEST_DB": str(database)},
        text=True,
        capture_output=True,
        check=True,
    )
    request_id = json.loads(created.stdout)["request_id"]

    recover_script = """
import json, os, sys
sys.path.insert(0, os.environ["PROJECT_ROOT"])
from lumencad.commercial import ProjectRequestStore
store = ProjectRequestStore(os.environ["REQUEST_DB"])
request = store.get("owner-restart", os.environ["REQUEST_ID"])
events = store.events("owner-restart", os.environ["REQUEST_ID"])
print(json.dumps({
    "status": request.status,
    "history": [event["to_status"] for event in events],
}))
"""
    recovered = subprocess.run(
        [sys.executable, "-c", recover_script],
        cwd=project_root,
        env={
            **os.environ,
            "PROJECT_ROOT": project_root,
            "REQUEST_DB": str(database),
            "REQUEST_ID": request_id,
        },
        text=True,
        capture_output=True,
        check=True,
    )
    result = json.loads(recovered.stdout)
    assert result == {"status": "submitted", "history": ["draft", "submitted"]}


def test_audit_chain_survives_append_after_process_restart(tmp_path):
    """Separate interpreter processes verify and continue the same HMAC chain."""
    import json
    import os
    import subprocess
    import sys

    audit_path = tmp_path / "audit.jsonl"
    key = "test-audit-key-with-at-least-32-bytes-long"
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    first_script = """
import os, sys
sys.path.insert(0, os.environ["PROJECT_ROOT"])
from lumencad.security import append_audit_event
append_audit_event(
    os.environ["AUDIT_PATH"],
    {"action": "first-process", "sequence": 1},
    os.environ["AUDIT_KEY"],
)
"""
    subprocess.run(
        [sys.executable, "-c", first_script],
        cwd=project_root,
        env={
            **os.environ,
            "PROJECT_ROOT": project_root,
            "AUDIT_PATH": str(audit_path),
            "AUDIT_KEY": key,
        },
        check=True,
        capture_output=True,
        text=True,
    )

    second_script = """
import json, os, sys
sys.path.insert(0, os.environ["PROJECT_ROOT"])
from lumencad.security import append_audit_event, verify_audit_log
path, key = os.environ["AUDIT_PATH"], os.environ["AUDIT_KEY"]
assert verify_audit_log(path, key)
append_audit_event(path, {"action": "after-restart", "sequence": 2}, key)
"""
    subprocess.run(
        [sys.executable, "-c", second_script],
        cwd=project_root,
        env={
            **os.environ,
            "PROJECT_ROOT": project_root,
            "AUDIT_PATH": str(audit_path),
            "AUDIT_KEY": key,
        },
        check=True,
        capture_output=True,
        text=True,
    )

    verify_script = """
import json, os, sys
sys.path.insert(0, os.environ["PROJECT_ROOT"])
from lumencad.security import verify_audit_log
path, key = os.environ["AUDIT_PATH"], os.environ["AUDIT_KEY"]
print(json.dumps({
    "valid": verify_audit_log(path, key),
    "lines": len(open(path, encoding="utf-8").read().splitlines()),
}))
"""
    verified = subprocess.run(
        [sys.executable, "-c", verify_script],
        cwd=project_root,
        env={
            **os.environ,
            "PROJECT_ROOT": project_root,
            "AUDIT_PATH": str(audit_path),
            "AUDIT_KEY": key,
        },
        text=True,
        capture_output=True,
        check=True,
    )
    assert json.loads(verified.stdout) == {"valid": True, "lines": 2}
