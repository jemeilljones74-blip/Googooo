import base64
import copy
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from galaxy_dna import build_release_manifest, canonical_json, public_key_b64, sha256_hex, sign_manifest, verify_manifest


def keypair():
    key = Ed25519PrivateKey.generate()
    private = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    return base64.b64encode(private).decode("ascii")


def manifest():
    digest = sha256_hex(b"oci-image-content")
    return build_release_manifest(
        application_id="app-42", application_name="sample",
        source_repository="https://github.com/example/sample",
        source_commit="a" * 40, runtime="python", builder="mal-galaxy-buildkit",
        artifacts=[{"name": "oci-image", "sha256": digest, "size_bytes": 1234}],
        created_at="2026-12-30T12:00:00Z",
    )


def test_release_manifest_is_deterministic_and_signed():
    private = keypair()
    body = manifest()
    signed = sign_manifest(body, private)
    assert verify_manifest(signed, public_key_b64(private)) is True
    assert signed["artifacts"][0]["name"] == "oci-image"


def test_tampered_release_is_rejected():
    private = keypair()
    signed = sign_manifest(manifest(), private)
    changed = copy.deepcopy(signed)
    changed["source"]["commit"] = "b" * 40
    with pytest.raises(ValueError):
        verify_manifest(changed, public_key_b64(private))


def test_untrusted_signing_key_is_rejected():
    signed = sign_manifest(manifest(), keypair())
    with pytest.raises(ValueError, match="not trusted"):
        verify_manifest(signed, public_key_b64(keypair()))


def test_invalid_artifact_digest_is_rejected():
    with pytest.raises(ValueError, match="SHA-256"):
        build_release_manifest(
            application_id="a", application_name="app", source_repository="https://example.com/repo",
            source_commit="abc", runtime="python", builder="builder",
            artifacts=[{"name": "image", "sha256": "not-a-digest", "size_bytes": 0}],
        )


def test_duplicate_artifact_names_are_rejected():
    item = {"name": "image", "sha256": "a" * 64, "size_bytes": 1}
    with pytest.raises(ValueError, match="unique"):
        build_release_manifest(
            application_id="a", application_name="app", source_repository="https://example.com/repo",
            source_commit="abc", runtime="python", builder="builder", artifacts=[item, item],
        )
