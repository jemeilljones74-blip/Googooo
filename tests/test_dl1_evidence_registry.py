"""Tests for DL1.16 evidence provenance and classification gates."""
import unittest

from tools.dl1_evidence_registry import register_evidence, validate_evidence_record


def record(**overrides):
    item = {
        "id": "OBS-001",
        "claim": "A track-associated walker advanced along a defined track.",
        "evidence_class": "experimental_observation",
        "source_id": "doi:10.example/source",
        "observable": "track_position_change",
        "conditions": {"temperature": "reported by source"},
        "units": "nm",
        "method": "single-molecule tracking (source-reported)",
        "uncertainty": "not extracted",
        "limitations": "Illustrative schema test; not a real observation.",
        "validation_status": "reported",
    }
    item.update(overrides)
    return item


class EvidenceRegistryTests(unittest.TestCase):
    def test_complete_experimental_record_is_structurally_valid(self):
        self.assertEqual(validate_evidence_record(record()), [])

    def test_experimental_record_requires_source_and_method(self):
        errors = validate_evidence_record(record(source_id="", method=""))
        self.assertTrue(any("source_id" in error for error in errors))
        self.assertTrue(any("method" in error for error in errors))

    def test_numeric_measurement_requires_units_method_conditions_and_source(self):
        errors = validate_evidence_record(record(
            measured_value=2.5, units=None, method="", conditions={}, source_id=""
        ))
        for field in ("units", "method", "conditions", "source identifier"):
            self.assertTrue(any(field in error for error in errors))

    def test_computational_result_requires_limitations(self):
        errors = validate_evidence_record(record(
            evidence_class="computational_result", limitations=""
        ))
        self.assertTrue(any("limitations" in error for error in errors))

    def test_registry_rejects_duplicate_ids_and_copies_records(self):
        source = record()
        with self.assertRaises(ValueError):
            register_evidence([source, source])
        accepted = register_evidence([source])
        accepted["records"][0]["claim"] = "changed"
        self.assertNotEqual(source["claim"], "changed")

    def test_invalid_classification_rejected(self):
        self.assertTrue(validate_evidence_record(record(evidence_class="guess")))


if __name__ == "__main__":
    unittest.main()
