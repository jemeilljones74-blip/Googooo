import unittest

from tools.dna_sentinel_antibody import AntibodyResponseEngine


def event(event_id="evt-1", features=None, severity=5, signal_kind="wallet.config_change"):
    return {
        "event_id": event_id,
        "signal_kind": signal_kind,
        "severity": severity,
        "features": features or {"operation": "permission_change", "origin": "unknown"},
    }


class AntibodyResponseTests(unittest.TestCase):
    def test_known_signature_is_recognized(self):
        signature = {"operation": "permission_change", "origin": "unknown"}
        engine = AntibodyResponseEngine({"known-wallet-change": signature})
        report = engine.analyze([event(features=signature, severity=8)])
        result = report["results"][0]
        self.assertEqual(result["classification"], "known_threat_pattern")
        self.assertEqual(result["matched_signature"], "known-wallet-change")
        self.assertEqual(result["recommended_action"], "quarantine")

    def test_unknown_pattern_requires_recurrence_before_escalation(self):
        engine = AntibodyResponseEngine(recurrence_threshold=2)
        first = engine.analyze([event()])["results"][0]
        second = engine.analyze([event("evt-2")])["results"][0]
        self.assertEqual(first["classification"], "unrecognized_pattern")
        self.assertEqual(first["recommended_action"], "alert")
        self.assertEqual(second["classification"], "recurring_unrecognized_pattern")
        self.assertEqual(second["recommended_action"], "manual_review")
        self.assertEqual(second["recurrence_count"], 2)

    def test_high_severity_unrecognized_event_escalates_for_review(self):
        result = AntibodyResponseEngine().analyze([event(severity=9)])["results"][0]
        self.assertEqual(result["recommended_action"], "manual_review")

    def test_policy_can_strengthen_but_not_weaken_response(self):
        class Policy:
            def evaluate(self, kind, severity):
                return {"decision": "quarantine", "enforcement": "recommendation_only"}
        result = AntibodyResponseEngine(policy_engine=Policy()).analyze([event()])["results"][0]
        self.assertEqual(result["recommended_action"], "quarantine")

        class WeakPolicy:
            def evaluate(self, kind, severity):
                return {"decision": "alert", "enforcement": "recommendation_only"}
        engine = AntibodyResponseEngine(
            {"known": {"operation": "permission_change", "origin": "unknown"}},
            policy_engine=WeakPolicy(),
        )
        result = engine.analyze([event(features={"operation": "permission_change", "origin": "unknown"}, severity=8)])["results"][0]
        self.assertEqual(result["recommended_action"], "quarantine")

    def test_report_confirms_no_execution_or_enforcement(self):
        report = AntibodyResponseEngine().analyze([event()])
        self.assertEqual(report["enforcement"], "none")
        self.assertFalse(report["automatic_signature_learning"])
        self.assertFalse(report["code_execution"])
        self.assertFalse(report["system_isolation_performed"])

    def test_rejects_bad_events_and_features(self):
        engine = AntibodyResponseEngine()
        with self.assertRaises(ValueError):
            engine.analyze({"not": "a list"})
        with self.assertRaises(ValueError):
            engine.analyze([event(features={"bad feature": "x"})])
        with self.assertRaises(ValueError):
            engine.analyze([event(severity=True)])

    def test_rejects_invalid_signature_configuration(self):
        with self.assertRaises(ValueError):
            AntibodyResponseEngine({"bad id!": {"operation": "x"}})
        with self.assertRaises(ValueError):
            AntibodyResponseEngine(recurrence_threshold=1)


if __name__ == "__main__":
    unittest.main()
