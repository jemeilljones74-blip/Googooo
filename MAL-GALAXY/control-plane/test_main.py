import os
import json
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_mal_galaxy.db")
os.environ["MAL_GALAXY_WORKER_TOKEN"] = "test-worker-token"
os.environ["MAL_GALAXY_ADMIN_TOKEN"] = "test-admin-token"

from fastapi.testclient import TestClient
from sqlalchemy import delete

import main
from galaxy_dna import build_release_manifest, public_key_b64, sha256_hex, sign_manifest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
import base64
import pytest
from concurrent.futures import ThreadPoolExecutor


client = TestClient(main.app, headers={"X-Admin-Token": "test-admin-token"})


def reset_db():
    with main.Session(main.engine) as session:
        session.execute(delete(main.SecurityAuditEvent))
        session.execute(delete(main.DeploymentEvent))
        session.execute(delete(main.ReleaseAttestation))
        session.execute(delete(main.Deployment))
        session.execute(delete(main.Application))
        session.commit()


def setup_function():
    reset_db()


def create_application():
    response = client.post("/api/apps", json={
        "name": "demo-app",
        "repository": "https://github.com/example/demo-app",
        "branch": "main",
        "runtime": "python",
    })
    assert response.status_code == 201
    return response.json()


def test_hosted_postgres_urls_use_psycopg3_driver():
    assert main.normalize_database_url("postgres://user:pass@host/db") == "postgresql+psycopg://user:pass@host/db"
    assert main.normalize_database_url("postgresql://user:pass@host/db") == "postgresql+psycopg://user:pass@host/db"
    assert main.normalize_database_url("sqlite:///./test.db") == "sqlite:///./test.db"


def test_readiness_probe_confirms_database_connectivity():
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["database"] == "reachable"


def test_readiness_probe_fails_when_database_is_unavailable(monkeypatch):
    def unavailable():
        raise main.SQLAlchemyError("database unavailable")

    monkeypatch.setattr(main.engine, "connect", unavailable)
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["detail"] == "MAL GALAXY database is not ready"


def test_register_application_and_queue_deployment():
    application = create_application()
    queued = client.post(f"/api/apps/{application['id']}/deploy")
    assert queued.status_code == 201
    assert queued.json()["status"] == "queued"
    events = client.get(f"/api/deployments/{queued.json()['id']}/events")
    assert events.status_code == 200
    assert events.json()[0]["type"] == "queued"


def test_worker_authentication_and_build_result():
    application = create_application()
    deployment = client.post(f"/api/apps/{application['id']}/deploy").json()
    denied = client.post("/internal/worker/claim")
    assert denied.status_code == 401
    headers = {"X-Worker-Token": "test-worker-token"}
    claimed = client.post("/internal/worker/claim", headers=headers)
    assert claimed.status_code == 200
    headers["X-Worker-Lease-Token"] = claimed.json()["job"]["lease_token"]
    assert claimed.json()["job"]["lease_duration_seconds"] == 120
    assert claimed.json()["job"]["id"] == deployment["id"]
    assert claimed.json()["job"]["application"]["repository"] == application["repository"]
    assert claimed.json()["job"]["application"]["runtime"] == application["runtime"]
    assert claimed.json()["job"]["instructions"]["require_signed_galaxy_dna_manifest"] is True
    digest = "sha256:" + "a" * 64
    key = Ed25519PrivateKey.generate()
    private = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    private_b64 = base64.b64encode(private).decode("ascii")
    os.environ["MAL_GALAXY_DNA_PUBLIC_KEY"] = public_key_b64(private_b64)
    manifest = build_release_manifest(
        application_id=str(application["id"]), application_name=application["name"],
        source_repository=application["repository"], source_commit="c" * 40,
        runtime=application["runtime"], builder="test-builder",
        artifacts=[{"name": "image", "sha256": digest.removeprefix("sha256:"), "size_bytes": 100}],
        created_at="2026-12-30T12:00:00Z",
    )
    signed = sign_manifest(manifest, private_b64)
    completed = client.post(
        f"/internal/worker/deployments/{deployment['id']}/result",
        headers=headers,
        json={"status": "image_ready", "image_digest": digest, "manifest": signed},
    )
    assert completed.status_code == 200
    assert completed.json()["status"] == "image_ready"
    assert completed.json()["image_digest"] == digest
    with main.Session(main.engine) as session:
        attestation = session.query(main.ReleaseAttestation).filter_by(deployment_id=deployment["id"]).one()
        assert attestation.manifest_sha256
        assert attestation.key_id == signed["signature"]["key_id"]


