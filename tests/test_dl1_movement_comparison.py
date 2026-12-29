"""Tests for DL1.18 movement-evidence comparability rules."""
import unittest

from tools.dl1_movement_comparison import compare_records, movement_profile, validate_record


def record(**overrides):
    value = {
        "record_id": "dna-walker-1",
        "system_class": "synthetic_DNA_walker",
        "moving_object": "DNA walker construct",
        "track_or_substrate": "surface-bound DNA track",
        "attachment_mechanism": "sequence-specific hybridization",
        "release_trigger": "toehold-mediated strand displacement",
        "energy_source": "chemical free energy of strand exchange",
        "directionality_source": "track sequence asymmetry",
        "observable": "step_rate",
        "value": 0.8,
        "unit": "s^-1",
        "conditions": {"temperature_K": 298, "buffer": "reported assay buffer"},
        "method": "single-molecule fluorescence",
        "source": "doi:10.example/source",
        "comparability_group": "synthetic_DNA_walker_step_rate",
    }
    value.update(overrides)
    return value


class MovementComparisonTests(unittest.TestCase):
    def test_complete_record_validates(self):
        self.assertEqual(validate_record(record()), [])

    def test_missing_provenance_rejected(self):
        item = record()
        del item["source"]
        self.assertIn("missing:source", validate_record(item))
        with self.assertRaises(ValueError):
            movement_profile(item)

    def test_same_group_and_context_can_compare(self):
        left, right = record(), record(record_id="dna-walker-2", value=0.5)
        result = compare_records(left, right)
        self.assertTrue(result["eligible_for_direct_comparison"])
        self.assertAlmostEqual(result["numeric_difference"], 0.3)

    def test_dna_walker_rate_not_comparable_to_kinesin_step_size(self):
        kinesin = record(
            record_id="kinesin-1", system_class="biological_protein_motor",
            moving_object="kinesin motor protein", track_or_substrate="microtubule",
            attachment_mechanism="motor-domain microtubule binding",
            release_trigger="nucleotide-cycle-dependent detachment",
            energy_source="ATP hydrolysis", directionality_source="motor mechanochemistry",
            observable="step_size", value=8.0, unit="nm",
            method="optical trapping", comparability_group="kinesin_step_size",
        )
        result = compare_records(record(), kinesin)
        self.assertFalse(result["eligible_for_direct_comparison"])
        self.assertIsNone(result["numeric_difference"])
        self.assertTrue(any("observable" in reason for reason in result["reasons"]))
        self.assertTrue(any("system classes" in reason for reason in result["reasons"]))

    def test_different_conditions_prevent_direct_comparison(self):
        result = compare_records(record(), record(record_id="other", conditions={"temperature_K": 310}))
        self.assertFalse(result["eligible_for_direct_comparison"])
        self.assertIsNone(result["numeric_difference"])

    def test_unit_mismatch_is_not_silently_converted(self):
        result = compare_records(record(), record(record_id="other", unit="min^-1"))
        self.assertFalse(result["eligible_for_direct_comparison"])
        self.assertTrue(any("units differ" in reason for reason in result["reasons"]))


if __name__ == "__main__":
    unittest.main()
