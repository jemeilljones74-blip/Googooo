"""MAL GALAXY DNA: signed build provenance and immutable release manifests.

Independent of LUMEN Project DNA. Private signing keys must come from a
secret manager or KMS and must never be committed or embedded in artifacts.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

SCHEMA = "mal-galaxy-release-dna/v1"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha256_hex(payload: bytes) -> str:
    if not isinstance(payload, bytes):
        raise TypeError("Payload must be bytes")
    return hashlib.sha256(payload).hexdigest()


def _raw_key(value: str, size: int = 32) -> bytes:
    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, TypeError) as exc:
        raise ValueError("Key material must be valid base64") from exc
    if len(raw) != size:
        raise ValueError(f"Ed25519 key material must decode to {size} bytes")
    return raw


def public_key_b64(private_key_b64: str) -> str:
    key = Ed25519PrivateKey.from_private_bytes(_raw_key(private_key_b64))
    raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return base64.b64encode(raw).decode("ascii")


def build_release_manifest(*, application_id: str, application_name: str,
                           source_repository: str, source_commit: str,
                           runtime: str, builder: str,
                           artifacts: list[Mapping[str, Any]],
                           created_at: str | None = None) -> dict:
    """Create a deterministic release statement for source and OCI artifact."""
    for label, value in (("application_id", application_id), ("application_name", application_name),
                         ("source_repository", source_repository), ("source_commit", source_commit),
                         ("runtime", runtime), ("builder", builder)):
        if not isinstance(value, str) or not value.strip() or len(value) > 500:
            raise ValueError(f"{label} is required and must be at most 500 characters")
    if not isinstance(artifacts, list) or not artifacts:
        raise ValueError("At least one release artifact is required")
    normalized = []
    seen = set()
    for item in artifacts:
        if not isinstance(item, Mapping):
            raise ValueError("Artifact descriptors must be objects")
        name, digest, size = item.get("name"), item.get("sha256"), item.get("size_bytes")
        if not isinstance(name, str) or not name.strip() or len(name) > 200 or name in seen:
            raise ValueError("Artifact names must be unique non-empty strings up to 200 characters")
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise ValueError("Artifact SHA-256 must be 64 lowercase hexadecimal characters")
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise ValueError("Artifact size_bytes must be a non-negative integer")
        seen.add(name)
        normalized.append({"name": name, "sha256": digest, "size_bytes": size})
    normalized.sort(key=lambda x: x["name"])
    timestamp = created_at or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if not isinstance(timestamp, str) or not timestamp.strip():
        raise ValueError("created_at must be a non-empty timestamp")
    body = {
        "schema": SCHEMA,
        "application": {"id": application_id, "name": application_name},
        "source": {"repository": source_repository, "commit": source_commit},
        "build": {"runtime": runtime, "builder": builder, "created_at": timestamp},
        "artifacts": normalized,
        "artifact_set_sha256": sha256_hex(canonical_json(normalized)),
    }
    return body


def sign_manifest(manifest: Mapping[str, Any], private_key_b64: str) -> dict:
    if not isinstance(manifest, Mapping) or manifest.get("schema") != SCHEMA:
        raise ValueError("Unsupported MAL GALAXY DNA manifest")
    if "signature" in manifest:
        raise ValueError("Manifest is already signed")
    private = Ed25519PrivateKey.from_private_bytes(_raw_key(private_key_b64))
    body = dict(manifest)
    encoded = canonical_json(body)
    public_raw = private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    body["signature"] = {
        "algorithm": "Ed25519",
        "key_id": sha256_hex(public_raw)[:24],
        "signed_body_sha256": sha256_hex(encoded),
        "value": base64.b64encode(private.sign(encoded)).decode("ascii"),
    }
    return body


def verify_manifest(manifest: Mapping[str, Any], trusted_public_key_b64: str) -> bool:
    if not isinstance(manifest, Mapping) or manifest.get("schema") != SCHEMA:
        raise ValueError("Unsupported MAL GALAXY DNA manifest")
    signature = manifest.get("signature")
    if not isinstance(signature, Mapping) or signature.get("algorithm") != "Ed25519":
        raise ValueError("Manifest has no supported signature")
    public_raw = _raw_key(trusted_public_key_b64)
    if signature.get("key_id") != sha256_hex(public_raw)[:24]:
        raise ValueError("Manifest signing key is not trusted")
    body = {key: value for key, value in manifest.items() if key != "signature"}
    encoded = canonical_json(body)
    if signature.get("signed_body_sha256") != sha256_hex(encoded):
        raise ValueError("Manifest body digest does not match")
    try:
        value = base64.b64decode(signature.get("value", ""), validate=True)
        Ed25519PublicKey.from_public_bytes(public_raw).verify(value, encoded)
    except (InvalidSignature, ValueError, TypeError) as exc:
        raise ValueError("Manifest signature verification failed") from exc
    return True
