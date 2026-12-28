"""LUMEN DNA Sentinel: signed, bounded adaptive defense policies.

Policy updates are data-only. This module never executes downloaded code,
rewrites trusted executables, or directly quarantines a host or wallet.
It verifies Ed25519-signed policy envelopes and returns defensive decisions
for a separately reviewed enforcement adapter.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SCHEMA = "lumen-dna-sentinel-policy/v1"
_ALLOWED_ACTIONS = {"alert", "manual_review", "quarantine"}
_KIND = re.compile(r"^[a-z][a-z0-9_.-]{0,63}$")
_RULE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
_ACTION_RANK = {"alert": 1, "manual_review": 2, "quarantine": 3}


def canonical_json(value: Any) -> bytes:
    """Stable JSON bytes for policy digests and signatures."""
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


def sha256_hex(value: bytes) -> str:
    if not isinstance(value, bytes):
        raise TypeError("value must be bytes")
    return hashlib.sha256(value).hexdigest()


def _utc(value: Any, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _validate_policy(payload: Mapping[str, Any]) -> dict:
    if not isinstance(payload, Mapping) or payload.get("schema") != SCHEMA:
        raise ValueError("unsupported Sentinel policy schema")
    version = payload.get("policy_version")
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise ValueError("policy_version must be a positive integer")
    rules = payload.get("rules")
    if not isinstance(rules, list) or not 1 <= len(rules) <= 100:
        raise ValueError("policy must contain between 1 and 100 rules")
    normalized = []
    seen = set()
    for rule in rules:
        if not isinstance(rule, Mapping):
            raise ValueError("each policy rule must be an object")
        rule_id = rule.get("rule_id")
        kind = rule.get("signal_kind")
        severity = rule.get("min_severity")
        action = rule.get("action")
        if not isinstance(rule_id, str) or not _RULE_ID.fullmatch(rule_id):
            raise ValueError("invalid rule_id")
        if rule_id in seen:
            raise ValueError("duplicate rule_id")
        if not isinstance(kind, str) or not _KIND.fullmatch(kind):
            raise ValueError("invalid signal_kind")
        if isinstance(severity, bool) or not isinstance(severity, int) or not 0 <= severity <= 10:
            raise ValueError("min_severity must be an integer from 0 to 10")
        if not isinstance(action, str) or action not in _ALLOWED_ACTIONS:
            raise ValueError("unsupported defensive action")
        seen.add(rule_id)
        normalized.append({
            "rule_id": rule_id,
            "signal_kind": kind,
            "min_severity": severity,
            "action": action,
        })
    normalized.sort(key=lambda item: item["rule_id"])
    return {
        "schema": SCHEMA,
        "policy_version": version,
        "issued_at": payload.get("issued_at"),
        "expires_at": payload.get("expires_at"),
        "rules": normalized,
    }


class SentinelPolicyEngine:
    """Verify and activate signed policy data; fail closed on invalid updates."""

    def __init__(self, initial_policy: Mapping[str, Any],
                 trusted_public_keys_b64: Mapping[str, str]):
        self._active = _validate_policy(initial_policy)
        _utc(self._active["issued_at"], "issued_at")
        _utc(self._active["expires_at"], "expires_at")
        if _utc(self._active["expires_at"], "expires_at") <= _utc(self._active["issued_at"], "issued_at"):
            raise ValueError("policy expiry must follow issue time")
        self._trusted = dict(trusted_public_keys_b64)
        self._validate_trust_store()
        self._history = [self.policy_digest]

    def _validate_trust_store(self) -> None:
        if not self._trusted:
            raise ValueError("at least one trusted policy-signing key is required")
        for key_id, encoded in self._trusted.items():
            if not isinstance(key_id, str) or not re.fullmatch(r"[0-9a-f]{24}", key_id):
                raise ValueError("invalid trusted key identifier")
            raw = self._decode_key(encoded)
            if hashlib.sha256(raw).hexdigest()[:24] != key_id:
                raise ValueError("trusted key identifier does not match public key")

    @staticmethod
    def _decode_key(encoded: Any) -> bytes:
        if not isinstance(encoded, str):
            raise ValueError("public key must be base64 text")
        try:
            raw = base64.b64decode(encoded, validate=True)
        except (ValueError, TypeError) as exc:
            raise ValueError("public key must be valid base64") from exc
        if len(raw) != 32:
            raise ValueError("Ed25519 public key must decode to 32 bytes")
        return raw

    @property
    def active_policy(self) -> dict:
        return json.loads(canonical_json(self._active))

    @property
    def policy_digest(self) -> str:
        return sha256_hex(canonical_json(self._active))

    @property
    def policy_version(self) -> int:
        return self._active["policy_version"]

    @property
    def history(self) -> tuple[str, ...]:
        return tuple(self._history)

    def apply_signed_update(self, envelope: Mapping[str, Any],
                            now: datetime | None = None) -> str:
        """Verify signer, signature, expiry, lineage, and schema before activation."""
        if not isinstance(envelope, Mapping):
            raise ValueError("signed policy envelope must be an object")
        payload = envelope.get("payload")
        signature = envelope.get("signature")
        if not isinstance(payload, Mapping) or not isinstance(signature, Mapping):
            raise ValueError("signed policy envelope is incomplete")
        key_id = signature.get("key_id")
        encoded_signature = signature.get("value")
        if not isinstance(key_id, str) or key_id not in self._trusted:
            raise ValueError("policy signer is not trusted")
        if not isinstance(encoded_signature, str):
            raise ValueError("policy signature is missing")
        try:
            signature_bytes = base64.b64decode(encoded_signature, validate=True)
        except (ValueError, TypeError) as exc:
            raise ValueError("policy signature is not valid base64") from exc
        public_raw = self._decode_key(self._trusted[key_id])
        try:
            Ed25519PublicKey.from_public_bytes(public_raw).verify(
                signature_bytes, canonical_json(payload)
            )
        except (InvalidSignature, ValueError, TypeError) as exc:
            raise ValueError("policy signature verification failed") from exc

        candidate = _validate_policy(payload)
        current_time = now or datetime.now(timezone.utc)
        if current_time.tzinfo is None:
            raise ValueError("verification time must include a timezone")
        issued = _utc(candidate["issued_at"], "issued_at")
        expires = _utc(candidate["expires_at"], "expires_at")
        if expires <= issued or current_time.astimezone(timezone.utc) >= expires:
            raise ValueError("policy is expired or has an invalid validity window")
        if issued > current_time.astimezone(timezone.utc):
            raise ValueError("policy issue time is in the future")
        if candidate["policy_version"] != self.policy_version + 1:
            raise ValueError("policy version must advance exactly one step")
        if payload.get("parent_policy_sha256") != self.policy_digest:
            raise ValueError("policy lineage does not match active policy")
        self._active = candidate
        self._history.append(self.policy_digest)
        return self.policy_digest

    def evaluate(self, signal_kind: str, severity: int, now: datetime | None = None) -> dict:
        """Return a bounded recommendation; enforcement is intentionally external."""
        current_time = now or datetime.now(timezone.utc)
        if current_time.tzinfo is None:
            raise ValueError("evaluation time must include a timezone")
        if current_time.astimezone(timezone.utc) >= _utc(self._active["expires_at"], "expires_at"):
            return {
                "decision": "manual_review",
                "matched_rule": None,
                "policy_version": self.policy_version,
                "policy_sha256": self.policy_digest,
                "enforcement": "recommendation_only",
                "reason": "active_policy_expired",
            }
        if not isinstance(signal_kind, str) or not _KIND.fullmatch(signal_kind):
            raise ValueError("invalid signal_kind")
        if isinstance(severity, bool) or not isinstance(severity, int) or not 0 <= severity <= 10:
            raise ValueError("severity must be an integer from 0 to 10")
        matches = [
            rule for rule in self._active["rules"]
            if rule["signal_kind"] == signal_kind and severity >= rule["min_severity"]
        ]
        if not matches:
            return {
                "decision": "manual_review",
                "matched_rule": None,
                "policy_version": self.policy_version,
                "policy_sha256": self.policy_digest,
                "enforcement": "recommendation_only",
            }
        selected = max(
            matches,
            key=lambda rule: (_ACTION_RANK[rule["action"]], rule["min_severity"], rule["rule_id"]),
        )
        return {
            "decision": selected["action"],
            "matched_rule": selected["rule_id"],
            "policy_version": self.policy_version,
            "policy_sha256": self.policy_digest,
            "enforcement": "recommendation_only",
        }
