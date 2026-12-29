"""Tests for DL1.15 evidence-grounded mechanism registry."""
import unittest

from tools.dl1_mechanism_registry import (
    MECHANISMS, compare_mechanisms, list_mechanisms,
)


class MechanismRegistryTests(unittest.TestCase):
    def test_catalog_has_distinct_mechanism_families(self):
        catalog = list_mechanisms()
        ids = [item["id"] for item in catalog["mechanisms"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 4)

    def test_every_entry_has_evidence_and_core_dimensions(self):
        required = {
            "track", "attachment_cycle", "energy_source",
            "directionality_source", "detachment_risk", "autonomy",
            "evidence_level", "source_ids",
        }
        for item in MECHANISMS:
            self.assertTrue(required.issubset(item))
            self.assertTrue(item["source_ids"])

    def test_compare_highlights_mechanistic_differences(self):
        result = compare_mechanisms("DNA_STRAND_DISPLACEMENT", "PROTEIN_MOTOR")
        self.assertIsNone(result["ranking"])
        self.assertFalse(result["comparison"]["energy_source"]["same"])
        self.assertFalse(result["comparison"]["track"]["same"])

    def test_unknown_mechanism_rejected(self):
        with self.assertRaises(ValueError):
            compare_mechanisms("UNKNOWN", "PROTEIN_MOTOR")


if __name__ == "__main__":
    unittest.main()
