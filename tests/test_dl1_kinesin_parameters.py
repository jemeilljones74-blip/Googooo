"""DL1.31 study-provenance registry tests."""
import unittest

from tools.dl1_kinesin_parameters import (
    KINESIN1_STUDIES, validate_study_registry,
)


class KinesinParameterRegistryTests(unittest.TestCase):
    def test_registry_has_three_traceable_studies(self):
        result = validate_study_registry()
        self.assertEqual(result["study_count"], 3)
        self.assertTrue(all(item["doi"] for item in KINESIN1_STUDIES))

    def test_step_size_values_remain_study_specific(self):
        self.assertTrue(all(item.get("reported_step_nm") == 8.0
                            for item in KINESIN1_STUDIES))

    def test_no_cross_study_pooling_or_model_fit_claimed(self):
        result = validate_study_registry()
        self.assertFalse(result["cross_study_pooling_performed"])
        self.assertFalse(result["kinetic_model_fitted"])
        self.assertFalse(result["independent_validation_performed"])

    def test_missing_provenance_rejected(self):
        with self.assertRaises(ValueError):
            validate_study_registry([{"study_id": "missing"}])

    def test_duplicate_study_ids_rejected(self):
        duplicate = [dict(KINESIN1_STUDIES[0]), dict(KINESIN1_STUDIES[0])]
        with self.assertRaises(ValueError):
            validate_study_registry(duplicate)

    def test_missing_reuse_conditions_rejected(self):
        record = dict(KINESIN1_STUDIES[0])
        record["conditions_required_for_reuse"] = []
        with self.assertRaises(ValueError):
            validate_study_registry([record])


if __name__ == "__main__":
    unittest.main()