def test_worker_rejects_missing_or_mismatched_release_dna():
    application = create_application()
    deployment = client.post(f"/api/apps/{application['id']}/deploy").json()
    headers = {"X-Worker-Token": "test-worker-token"}
    claim = client.post("/internal/worker/claim", headers=headers)
    headers["X-Worker-Lease-Token"] = claim.json()["job"]["lease_token"]
    digest = "sha256:" + "d" * 64
    missing = client.post(
        f"/internal/worker/deployments/{deployment['id']}/result",
        headers=headers,
        json={"status": "image_ready", "image_digest": digest},
    )
    assert missing.status_code == 422
    key = Ed25519PrivateKey.generate()
    private = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    private_b64 = base64.b64encode(private).decode("ascii")
    os.environ["MAL_GALAXY_DNA_PUBLIC_KEY"] = public_key_b64(private_b64)
    manifest = build_release_manifest(
        application_id=str(application["id"]), application_name=application["name"],
        source_repository="https://github.com/attacker/other-app", source_commit="e" * 40,
        runtime=application["runtime"], builder="test-builder",
        artifacts=[{"name": "image", "sha256": digest.removeprefix("sha256:"), "size_bytes": 100}],
    )
    signed = sign_manifest(manifest, private_b64)
    mismatch = client.post(
        f"/internal/worker/deployments/{deployment['id']}/result",
        headers=headers,
        json={"status": "image_ready", "image_digest": digest, "manifest": signed},
    )
    assert mismatch.status_code == 422
    with main.Session(main.engine) as session:
        assert session.query(main.ReleaseAttestation).filter_by(deployment_id=deployment["id"]).count() == 0


def test_worker_rejects_invalid_image_digest():
    application = create_application()
    deployment = client.post(f"/api/apps/{application['id']}/deploy").json()
    headers = {"X-Worker-Token": "test-worker-token"}
    claim = client.post("/internal/worker/claim", headers=headers)
    headers["X-Worker-Lease-Token"] = claim.json()["job"]["lease_token"]
    response = client.post(
        f"/internal/worker/deployments/{deployment['id']}/result",
        headers=headers,
        json={"status": "image_ready", "image_digest": "latest"},
    )
    assert response.status_code == 422



def test_worker_heartbeat_renews_lease_and_result_requires_token():
    application = create_application()
    deployment = client.post(f"/api/apps/{application['id']}/deploy").json()
    worker = {"X-Worker-Token": "test-worker-token"}
    claim = client.post("/internal/worker/claim", headers=worker).json()["job"]
    heartbeat = client.post(
        f"/internal/worker/deployments/{deployment['id']}/heartbeat",
        headers={**worker, "X-Worker-Lease-Token": claim["lease_token"]},
        json={"progress": "source fetched"},
    )
    assert heartbeat.status_code == 200
    assert heartbeat.json()["status"] == "building"
    missing_lease = client.post(
        f"/internal/worker/deployments/{deployment['id']}/result",
        headers=worker,
        json={"status": "failed", "error": "test"},
    )
    assert missing_lease.status_code == 401


def test_expired_worker_lease_is_reclaimed_with_new_token():
    application = create_application()
    deployment = client.post(f"/api/apps/{application['id']}/deploy").json()
    worker = {"X-Worker-Token": "test-worker-token"}
    first = client.post("/internal/worker/claim", headers=worker).json()["job"]
    with main.Session(main.engine) as session:
        record = session.get(main.Deployment, deployment["id"])
        record.lease_expires_at = main.now() - main.timedelta(seconds=1)
        session.commit()
    second = client.post("/internal/worker/claim", headers=worker).json()["job"]
    assert second["id"] == deployment["id"]
    assert second["attempt_count"] == 2
    assert second["lease_token"] != first["lease_token"]
    stale = client.post(
        f"/internal/worker/deployments/{deployment['id']}/heartbeat",
        headers={**worker, "X-Worker-Lease-Token": first["lease_token"]},
        json={"progress": "stale worker"},
    )
    assert stale.status_code == 401


def test_cancel_queued_deployment():
    application = create_application()
    deployment = client.post(f"/api/apps/{application['id']}/deploy").json()
    cancelled = client.post(f"/api/deployments/{deployment['id']}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
    events = client.get(f"/api/deployments/{deployment['id']}/events").json()
    assert [event["type"] for event in events] == ["queued", "cancelled"]
    worker_status = client.get(f"/internal/worker/deployments/{deployment['id']}", headers={"X-Worker-Token": "test-worker-token"})
    assert worker_status.status_code == 200
    assert worker_status.json()["cancelled"] is True


def test_repository_must_be_supported_https_url():
    response = client.post("/api/apps", json={
        "name": "bad-repo", "repository": "file:///etc/passwd", "branch": "main"
    })
    assert response.status_code == 422


def test_admin_api_requires_token():
    unauthenticated = TestClient(main.app)
    response = unauthenticated.get("/api/apps")
    assert response.status_code == 401


def test_admin_can_verify_galaxy_dna_release_manifest():
    key = Ed25519PrivateKey.generate()
    private = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    private_b64 = base64.b64encode(private).decode("ascii")
    os.environ["MAL_GALAXY_DNA_PUBLIC_KEY"] = public_key_b64(private_b64)
    manifest = build_release_manifest(
        application_id="app-1", application_name="demo",
        source_repository="https://github.com/example/demo", source_commit="a" * 40,
        runtime="python", builder="test-builder",
        artifacts=[{"name": "image", "sha256": sha256_hex(b"image"), "size_bytes": 5}],
        created_at="2026-12-30T12:00:00Z",
    )
    signed = sign_manifest(manifest, private_b64)
    response = client.post("/api/dna/verify", json={"manifest": signed})
    assert response.status_code == 200
    assert response.json()["verified"] is True
    signed["source"]["commit"] = "b" * 40
    tampered = client.post("/api/dna/verify", json={"manifest": signed})
    assert tampered.status_code == 422


def test_security_headers_protect_dashboard_and_api_responses():
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]


