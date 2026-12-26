"""Tests for the BTC-M1 supervisory analytics and DNA recovery integration."""
import unittest

from tools.btc_m1_supervisor import BTCM1Supervisor, MinerModuleTelemetry
from tools.btc_m1_dna_security import CandidateRoute, VerificationEvidence, WalkerState


def sample(mid="asic-01", h=100, p=2.0, temp=55, clock=500, digest="abc"):
    return MinerModuleTelemetry(mid, h, p, temp, clock, 1.0, digest)


def good_route():
    return CandidateRoute("route-a", "cfg-v2", VerificationEvidence(
        signature_valid=True, provenance_valid=True, policy_approved=True,
        compatibility_passed=True, health_check_passed=True, risk_score=0.04,
    ))


class BTCM1SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.s = BTCM1Supervisor(
            power_budget_kw=5, thermal_limit_c=75,
            expected_configuration_digest="abc",
        )

    def test_aggregates_parallel_modules_and_efficiency(self):
        self.s.ingest(sample("a", 100, 2.0))
        result = self.s.ingest(sample("b", 50, 1.0))
        summary = result["summary"]
        self.assertEqual(summary["module_count"], 2)
        self.assertEqual(summary["total_hashrate_th_s"], 150)
        self.assertEqual(summary["total_power_kw"], 3)
        self.assertAlmostEqual(summary["system_efficiency_j_per_th"], 20)

    def test_detects_thermal_and_power_alerts(self):
        result = self.s.ingest(sample(h=100, p=6, temp=82))
        self.assertIn("power_budget_exceeded", result["alerts"])
        self.assertIn("thermal_limit_exceeded", result["alerts"])

    def test_detects_configuration_integrity_mismatch(self):
        result = self.s.ingest(sample(digest="unexpected"))
        self.assertIn("configuration_integrity_mismatch", result["alerts"])

    def test_detects_hashrate_drop_from_baseline(self):
        self.s.ingest(sample(h=100))
        result = self.s.ingest(sample(h=70, p=2.0, temp=55))
        self.assertIn("hashrate_drop", result["alerts"])

    def test_dna_recovery_completes_five_stage_cycle(self):
        result = self.s.begin_dna_recovery(
            event_id="incident-1", current_version="cfg-v1",
            candidate_routes=[good_route()], post_switch_health_passed=True,
        )
        self.assertEqual(result["state"], WalkerState.ATTACHED.value)
        self.assertEqual(result["active_version"], "cfg-v2")
        self.assertEqual(
            [e["reaction"] for e in result["events"]][1:6],
            ["initial_attachment", "foothold_recognition",
             "strand_displacement", "release", "reattachment"],
        )

    def test_dna_recovery_rolls_back_after_failed_health_check(self):
        result = self.s.begin_dna_recovery(
            event_id="incident-2", current_version="cfg-v1",
            candidate_routes=[good_route()], post_switch_health_passed=False,
        )
        self.assertEqual(result["state"], WalkerState.QUARANTINED.value)
        self.assertEqual(result["active_version"], "cfg-v1")

    def test_rejects_nan_telemetry(self):
        with self.assertRaises(ValueError):
            self.s.ingest(sample(h=float("nan")))


if __name__ == "__main__":
    unittest.main()
