import base64

from fastapi.testclient import TestClient
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import galaxy_signer
from galaxy_dna import verify_manifest


def test_internal_signer_requires_token_and_returns_verifiable_signature(monkeypatch):
    private = Ed25519PrivateKey.generate()
    raw_private = private.private_bytes(
        serialization.Encoding.Raw,
        serialization.PrivateFormat.Raw,
        serialization.NoEncryption(),
    )
    raw_public = private.public_key().public_bytes(
        serialization.Encoding.Raw,
        serialization.PublicFormat.Raw,
    )
    monkeypatch.setenv("MAL_GALAXY_DNA_PRIVATE_KEY", base64.b64encode(raw_private).decode())
    monkeypatch.setenv("MAL_GALAXY_SIGNER_TOKEN", "s" * 48)

    client = TestClient(galaxy_signer.app)
    manifest = {
        "schema": "mal-galaxy-release-dna/v1",
        "application": {"id": "7", "name": "smoke"},
        "source": {"repository": "https://github.com/example/smoke", "commit": "a" * 40},
        "build": {"runtime": "python", "builder": "test", "created_at": "2026-12-31T00:00:00Z"},
        "artifacts": [{"name": "oci-image", "sha256": "b" * 64, "size_bytes": 1}],
        "artifact_set_sha256": "c" * 64,
    }

    denied = client.post("/internal/sign", json={"manifest": manifest})
    assert denied.status_code == 401

    response = client.post(
        "/internal/sign",
        headers={"X-Signer-Token": "s" * 48},
        json={"manifest": manifest},
    )
    assert response.status_code == 200
    signed = response.json()["manifest"]
    assert verify_manifest(signed, base64.b64encode(raw_public).decode())
