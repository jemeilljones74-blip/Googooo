import os
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_mal_galaxy.db")
os.environ["MAL_GALAXY_WORKER_TOKEN"] = "test-worker-token"
os.environ["MAL_GALAXY_ADMIN_TOKEN"] = "test-admin-token"

from fastapi.testclient import TestClient
from sqlalchemy import delete

import main


client = TestClient(main.app, headers={"X-Admin-Token": "test-admin-token"})


def reset_db():
    with main.Session(main.engine) as session:
        session.execute(delete(main.DeploymentEvent))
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
    assert claimed.json()["job"]["id"] == deployment["id"]
    digest = "sha256:" + "a" * 64
    completed = client.post(
        f"/internal/worker/deployments/{deployment['id']}/result",
        headers=headers,
        json={"status": "image_ready", "image_digest": digest},
    )
    assert completed.status_code == 200
    assert completed.json()["status"] == "image_ready"
    assert completed.json()["image_digest"] == digest


def test_worker_rejects_invalid_image_digest():
    application = create_application()
    deployment = client.post(f"/api/apps/{application['id']}/deploy").json()
    headers = {"X-Worker-Token": "test-worker-token"}
    client.post("/internal/worker/claim", headers=headers)
    response = client.post(
        f"/internal/worker/deployments/{deployment['id']}/result",
        headers=headers,
        json={"status": "image_ready", "image_digest": "latest"},
    )
    assert response.status_code == 422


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
