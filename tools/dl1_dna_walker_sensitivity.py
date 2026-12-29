"""DL1.36 paired environmental sensitivity experiments for DNA walkers.

Runs one-reaction-at-a-time multiplier sweeps using the DL1.35 serial CTMC.
Identical seeds are reused across conditions for paired stochastic comparisons.
Outputs are descriptive simulation summaries, not experimental measurements.
"""
from __future__ import annotations

import math
from typing import Any

from tools.dl1_dna_walker_reactions import REACTIONS, simulate_dna_walker


METRICS = (
    "completed_cycles",
    "event_count",
    "final_position_steps",
    "initial_attachment",
    "foothold_recognition",
    "strand_displacement",
    "release",
    "reattachment",
)


def _percentile(values: list[float], percentile: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot summarize an empty sample")
    if len(ordered) == 1:
        return ordered[0]
    index = (len(ordered) - 1) * percentile
    lower = math.floor(index)
    upper = math.ceil(index)
    weight = index - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def run_sensitivity_sweep(
    *,
    duration_s: float,
    rate_constants_s: dict[str, float],
    reaction: str,
    multipliers: list[float],
    seeds: list[int],
    initially_attached: bool = False,
) -> dict[str, Any]:
    """Sweep one reaction multiplier with paired seeds and a required baseline.

    A multiplier of 1.0 is required as the baseline. Every condition uses the
    same seed list. Only the selected reaction's rate is multiplied; all other
    reaction rates and simulation settings remain fixed.
    """
    if reaction not in REACTIONS:
        raise ValueError(f"reaction must be one of: {', '.join(REACTIONS)}")
    if not isinstance(multipliers, list) or not multipliers:
        raise ValueError("multipliers must be a non-empty list")
    clean_multipliers = []
    for value in multipliers:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError("multipliers must be finite non-negative numbers")
        clean_multipliers.append(float(value))
    if len(set(clean_multipliers)) != len(clean_multipliers):
        raise ValueError("multipliers must be unique")
    if 1.0 not in clean_multipliers:
        raise ValueError("multipliers must include baseline 1.0")
    if not isinstance(seeds, list) or not seeds:
        raise ValueError("seeds must be a non-empty list")
    if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seeds):
        raise ValueError("seeds must be integers")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")

    condition_results = []
    raw_by_multiplier: dict[float, list[dict[str, Any]]] = {}
    for multiplier in clean_multipliers:
        schedule = [{
            "time_s": 0.0,
            "label": f"{reaction}_multiplier_{multiplier:g}",
            "multipliers": {reaction: multiplier},
        }]
        trials = []
        for seed in seeds:
            result = simulate_dna_walker(
                duration_s=duration_s,
                rate_constants_s=rate_constants_s,
                environment_schedule=schedule,
                initially_attached=initially_attached,
                seed=seed,
            )
            trials.append(result)
        raw_by_multiplier[multiplier] = trials

        metric_values: dict[str, list[float]] = {}
        for metric in METRICS:
            if metric in {"initial_attachment", "foothold_recognition", "strand_displacement", "release", "reattachment"}:
                values = [float(trial["transition_counts"][metric]) for trial in trials]
            else:
                values = [float(trial[metric]) for trial in trials]
            metric_values[metric] = values

        summaries = {}
        for metric, values in metric_values.items():
            summaries[metric] = {
                "n": len(values),
                "mean": sum(values) / len(values),
                "median": _percentile(values, 0.5),
                "p05": _percentile(values, 0.05),
                "p95": _percentile(values, 0.95),
                "minimum": min(values),
                "maximum": max(values),
            }
        condition_results.append({
            "multiplier": multiplier,
            "reaction": reaction,
            "trial_count": len(trials),
            "seed_set": list(seeds),
            "metrics": summaries,
        })

    baseline = raw_by_multiplier[1.0]
    paired_differences = []
    for multiplier in clean_multipliers:
        if multiplier == 1.0:
            continue
        trials = raw_by_multiplier[multiplier]
        paired = {}
        for metric in METRICS:
            def value(trial: dict[str, Any]) -> float:
                if metric in {"initial_attachment", "foothold_recognition", "strand_displacement", "release", "reattachment"}:
                    return float(trial["transition_counts"][metric])
                return float(trial[metric])
            diffs = [value(changed) - value(base) for changed, base in zip(trials, baseline)]
            paired[metric] = {
                "n": len(diffs),
                "mean_difference": sum(diffs) / len(diffs),
                "median_difference": _percentile(diffs, 0.5),
                "p05_difference": _percentile(diffs, 0.05),
                "p95_difference": _percentile(diffs, 0.95),
            }
        paired_differences.append({
            "multiplier": multiplier,
            "baseline_multiplier": 1.0,
            "reaction": reaction,
            "metrics": paired,
        })

    return {
        "milestone": "DL1.36",
        "method": "one_factor_at_a_time_paired_seed_sweep",
        "reaction": reaction,
        "duration_s": float(duration_s),
        "multipliers": clean_multipliers,
        "seeds": list(seeds),
        "trial_count_per_condition": len(seeds),
        "conditions": condition_results,
        "paired_differences_from_baseline": paired_differences,
        "assumptions": {
            "same_seed_set_across_conditions": True,
            "only_selected_reaction_multiplier_changes": True,
            "environment_constant_during_each_trial": True,
            "summary_statistics_are_descriptive": True,
            "percentiles_are_not_confidence_intervals": True,
            "rates_are_calibrated_from_experiment": False,
            "wet_lab_data_used": False,
            "biological_validation": False,
        },
    }
