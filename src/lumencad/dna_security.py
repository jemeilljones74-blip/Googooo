"""DNA Security prototype: signed, declarative defensive policy bundles.

This module deliberately transfers policy data, not executable code. A receiving
node verifies publisher identity, signature, target, expiry, and monotonic version
before staging a policy. Production key custody and transport are separate concerns.
"""
from __future__ import annotations

import base64
import hashlib
import json
import time
from dataclasses import dataclass
from typing import Any, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

SCHEMA = "dna-antibody-policy/v1"
ALLOWED_ACTIONS = {"rate_limit", "block_indicator", "revoke_session", "raise_alert"}
MAX_BUNDLE_BYTES = 64 * 1024


class BundleRejected(ValueError):
    """A response bundle failed trust or policy validation."""


def _canonical(value: Mapping[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def public_key_bytes(private_key: Ed25519PrivateKey) -> bytes:
    return private_key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)


@dataclass(frozen=True)
class VerifiedPolicy:
    bundle_id: str
    version: int
    target: str
    expires_at: int
    rules: tuple[dict[str, Any], ...]
    digest: str


def create_bundle(*, private_key: Ed25519PrivateKey, publisher: str, target: str,
                  version: int, rules: list[dict[str, Any]], ttl_seconds: int = 900,
                  now: int | None = None, bundle_id: str = "local-test") -> dict[str, Any]:
    now = int(time.time()) if now is None else int(now)
    if not publisher or not target or version < 1 or not 1 <= ttl_seconds <= 86400:
        raise ValueError("invalid bundle metadata")
    payload = {
        "schema": SCHEMA, "bundle_id": bundle_id, "publisher": publisher,
        "target": target, "version": version, "issued_at": now,
        "expires_at": now + ttl_seconds, "rules": rules,
    }
    signature = private_key.sign(_canonical(payload))
    return {"payload": payload, "signature": base64.b64encode(signature).decode("ascii")}


def verify_bundle(bundle: Mapping[str, Any], *, trusted_key: Ed25519PublicKey,
                  expected_publisher: str, expected_target: str,
                  current_version: int, now: int | None = None) -> VerifiedPolicy:
    now = int(time.time()) if now is None else int(now)
    try:
        raw = _canonical(bundle)
        if len(raw) > MAX_BUNDLE_BYTES:
            raise BundleRejected("bundle exceeds size limit")
        payload = bundle["payload"]
        signature = base64.b64decode(bundle["signature"], validate=True)
        if not isinstance(payload, dict) or set(payload) != {
            "schema", "bundle_id", "publisher", "target", "version",
            "issued_at", "expires_at", "rules"
        }:
            raise BundleRejected("invalid payload shape")
        trusted_key.verify(signature, _canonical(payload))
    except BundleRejected:
        raise
    except (KeyError, TypeError, ValueError, InvalidSignature) as exc:
        raise BundleRejected("signature or encoding validation failed") from exc

    if payload["schema"] != SCHEMA:
        raise BundleRejected("unsupported schema")
    if payload["publisher"] != expected_publisher or payload["target"] != expected_target:
        raise BundleRejected("untrusted publisher or wrong target")
    if type(payload["version"]) is not int or payload["version"] <= current_version:
        raise BundleRejected("replay or downgrade")
    if type(payload["issued_at"]) is not int or type(payload["expires_at"]) is not int:
        raise BundleRejected("invalid timestamps")
    if payload["issued_at"] > now + 30 or payload["expires_at"] <= now:
        raise BundleRejected("bundle is expired or not yet valid")
    if not isinstance(payload["rules"], list) or len(payload["rules"]) > 100:
        raise BundleRejected("invalid rule collection")

    for rule in payload["rules"]:
        if not isinstance(rule, dict) or set(rule) != {"id", "action", "indicator", "scope"}:
            raise BundleRejected("invalid rule structure")
        if rule["action"] not in ALLOWED_ACTIONS:
            raise BundleRejected("executable or unsupported action rejected")
        if not all(isinstance(rule[k], str) and 0 < len(rule[k]) <= 256
                   for k in ("id", "indicator", "scope")):
            raise BundleRejected("invalid rule fields")

    digest = hashlib.sha256(_canonical(payload)).hexdigest()
    return VerifiedPolicy(
        bundle_id=payload["bundle_id"], version=payload["version"],
        target=payload["target"], expires_at=payload["expires_at"],
        rules=tuple(payload["rules"]), digest=digest,
    )


class AntibodyNode:
    """Small in-memory node proving verify -> stage -> activate semantics."""

    def __init__(self, *, node_id: str, target: str, publisher: str,
                 trusted_key: Ed25519PublicKey):
        self.node_id = node_id
        self.target = target
        self.publisher = publisher
        self.trusted_key = trusted_key
        self.active_version = 0
        self.active_policy: VerifiedPolicy | None = None
        self.staged_policy: VerifiedPolicy | None = None

    def receive(self, bundle: Mapping[str, Any], *, now: int | None = None) -> VerifiedPolicy:
        verified = verify_bundle(
            bundle, trusted_key=self.trusted_key,
            expected_publisher=self.publisher, expected_target=self.target,
            current_version=max(self.active_version,
                                self.staged_policy.version if self.staged_policy else 0),
            now=now,
        )
        self.staged_policy = verified
        return verified

    def activate(self, *, health_check_passed: bool) -> VerifiedPolicy:
        if self.staged_policy is None:
            raise BundleRejected("no verified policy staged")
        if not health_check_passed:
            self.staged_policy = None
            raise BundleRejected("canary health check failed; previous policy retained")
        self.active_policy = self.staged_policy
        self.active_version = self.staged_policy.version
        self.staged_policy = None
        return self.active_policy

    def rollback(self) -> None:
        """Clear staged changes; production rollback requires a separately retained release."""
        self.staged_policy = None
