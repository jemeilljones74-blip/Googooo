import base64
import copy
import unittest
from datetime import datetime, timezone, timedelta

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.dna_sentinel_policy import (
    SCHEMA, SentinelPolicyEngine, canonical_json, sha256_hex,
)


def make_keys():
    private = Ed25519PrivateKey.generate()
    raw_private = private.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    raw_public = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    public_b64 = base64.b64encode(raw_public).decode("ascii")
    key_id = sha256_hex(raw_public)[:24]
    return private, key_id, public_b64


def policy(version=1, parent=None, issued=None, expires=None, rules=None):
    now = datetime(2026, 12, 28, tzinfo=timezone.utc)
    return {
        "schema": SCHEMA,
        "policy_version": version,
        "parent_policy_sha256": parent,
        "issued_at": (issued or now).isoformat().replace("+00:00", "Z"),
        "expires_at": (expires or now + timedelta(days=30)).isoformat().replace("+00:00", "Z"),
        "rules": rules or [{
            "rule_id": "wallet-config-change",
            "signal_kind": "wallet.config_change",
            "min_severity": 5,
            "action": "quarantine",
        }],
    }


def sign(payload, private, key_id):
    signature = private.sign(canonical_json(payload))
    return {
        "payload": payload,
        "signature": {
            "algorithm": "Ed25519",
            "key_id": key_id,
            "value": base64.b64encode(signature).decode("ascii"),
        },
    }


class SentinelPolicyTests(unittest.TestCase):
    def setUp(self):
        self.private, self.key_id, self.public_b64 = make_keys()
        self.initial = policy()
        self.engine = SentinelPolicyEngine(self.initial, {self.key_id: self.public_b64})
        self.now = datetime(2026, 12, 28, 12, tzinfo=timezone.utc)

    def next_update(self, **kwargs):
        payload = policy(
            version=2,
            parent=self.engine.policy_digest,
            issued=self.now - timedelta(minutes=1),
            expires=self.now + timedelta(days=10),
            **kwargs,
        )
        return sign(payload, self.private, self.key_id)

    def test_signed_policy_update_advances_version_and_lineage(self):
        old_digest = self.engine.policy_digest
        new_digest = self.engine.apply_signed_update(self.next_update(), now=self.now)
        self.assertEqual(self.engine.policy_version, 2)
        self.assertNotEqual(old_digest, new_digest)
        self.assertEqual(len(self.engine.history), 2)

    def test_policy_evaluation_uses_allowlisted_action(self):
        result = self.engine.evaluate("wallet.config_change", 8)
        self.assertEqual(result["decision"], "quarantine")
        self.assertEqual(result["enforcement"], "recommendation_only")

    def test_unknown_signal_defaults_to_manual_review(self):
        result = self.engine.evaluate("unknown.signal", 9)
        self.assertEqual(result["decision"], "manual_review")
        self.assertIsNone(result["matched_rule"])

    def test_expired_active_policy_fails_to_manual_review(self):
        expired_at = datetime(2026, 12, 28, 11, tzinfo=timezone.utc)
        result = self.engine.evaluate("wallet.config_change", 9, now=self.now)
        self.assertEqual(result["decision"], "manual_review")
        self.assertEqual(result["reason"], "active_policy_expired")

    def test_rejects_untrusted_signer(self):
        other, _, _ = make_keys()
        envelope = self.next_update()
        envelope["signature"]["value"] = base64.b64encode(
            other.sign(canonical_json(envelope["payload"]))
        ).decode("ascii")
        with self.assertRaisesRegex(ValueError, "signature verification"):
            self.engine.apply_signed_update(envelope, now=self.now)

    def test_rejects_tampered_policy_payload(self):
        envelope = self.next_update()
        envelope["payload"]["rules"][0]["action"] = "execute"
        with self.assertRaisesRegex(ValueError, "signature verification"):
            self.engine.apply_signed_update(envelope, now=self.now)

    def test_rejects_policy_version_rollback_or_skip(self):
        for version in (1, 3):
            payload = policy(version=version, parent=self.engine.policy_digest,
                             issued=self.now - timedelta(minutes=1),
                             expires=self.now + timedelta(days=10))
            with self.assertRaisesRegex(ValueError, "advance exactly one"):
                self.engine.apply_signed_update(sign(payload, self.private, self.key_id), now=self.now)

    def test_rejects_wrong_parent_digest(self):
        payload = policy(version=2, parent="0" * 64,
                         issued=self.now - timedelta(minutes=1),
                         expires=self.now + timedelta(days=10))
        with self.assertRaisesRegex(ValueError, "lineage"):
            self.engine.apply_signed_update(sign(payload, self.private, self.key_id), now=self.now)

    def test_rejects_expired_policy(self):
        payload = policy(version=2, parent=self.engine.policy_digest,
                         issued=self.now - timedelta(days=4),
                         expires=self.now - timedelta(days=1))
        with self.assertRaisesRegex(ValueError, "expired"):
            self.engine.apply_signed_update(sign(payload, self.private, self.key_id), now=self.now)

    def test_rejects_unknown_action_and_duplicate_rule(self):
        bad_action = policy(version=2, rules=[{
            "rule_id": "bad", "signal_kind": "x.y",
            "min_severity": 1, "action": "execute",
        }])
        with self.assertRaisesRegex(ValueError, "unsupported"):
            SentinelPolicyEngine(bad_action, {self.key_id: self.public_b64})
        duplicate = policy(version=2, rules=[
            {"rule_id": "same", "signal_kind": "x.y", "min_severity": 1, "action": "alert"},
            {"rule_id": "same", "signal_kind": "x.z", "min_severity": 2, "action": "alert"},
        ])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            SentinelPolicyEngine(duplicate, {self.key_id: self.public_b64})

    def test_rejects_untrusted_key_id_mismatch(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            SentinelPolicyEngine(self.initial, {"0" * 24: self.public_b64})


if __name__ == "__main__":
    unittest.main()
