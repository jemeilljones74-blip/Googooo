"""Tests for the LUMEN BTC-M1 DNA-inspired defensive security controller."""
import unittest

from tools.btc_m1_dna_security import (
    CandidateRoute, DNAInspiredSecurityController, SecurityEvent,
    VerificationEvidence, WalkerState, reaction_readiness,
)


def route(route_id="r1", version="v2", **overrides):
    values = dict(
        signature_valid=True, provenance_valid=True, policy_approved=True,
        compatibility_passed=True, health_check_passed=True, risk_score=0.05,
    )
    values.update(overrides)
    return CandidateRoute(route_id, version, VerificationEvidence(**values))


def begin():
    c = DNAInspiredSecurityController("v1")
    c.attach()
    c.recognize(SecurityEvent("evt-1", "configuration_anomaly", 7, 1.0, "test"))
    return c


class DNAInspiredSecurityTests(unittest.TestCase):
    def test_five_reaction_cycle_preserves_active_until_release(self):
        c = begin()
        c.stage([route()])
        self.assertEqual(c.state, WalkerState.DISPLACED)
        self.assertEqual(c.active_version, "v1")
        c.release()
        self.assertEqual(c.active_version, "v2")
        c.reattach(True)
        self.assertEqual(c.state, WalkerState.ATTACHED)
        self.assertEqual(c.active_version, "v2")
        reactions = [e["reaction"] for e in c.events]
        self.assertEqual(reactions[1:6], [
            "initial_attachment", "foothold_recognition",
            "strand_displacement", "release", "reattachment",
        ])

    def test_rejects_candidate_missing_signature(self):
        c = begin()
        with self.assertRaises(RuntimeError):
            c.stage([route(signature_valid=False)])
        self.assertEqual(c.state, WalkerState.QUARANTINED)
        self.assertEqual(c.active_version, "v1")

    def test_rejects_candidate_missing_provenance(self):
        c = begin()
        with self.assertRaises(RuntimeError):
            c.stage([route(provenance_valid=False)])
        self.assertEqual(c.state, WalkerState.QUARANTINED)

    def test_branch_selection_chooses_unique_lowest_risk_eligible_route(self):
        c = begin()
        selected = c.stage([
            route("higher-risk", "v3", risk_score=0.12),
            route("lower-risk", "v2", risk_score=0.02),
            route("invalid", "v4", policy_approved=False, risk_score=0.001),
        ])
        self.assertEqual(selected.route_id, "lower-risk")

    def test_equal_best_routes_fail_closed(self):
        c = begin()
        with self.assertRaises(RuntimeError):
            c.stage([route("a", "v2", risk_score=0.02),
                     route("b", "v3", risk_score=0.02)])
        self.assertEqual(c.state, WalkerState.QUARANTINED)

    def test_post_switch_failure_rolls_back_and_quarantines(self):
        c = begin()
        c.stage([route()])
        c.release()
        with self.assertRaises(RuntimeError):
            c.reattach(False)
        self.assertEqual(c.active_version, "v1")
        self.assertEqual(c.state, WalkerState.QUARANTINED)

    def test_cannot_release_without_staging(self):
        c = begin()
        with self.assertRaises(RuntimeError):
            c.release()

    def test_no_eligible_route_keeps_original_version(self):
        c = begin()
        with self.assertRaises(RuntimeError):
            c.stage([route(compatibility_passed=False)])
        self.assertEqual(c.active_version, "v1")

    def test_reaction_probability_is_analysis_only(self):
        self.assertAlmostEqual(reaction_readiness(2.0, 0.5), 0.6321205588, places=8)

    def test_risk_threshold_validation(self):
        with self.assertRaises(ValueError):
            DNAInspiredSecurityController("v1", max_risk_score=1.5)


if __name__ == "__main__":
    unittest.main()
