import hashlib
import io
import json
import zipfile

import pytest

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
