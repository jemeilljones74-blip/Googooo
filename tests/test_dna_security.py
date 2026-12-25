import copy

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from lumencad.dna_security import (
    AntibodyNode, BundleRejected, create_bundle, public_key_bytes, verify_bundle,
)
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey\nfrom cryptography.hazmat.primitives.serialization import Encoding, PublicFormat


@pytest.fixture
def keys():
    private = Ed25519PrivateKey.generate()
    return private, private.public_key()


def good_rules():
    return [{"id": "r-1", "action": "rate_limit", "indicator": "login-burst", "scope": "login"}]


def test_signed_policy_verifies(keys):
    private, public = keys
    bundle = create_bundle(private_key=private, publisher="dna-release", target="lumencad",
                           version=1, rules=good_rules(), now=100)
    verified = verify_bundle(bundle, trusted_key=public, expected_publisher="dna-release",
                             expected_target="lumencad", current_version=0, now=101)
    assert verified.version == 1
    assert len(verified.digest) == 64


def test_tampered_payload_rejected(keys):
    private, public = keys
    bundle = create_bundle(private_key=private, publisher="dna-release", target="lumencad",
                           version=1, rules=good_rules(), now=100)
    bundle["payload"]["rules"][0]["indicator"] = "attacker"
    with pytest.raises(BundleRejected):
        verify_bundle(bundle, trusted_key=public, expected_publisher="dna-release",
                      expected_target="lumencad", current_version=0, now=101)


def test_wrong_key_rejected(keys):
    private, _ = keys
    attacker = Ed25519PrivateKey.generate()
    bundle = create_bundle(private_key=attacker, publisher="dna-release", target="lumencad",
                           version=1, rules=good_rules(), now=100)
    with pytest.raises(BundleRejected):
        verify_bundle(bundle, trusted_key=private.public_key(), expected_publisher="dna-release",
                      expected_target="lumencad", current_version=0, now=101)


def test_expired_bundle_rejected(keys):
    private, public = keys
    bundle = create_bundle(private_key=private, publisher="dna-release", target="lumencad",
                           version=1, rules=good_rules(), ttl_seconds=5, now=100)
    with pytest.raises(BundleRejected):
        verify_bundle(bundle, trusted_key=public, expected_publisher="dna-release",
                      expected_target="lumencad", current_version=0, now=105)


def test_replay_and_downgrade_rejected(keys):
    private, public = keys
    bundle = create_bundle(private_key=private, publisher="dna-release", target="lumencad",
                           version=2, rules=good_rules(), now=100)
    with pytest.raises(BundleRejected):
        verify_bundle(bundle, trusted_key=public, expected_publisher="dna-release",
                      expected_target="lumencad", current_version=2, now=101)


def test_arbitrary_code_action_rejected(keys):
    private, public = keys
    rules = [{"id": "bad", "action": "execute_code", "indicator": "x", "scope": "all"}]
    bundle = create_bundle(private_key=private, publisher="dna-release", target="lumencad",
                           version=1, rules=rules, now=100)
    with pytest.raises(BundleRejected):
        verify_bundle(bundle, trusted_key=public, expected_publisher="dna-release",
                      expected_target="lumencad", current_version=0, now=101)


def test_wrong_target_rejected(keys):
    private, public = keys
    bundle = create_bundle(private_key=private, publisher="dna-release", target="other-app",
                           version=1, rules=good_rules(), now=100)
    with pytest.raises(BundleRejected):
        verify_bundle(bundle, trusted_key=public, expected_publisher="dna-release",
                      expected_target="lumencad", current_version=0, now=101)


def test_node_stages_then_activates_only_after_health_check(keys):
    private, public = keys
    node = AntibodyNode(node_id="node-a", target="lumencad", publisher="dna-release",
                        trusted_key=public)
    bundle = create_bundle(private_key=private, publisher="dna-release", target="lumencad",
                           version=1, rules=good_rules(), now=100)
    node.receive(bundle, now=101)
    with pytest.raises(BundleRejected):
        node.activate(health_check_passed=False)
    assert node.active_version == 0
    node.receive(bundle, now=101)
    assert node.activate(health_check_passed=True).version == 1
    assert node.active_version == 1


def test_other_nodes_can_verify_same_signed_policy(keys):
    private, public = keys
    bundle = create_bundle(private_key=private, publisher="dna-release", target="lumencad",
                           version=1, rules=good_rules(), now=100)
    nodes = [AntibodyNode(node_id=f"node-{i}", target="lumencad",
                          publisher="dna-release", trusted_key=public) for i in range(2)]
    assert [n.receive(bundle, now=101).version for n in nodes] == [1, 1]


def test_raw_key_export_is_public_only(keys):
    private, _ = keys
    raw = public_key_bytes(private)
    assert len(raw) == 32
    assert raw == Ed25519PublicKey.from_public_bytes(raw).public_bytes(Encoding.Raw, PublicFormat.Raw)
