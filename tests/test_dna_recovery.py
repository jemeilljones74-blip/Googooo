import base64
import hashlib
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from lumencad.dna_recovery import prepare_recovery_copy
from lumencad.project_dna import build_manifest, sign_manifest


def _keys():
    private = Ed25519PrivateKey.generate()
    private_raw = private.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_raw = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return base64.b64encode(private_raw).decode(), base64.b64encode(public_raw).decode()


def _manifest(payload, private_key):
    artifact = {
        "id": "artifact-1", "name": "part.stl", "content_type": "model/stl",
        "size_bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
    }
    unsigned = build_manifest("project-1", "Recovery fixture", [artifact])
    return sign_manifest(unsigned, private_key)


def test_stages_verified_copy_without_modifying_source(tmp_path):
    payload = b"trusted-mesh"
    private, public = _keys()
    manifest = _manifest(payload, private)
    source = tmp_path / "source"
    quarantine = tmp_path / "quarantine"
    source.mkdir()
    (source / "part.stl").write_bytes(payload)

    report = prepare_recovery_copy(
        manifest=manifest, trusted_public_key_b64=public,
        source_root=source, quarantine_root=quarantine,
        source_paths={"artifact-1": "part.stl"},
    )

    assert report["status"] == "STAGED_FOR_REVIEW"
    assert report["manifest_signature_verified"] is True
    assert report["source_modified"] is False
    assert report["promotion_performed"] is False
    staged = tmp_path / "quarantine" / Path(report["quarantine_path"]).name / report["artifacts"][0]["staged_name"]
    assert staged.read_bytes() == payload
    assert (source / "part.stl").read_bytes() == payload


def test_rejects_corrupted_source_and_cleans_partial_stage(tmp_path):
    private, public = _keys()
    manifest = _manifest(b"expected", private)
    source = tmp_path / "source"
    quarantine = tmp_path / "quarantine"
    source.mkdir()
    (source / "part.stl").write_bytes(b"tampered")

    with pytest.raises(ValueError, match="failed signed-manifest"):
        prepare_recovery_copy(
            manifest=manifest, trusted_public_key_b64=public,
            source_root=source, quarantine_root=quarantine,
            source_paths={"artifact-1": "part.stl"},
        )
    assert list(quarantine.iterdir()) == []


def test_rejects_untrusted_signature(tmp_path):
    private, _ = _keys()
    _, other_public = _keys()
    manifest = _manifest(b"ok", private)
    source = tmp_path / "source"
    source.mkdir()
    (source / "part.stl").write_bytes(b"ok")
    with pytest.raises(ValueError, match="signature"):
        prepare_recovery_copy(
            manifest=manifest, trusted_public_key_b64=other_public,
            source_root=source, quarantine_root=tmp_path / "quarantine",
            source_paths={"artifact-1": "part.stl"},
        )


def test_rejects_path_traversal(tmp_path):
    private, public = _keys()
    manifest = _manifest(b"ok", private)
    source = tmp_path / "source"
    source.mkdir()
    with pytest.raises(ValueError, match="relative"):
        prepare_recovery_copy(
            manifest=manifest, trusted_public_key_b64=public,
            source_root=source, quarantine_root=tmp_path / "quarantine",
            source_paths={"artifact-1": "../outside"},
        )
