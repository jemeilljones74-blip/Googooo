"""Tests for semantic isolation in the legacy DL1 compatibility adapter."""
import unittest

from tools.dl1_locomotion_sim import Result
from tools.dl1_legacy_adapter import adapt_legacy_result, adapt_legacy_results


def result(mode, displacement=12.0):
    return Result(mode, 10, displacement, displacement / 10, 0.5,
                  6, 2, 1, 8.0, 2 if mode == "adaptive_toy" else 0)


class LegacyAdapterTests(unittest.TestCase):
    def test_modes_receive_distinct_semantic_labels(self):
        modes = {
            "self_translocation": "polymer_displacement_proxy",
            "surface_walker": "walker_track_displacement_proxy",
            "protein_motor": "motor_track_displacement_proxy",
            "shape_coupled": "shape_coupled_displacement_proxy",
            "adaptive_toy": "mixed_adaptive_displacement_proxy",
        }
        for mode, semantic in modes.items():
            with self.subTest(mode=mode):
                self.assertEqual(adapt_legacy_result(result(mode)).semantic, semantic)

    def test_adaptive_aggregate_has_no_mode_specific_displacement_proxy(self):
        adapted = adapt_legacy_result(result("adaptive_toy"))
        self.assertIsNone(adapted.coordinate_specific_displacement)
        self.assertFalse(adapted.comparable_with_other_modes)

    def test_single_mechanism_value_is_preserved_but_not_cross_mode_comparable(self):
        adapted = adapt_legacy_result(result("protein_motor", 4.5))
        self.assertEqual(adapted.legacy_displacement, 4.5)
        self.assertEqual(adapted.coordinate_specific_displacement, 4.5)
        self.assertFalse(adapted.comparable_with_other_modes)
        self.assertIn("not DNA translation", adapted.interpretation)

    def test_unknown_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            adapt_legacy_result(result("unknown"))

    def test_batch_adapter_does_not_rank_or_reorder(self):
        items = [result("protein_motor"), result("surface_walker")]
        adapted = adapt_legacy_results(items)
        self.assertEqual([item.mode for item in adapted],
                         ["protein_motor", "surface_walker"])


if __name__ == "__main__":
    unittest.main()
