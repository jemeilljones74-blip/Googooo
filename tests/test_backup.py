import base64
import hashlib
import io
import json
import zipfile

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from lumencad.project_dna import build_manifest, sign_manifest, public_key_b64

from lumencad.backup import MANIFEST_NAME, FORMAT, inspect_backup


def make_backup(data=b"sample CAD data"):
    manifest = {
        "format": FORMAT,
        "project": {"title": "Prototype", "id": "original-id"},
        "artifacts": [{
            "id": "old-artifact-id",
            "name": "model.stl",
            "content_type": "model/stl",
            "size_bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "integrity": "verified",
        }],
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("model.stl", data)
        archive.writestr(MANIFEST_NAME, json.dumps(manifest))
    return output.getvalue()


def test_valid_backup_is_verified_and_decoded():
    result = inspect_backup(make_backup())
    assert result["title"] == "Prototype"
    assert result["artifact_count"] == 1
    assert result["artifacts"][0] == ("model.stl", b"sample CAD data", "model/stl")


def test_tampered_artifact_is_rejected():
    payload = make_backup(b"original")
    source = zipfile.ZipFile(io.BytesIO(payload))
    manifest = json.loads(source.read(MANIFEST_NAME))
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        archive.writestr("model.stl", b"tampered")
        archive.writestr(MANIFEST_NAME, json.dumps(manifest))
    with pytest.raises(ValueError, match="SHA-256"):
        inspect_backup(output.getvalue())


def test_unlisted_zip_entry_is_rejected():
    payload = make_backup()
    source = zipfile.ZipFile(io.BytesIO(payload))
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        archive.writestr("model.stl", source.read("model.stl"))
        archive.writestr("extra.txt", b"not in manifest")
        archive.writestr(MANIFEST_NAME, source.read(MANIFEST_NAME))
    with pytest.raises(ValueError, match="not listed"):
        inspect_backup(output.getvalue())


def test_path_traversal_artifact_is_rejected():
    payload = make_backup()
    source = zipfile.ZipFile(io.BytesIO(payload))
    manifest = json.loads(source.read(MANIFEST_NAME))
    manifest["artifacts"][0]["name"] = "../outside"
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        archive.writestr("model.stl", source.read("model.stl"))
        archive.writestr(MANIFEST_NAME, json.dumps(manifest))
    with pytest.raises(ValueError, match="unsafe"):
        inspect_backup(output.getvalue())



def make_signed_backup(private_key_b64=None, data=b"sample CAD data"):
    private_key_b64 = private_key_b64 or _test_private_key()
    project_dna = build_manifest(
        "original-id", "Prototype",
        [{"id": "old-artifact-id", "name": "model.stl", "content_type": "model/stl",
          "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}],
        revision_id="12345678-1234-5678-1234-567812345678",
        created_at="2026-01-01T00:00:00Z",
    )
    manifest = {
        "format": FORMAT,
        "project": {"title": "Prototype", "id": "original-id"},
        "artifacts": [{
            "id": "old-artifact-id", "name": "model.stl", "content_type": "model/stl",
            "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "integrity": "verified",
        }],
        "project_dna": sign_manifest(project_dna, private_key_b64),
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("model.stl", data)
        archive.writestr(MANIFEST_NAME, json.dumps(manifest))
    return output.getvalue(), private_key_b64


def _test_private_key():
    private = Ed25519PrivateKey.generate()
    raw = private.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return base64.b64encode(raw).decode("ascii")


def test_signed_backup_requires_trusted_public_key():
    payload, _ = make_signed_backup()
    with pytest.raises(ValueError, match="trusted public key"):
        inspect_backup(payload)


def test_signed_backup_verifies_project_dna():
    payload, private = make_signed_backup()
    result = inspect_backup(payload, public_key_b64(private))
    assert result["dna_verified"] is True


def test_signed_backup_rejects_tampered_project_metadata():
    payload, private = make_signed_backup()
    source = zipfile.ZipFile(io.BytesIO(payload))
    manifest = json.loads(source.read(MANIFEST_NAME))
    manifest["project"]["title"] = "Tampered"
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("model.stl", source.read("model.stl"))
        archive.writestr(MANIFEST_NAME, json.dumps(manifest))
    with pytest.raises(ValueError, match="title"):
        inspect_backup(output.getvalue(), public_key_b64(private))
