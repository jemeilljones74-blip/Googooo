"""LUMEN Project DNA: deterministic revisions, content digests and signed manifests.

Private keys are supplied by the deployment secret manager, never stored in source.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

SCHEMA = "lumen-project-dna/v1"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def canonical_json(value: Any) -> bytes:
    """Return stable UTF-8 JSON bytes suitable for cryptographic hashing."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha256_hex(payload: bytes) -> str:
    if not isinstance(payload, bytes):
        raise TypeError("Payload must be bytes")
    return hashlib.sha256(payload).hexdigest()


def content_object_key(digest: str) -> str:
    """Return a deterministic, sharded object key for a SHA-256 content blob."""
    if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
        raise ValueError("A lowercase SHA-256 digest is required")
    return f"sha256/{digest[:2]}/{digest}"


def _validate_artifacts(artifacts: list[Mapping[str, Any]]) -> list[dict]:
    if not isinstance(artifacts, list):
        raise TypeError("Artifacts must be a list")
    normalized = []
    seen = set()
    for item in artifacts:
        if not isinstance(item, Mapping):
            raise ValueError("Artifact descriptors must be objects")
        artifact_id, name = item.get("id"), item.get("name")
        content_type, size, digest = item.get("content_type"), item.get("size_bytes"), item.get("sha256")
        if not isinstance(artifact_id, str) or not artifact_id.strip():
            raise ValueError("Every artifact needs a stable ID")
        if artifact_id in seen:
            raise ValueError("Artifact IDs must be unique within a revision")
        if not isinstance(name, str) or not name.strip() or len(name) > 120:
            raise ValueError("Every artifact needs a valid display name")
        if not isinstance(content_type, str) or not content_type.strip() or len(content_type) > 160:
            raise ValueError("Every artifact needs a valid content type")
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise ValueError("Artifact size must be a non-negative integer")
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise ValueError("Every artifact needs a lowercase SHA-256 digest")
        seen.add(artifact_id)
        normalized.append({"id": artifact_id, "name": name, "content_type": content_type,
                           "size_bytes": size, "sha256": digest, "object_key": content_object_key(digest)})
    return sorted(normalized, key=lambda entry: entry["id"])


def build_manifest(project_id: str, title: str, artifacts: list[Mapping[str, Any]], *,
                   revision_id: str | None = None, parent_revision_id: str | None = None,
                   created_at: str | None = None) -> dict:
    """Build a deterministic project revision manifest before signing it."""
    if not isinstance(project_id, str) or not project_id.strip():
        raise ValueError("Project ID is required")
    if not isinstance(title, str) or not title.strip() or len(title) > 160:
        raise ValueError("Project title must contain 1–160 characters")
    revision_id = revision_id or str(uuid.uuid4())
    try:
        uuid.UUID(revision_id)
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("Revision ID must be a UUID") from exc
    if parent_revision_id is not None:
        try:
            uuid.UUID(parent_revision_id)
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("Parent revision ID must be a UUID") from exc
    if created_at is None:
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if not isinstance(created_at, str) or not created_at.strip():
        raise ValueError("Revision timestamp is required")
    entries = _validate_artifacts(artifacts)
    return {"schema": SCHEMA, "project": {"id": project_id, "title": title.strip()},
            "revision": {"id": revision_id, "parent_revision_id": parent_revision_id, "created_at": created_at},
            "artifacts": entries, "artifact_set_sha256": sha256_hex(canonical_json(entries))}


def _raw_key(value: str, expected_length: int) -> bytes:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Key material must be supplied as base64")
    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, TypeError) as exc:
        raise ValueError("Key material must be valid base64") from exc
    if len(raw) != expected_length:
        raise ValueError(f"Ed25519 key material must decode to {expected_length} bytes")
    return raw


def public_key_b64(private_key_b64: str) -> str:
    private = Ed25519PrivateKey.from_private_bytes(_raw_key(private_key_b64, 32))
    raw = private.public_key().public_bytes(encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw)
    return base64.b64encode(raw).decode("ascii")


def sign_manifest(manifest: Mapping[str, Any], private_key_b64: str) -> dict:
    """Attach an Ed25519 signature; signing never mutates the caller's manifest."""
    if not isinstance(manifest, Mapping) or manifest.get("schema") != SCHEMA:
        raise ValueError("Unsupported Project DNA manifest")
    if "signature" in manifest:
        raise ValueError("Manifest is already signed")
    private = Ed25519PrivateKey.from_private_bytes(_raw_key(private_key_b64, 32))
    body = dict(manifest)
    encoded = canonical_json(body)
    public_raw = private.public_key().public_bytes(encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw)
    body["signature"] = {"algorithm": "Ed25519", "key_id": sha256_hex(public_raw)[:24],
                         "value": base64.b64encode(private.sign(encoded)).decode("ascii"),
                         "signed_body_sha256": sha256_hex(encoded)}
    return body


def verify_manifest(manifest: Mapping[str, Any], trusted_public_key_b64: str) -> bool:
    """Verify the signed body digest and Ed25519 signature against a trusted key."""
    if not isinstance(manifest, Mapping) or manifest.get("schema") != SCHEMA:
        raise ValueError("Unsupported Project DNA manifest")
    signature = manifest.get("signature")
    if not isinstance(signature, Mapping) or signature.get("algorithm") != "Ed25519":
        raise ValueError("Manifest has no supported digital signature")
    public_raw = _raw_key(trusted_public_key_b64, 32)
    if signature.get("key_id") != sha256_hex(public_raw)[:24]:
        raise ValueError("Manifest signing key is not trusted")
    body = {key: value for key, value in manifest.items() if key != "signature"}
    encoded = canonical_json(body)
    if signature.get("signed_body_sha256") != sha256_hex(encoded):
        raise ValueError("Signed manifest digest does not match")
    try:
        signature_bytes = base64.b64decode(signature.get("value", ""), validate=True)
        Ed25519PublicKey.from_public_bytes(public_raw).verify(signature_bytes, encoded)
    except (InvalidSignature, ValueError, TypeError) as exc:
        raise ValueError("Manifest digital signature verification failed") from exc
    return True
