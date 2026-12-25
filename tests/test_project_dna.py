import base64
import copy
import hashlib

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from lumencad.project_dna import build_manifest, canonical_json, content_object_key, public_key_b64, sha256_hex, sign_manifest, verify_manifest


def keypair():
    private = Ed25519PrivateKey.generate()
    raw = private.private_bytes(encoding=serialization.Encoding.Raw, format=serialization.PrivateFormat.Raw,
                                encryption_algorithm=serialization.NoEncryption())
    return base64.b64encode(raw).decode("ascii")


def sample_manifest():
    data = b"solid sample"
    return build_manifest("project-1", "Prototype",
        [{"id": "artifact-1", "name": "part.stl", "content_type": "model/stl",
          "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}],
        revision_id="12345678-1234-5678-1234-567812345678", created_at="2026-01-01T00:00:00Z")


def test_canonical_json_is_order_independent():
    assert canonical_json({"b": 2, "a": 1}) == canonical_json({"a": 1, "b": 2})


def test_content_object_key_is_sharded_and_deterministic():
    digest = sha256_hex(b"abc")
    assert content_object_key(digest) == f"sha256/{digest[:2]}/{digest}"


def test_manifest_contains_revision_lineage_and_content_digest():
    manifest = sample_manifest()
    assert manifest["schema"] == "lumen-project-dna/v1"
    assert manifest["revision"]["id"] == "12345678-1234-5678-1234-567812345678"
    assert manifest["artifacts"][0]["object_key"].endswith(manifest["artifacts"][0]["sha256"])


def test_ed25519_signature_round_trip():
    private = keypair()
    assert verify_manifest(sign_manifest(sample_manifest(), private), public_key_b64(private))


def test_manifest_tampering_is_rejected():
    private = keypair()
    altered = copy.deepcopy(sign_manifest(sample_manifest(), private))
    altered["project"]["title"] = "Changed"
    with pytest.raises(ValueError, match="digest|signature"):
        verify_manifest(altered, public_key_b64(private))


def test_untrusted_key_is_rejected():
    signed = sign_manifest(sample_manifest(), keypair())
    with pytest.raises(ValueError, match="not trusted"):
        verify_manifest(signed, public_key_b64(keypair()))


def test_duplicate_artifact_ids_are_rejected():
    artifact = {"id": "same", "name": "a.bin", "content_type": "application/octet-stream",
                "size_bytes": 1, "sha256": hashlib.sha256(b"x").hexdigest()}
    with pytest.raises(ValueError, match="unique"):
        build_manifest("p", "Project", [artifact, artifact])
