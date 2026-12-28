import unittest
from tools.dna_sentinel_transaction_monitor import ReadOnlyTransactionMonitor, _digest


def tx(event_id="tx-001", **overrides):
    record = {
        "event_id": event_id,
        "chain": "ethereum",
        "direction": "out",
        "amount": "2.5",
        "asset": "ETH",
        "timestamp": "2026-12-28T12:00:00Z",
        "destination": "wallet-destination-A",
    }
    record.update(overrides)
    return record


class ReadOnlyTransactionMonitorTests(unittest.TestCase):
    def test_normal_record_has_no_findings(self):
        report = ReadOnlyTransactionMonitor().analyze([tx()])
        self.assertEqual(report["finding_count"], 0)
        self.assertEqual(report["mode"], "read_only")
        self.assertEqual(report["enforcement"], "none")
        self.assertFalse(report["sensitive_material_accessed"])

    def test_duplicate_event_is_flagged_without_exposing_identifier(self):
        report = ReadOnlyTransactionMonitor().analyze([tx(), tx()])
        self.assertEqual(report["finding_count"], 1)
        finding = report["findings"][0]
        self.assertEqual(finding["code"], "duplicate_event_id")
        self.assertNotIn("tx-001", str(finding))
        self.assertEqual(len(finding["event_fingerprint"]), 64)

    def test_amount_threshold_and_unrecognized_destination(self):
        monitor = ReadOnlyTransactionMonitor(
            max_outgoing_by_asset={"ETH": "1.0"},
            approved_destination_hashes=[_digest("known-destination")],
        )
        report = monitor.analyze([tx()])
        codes = {f["code"] for f in report["findings"]}
        self.assertEqual(codes, {"outgoing_amount_over_limit", "unrecognized_destination"})

    def test_unsupported_chain_flagged(self):
        report = ReadOnlyTransactionMonitor().analyze([tx(chain="unknown-chain")])
        self.assertIn("unsupported_chain", {f["code"] for f in report["findings"]})

    def test_rejects_negative_or_nonfinite_amount(self):
        for amount in ("-1", "NaN", "Infinity"):
            with self.assertRaises(ValueError):
                ReadOnlyTransactionMonitor().analyze([tx(amount=amount)])

    def test_rejects_missing_fields_and_invalid_direction(self):
        with self.assertRaises(ValueError):
            ReadOnlyTransactionMonitor().analyze([{"event_id": "x"}])
        with self.assertRaisesRegex(ValueError, "direction"):
            ReadOnlyTransactionMonitor().analyze([tx(direction="sideways")])

    def test_rejects_mapping_instead_of_record_sequence(self):
        with self.assertRaises(ValueError):
            ReadOnlyTransactionMonitor().analyze(tx())

    def test_enforces_record_count_limit(self):
        monitor = ReadOnlyTransactionMonitor()
        records = (tx(event_id=f"tx-{i}") for i in range(10_001))
        with self.assertRaisesRegex(ValueError, "record limit"):
            monitor.analyze(records)


if __name__ == "__main__":
    unittest.main()
