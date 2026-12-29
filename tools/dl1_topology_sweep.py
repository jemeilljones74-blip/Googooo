"""DL1.28 topology-sensitivity sweep for paired adaptive-routing trials.

Runs DL1.27 seeded trials over a declared collection of synthetic graph
scenarios. It reports per-scenario and pooled descriptive metrics only.
"""
from __future__ import annotations

from statistics import mean
from typing import Any

from tools.dl1_repeated_trials import run_repeated_trials


def run_topology_sweep(scenarios: dict[str, dict[str, Any]], *,
                       seeds: list[int], schedule_ticks: int = 5,
                       obstacles_per_tick: int = 1,
                       max_ticks: int = 30) -> dict[str, Any]:
    if not isinstance(scenarios, dict) or not scenarios:
        raise ValueError("scenarios must be a non-empty mapping")
    results = []
    for name in sorted(scenarios):
        if not isinstance(name, str) or not name:
            raise ValueError("scenario names must be non-empty strings")
        scenario = scenarios[name]
        if not isinstance(scenario, dict) or set(scenario) != {"graph", "start", "goal"}:
            raise ValueError("each scenario requires graph, start, and goal")
        trial_result = run_repeated_trials(
            scenario["graph"], scenario["start"], scenario["goal"],
            seeds=seeds, ticks=schedule_ticks,
            obstacles_per_tick=obstacles_per_tick, max_ticks=max_ticks)
        results.append({
            "scenario": name,
            "node_count": len(scenario["graph"]),
            "edge_count": sum(len(v) for v in scenario["graph"].values()),
            "trial_count": trial_result["summary"]["trial_count"],
            "fixed_completion_rate": trial_result["summary"]["fixed_completion_rate"],
            "adaptive_completion_rate": trial_result["summary"]["adaptive_completion_rate"],
            "fixed_mean_ticks": trial_result["summary"]["fixed_mean_ticks"],
            "adaptive_mean_ticks": trial_result["summary"]["adaptive_mean_ticks"],
            "adaptive_mean_replans": trial_result["summary"]["adaptive_mean_replans"],
            "trials": trial_result["trials"],
        })
    total_trials = sum(item["trial_count"] for item in results)
    pooled_fixed = sum(item["fixed_completion_rate"] * item["trial_count"]
                       for item in results) / total_trials
    pooled_adaptive = sum(item["adaptive_completion_rate"] * item["trial_count"]
                          for item in results) / total_trials
    return {
        "milestone": "DL1.28",
        "scenario_count": len(results),
        "total_trial_count": total_trials,
        "scenarios": results,
        "pooled_completion_rates": {
            "fixed": pooled_fixed,
            "adaptive": pooled_adaptive,
            "adaptive_minus_fixed": pooled_adaptive - pooled_fixed,
        },
        "same_seed_set_per_scenario": True,
        "synthetic_only": True,
        "biological_validation": False,
        "interpretation": (
            "Pooled rates weight each trial equally. They depend on the declared "
            "topologies, seeds, obstacle rule, and tick limit; they are not a "
            "population estimate or proof of universal policy superiority."
        ),
    }
