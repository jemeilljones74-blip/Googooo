import unittest

from tools.dl1_molecular_evidence_registry import EVIDENCE
from tools.dl1_evidence_comparison import compatibility, validate_registry


class EvidenceComparisonTests(unittest.TestCase):
    def test_registry_schema(self):
        self.assertEqual(validate_registry(EVIDENCE), [])

    def test_mechanisms_never_cross_pool(self):
        kinesin = next(x for x in EVIDENCE if x["id"] == "KIN-VISSCHER-1999")
        dna_walker = next(x for x in EVIDENCE if x["id"] == "DNA-JUNG-2016")
        result = compatibility(kinesin, dna_walker, "step_size")
        self.assertFalse(result["comparable"])
        self.assertEqual(result["reason"], "mechanism classes differ")

    def test_missing_conditions_block_comparison(self):
        first = next(x for x in EVIDENCE if x["id"] == "KIN-VISSCHER-1999")
        second = next(x for x in EVIDENCE if x["id"] == "KIN-KOJIMA-1997")
        self.assertFalse(compatibility(first, second, "step_size")["comparable"])

    def test_missing_observable_rejected_within_mechanism(self):
        first = next(x for x in EVIDENCE if x["id"] == "KIN-VISSCHER-1999")
        second = next(x for x in EVIDENCE if x["id"] == "KIN-KOJIMA-1997")
        with self.assertRaises(ValueError):
            compatibility(first, second, "force_velocity")

    def test_identical_complete_conditions_pass(self):
        first = {
            "mechanism_class": "protein_motor",
            "observable": ["step_size"],
            "conditions": {
                "construct": "x",
                "assay_geometry": "x",
                "atp_uM": 1,
                "temperature_C": 25,
                "load_pN": 0,
            },
        }
        second = {
            "mechanism_class": "protein_motor",
            "observable": ["step_size"],
            "conditions": {
                "construct": "x",
                "assay_geometry": "x",
                "atp_uM": 1,
                "temperature_C": 25,
                "load_pN": 0,
            },
        }
        self.assertTrue(compatibility(first, second, "step_size")["comparable"])

    def test_duplicate_ids_detected(self):
        self.assertTrue(any("duplicate id" in error for error in validate_registry([EVIDENCE[0], EVIDENCE[0]])))


if __name__ == "__main__":
    unittest.main()
