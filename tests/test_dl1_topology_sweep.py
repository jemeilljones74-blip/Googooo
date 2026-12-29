"""DL1.28 topology-sensitivity sweep tests."""
import unittest

from tools.dl1_topology_sweep import run_topology_sweep


SCENARIOS = {
    "parallel_detour": {
        "graph": {"s": ["a", "b"], "a": ["s", "g"],
                  "b": ["s", "c"], "c": ["b", "g"], "g": ["a", "c"]},
        "start": "s", "goal": "g",
    },
    "single_corridor": {
        "graph": {"s": ["a"], "a": ["s", "b"],
                  "b": ["a", "g"], "g": ["b"]},
        "start": "s", "goal": "g",
    },
}


class TopologySweepTests(unittest.TestCase):
    def test_sweeps_all_declared_scenarios(self):
        result = run_topology_sweep(SCENARIOS, seeds=[2, 4], schedule_ticks=2)
        self.assertEqual(result["scenario_count"], 2)
        self.assertEqual({s["scenario"] for s in result["scenarios"]},
                         {"parallel_detour", "single_corridor"})

    def test_trial_count_and_pooled_rates_are_bounded(self):
        result = run_topology_sweep(SCENARIOS, seeds=[1, 3, 5], schedule_ticks=2)
        self.assertEqual(result["total_trial_count"], 6)
        rates = result["pooled_completion_rates"]
        self.assertGreaterEqual(rates["fixed"], 0)
        self.assertLessEqual(rates["fixed"], 1)
        self.assertGreaterEqual(rates["adaptive"], 0)
        self.assertLessEqual(rates["adaptive"], 1)

    def test_identical_seed_set_is_used_for_each_topology(self):
        result = run_topology_sweep(SCENARIOS, seeds=[10, 20], schedule_ticks=1)
        for scenario in result["scenarios"]:
            self.assertEqual({trial["seed"] for trial in scenario["trials"]},
                             {10, 20})

    def test_invalid_scenario_contract_rejected(self):
        with self.assertRaises(ValueError):
            run_topology_sweep({}, seeds=[1])
        with self.assertRaises(ValueError):
            run_topology_sweep({"bad": {"graph": {}}}, seeds=[1])


if __name__ == "__main__":
    unittest.main()