def test_api_responses_are_not_cacheable():
    response = client.get("/api/apps")
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"


def test_production_rejects_short_service_credentials(monkeypatch):
    monkeypatch.setattr(main, "_production_mode", True)
    monkeypatch.setenv("MAL_GALAXY_ADMIN_TOKEN", "short")
    with pytest.raises(main.HTTPException) as exc:
        main.require_admin("short")
    assert exc.value.status_code == 503


def test_production_rejects_shared_admin_and_worker_credentials(monkeypatch):
    monkeypatch.setattr(main, "_production_mode", True)
    monkeypatch.setenv("MAL_GALAXY_ADMIN_TOKEN", "A" * 48)
    monkeypatch.setenv("MAL_GALAXY_WORKER_TOKEN", "A" * 48)
    with pytest.raises(main.HTTPException) as exc:
        main.require_admin("A" * 48)
    assert exc.value.status_code == 503


def test_privileged_operations_write_security_audit_events():
    application = create_application()
    deployment = client.post(f"/api/apps/{application['id']}/deploy").json()
    with main.Session(main.engine) as session:
        events = session.query(main.SecurityAuditEvent).order_by(main.SecurityAuditEvent.id).all()
        assert [event.action for event in events] == ["application.created", "deployment.queued"]
        assert all(len(event.event_sha256) == 64 for event in events)
        assert events[0].actor == "admin-service-token"
    cancelled = client.post(f"/api/deployments/{deployment['id']}/cancel")
    assert cancelled.status_code == 200
    with main.Session(main.engine) as session:
        actions = [event.action for event in session.query(main.SecurityAuditEvent).order_by(main.SecurityAuditEvent.id).all()]
        assert actions[-1] == "deployment.cancelled"


def test_admin_and_worker_credentials_are_not_interchangeable():
    # An admin credential must not authorize an internal worker operation.
    admin_on_worker = client.post(
        "/internal/worker/claim",
        headers={"X-Worker-Token": "test-admin-token"},
    )
    assert admin_on_worker.status_code == 401

    # A worker credential must not authorize control-plane administration.
    worker_on_admin = client.get(
        "/api/apps",
        headers={"X-Admin-Token": "test-worker-token"},
    )
    assert worker_on_admin.status_code == 401

def test_request_id_is_returned_and_bound_to_security_audit_event():
    response = client.post("/api/apps", json={
        "name": "correlated-app",
        "repository": "https://github.com/example/correlated-app",
        "branch": "main",
        "runtime": "python",
    })
    assert response.status_code == 201
    request_id = response.headers.get("X-Request-ID", "")
    assert len(request_id) == 32
    assert all(char in "0123456789abcdef" for char in request_id)
    with main.Session(main.engine) as session:
        event = session.query(main.SecurityAuditEvent).filter_by(
            action="application.created"
        ).one()
        assert json.loads(event.details_json)["request_id"] == request_id



@pytest.mark.skipif(main.engine.dialect.name != "postgresql", reason="PostgreSQL row-lock semantics required")
def test_postgres_concurrent_workers_claim_distinct_jobs():
    application = create_application()
    first = client.post(f"/api/apps/{application['id']}/deploy").json()
    second = client.post(f"/api/apps/{application['id']}/deploy").json()
    assert first["id"] != second["id"]

    # Hold the first row lock in one transaction while a second independent
    # transaction claims from the same queue. This deterministically exercises
    # PostgreSQL SKIP LOCKED rather than relying on HTTP thread scheduling.
    with main.Session(main.engine) as first_session:
        first_session.begin()
        locked = first_session.scalar(
            main.select(main.Deployment)
            .where(main.Deployment.status == "queued")
            .order_by(main.Deployment.id.asc())
            .with_for_update(skip_locked=True)
        )
        assert locked is not None
        assert locked.id == first["id"]

        with main.Session(main.engine) as second_session:
            second_session.begin()
            next_job = second_session.scalar(
                main.select(main.Deployment)
                .where(main.Deployment.status == "queued")
                .order_by(main.Deployment.id.asc())
                .with_for_update(skip_locked=True)
            )
            assert next_job is not None
            assert next_job.id == second["id"]
            second_session.rollback()
        first_session.rollback()

    # Exercise the authenticated API claim path independently for both jobs.
    def claim_once():
        worker_client = TestClient(
            main.app, headers={"X-Worker-Token": "test-worker-token"}
        )
        response = worker_client.post("/internal/worker/claim")
        assert response.status_code == 200
        return response.json()["job"]

    claimed = [claim_once(), claim_once()]
    assert {job["id"] for job in claimed if job is not None} == {first["id"], second["id"]}
    assert all(job["attempt_count"] == 1 for job in claimed)
