"""Reproducible Monte Carlo comparison for the abstract LUMEN-DL1 model.

Outputs descriptive statistics for the existing toy simulator. These are
dimensionless model outputs, not measured molecular quantities or predictions.
"""
from __future__ import annotations

import argparse
import json
import statistics
import random

from dl1_locomotion_sim import simulate, simulate_adaptive

MODES = (
    "self_translocation",
    "surface_walker",
    "protein_motor",
    "shape_coupled",
    "adaptive_toy",
)
METRICS = (
    "displacement",
    "velocity",
    "directionality",
    "detachments",
    "energy_units",
    "switches",
)


def run_study(replicates: int, steps: int, seed: int) -> dict:
    if replicates <= 0:
        raise ValueError("replicates must be positive")
    if steps <= 0:
        raise ValueError("steps must be positive")

    samples = {mode: {metric: [] for metric in METRICS} for mode in MODES}
    for replicate in range(replicates):
        run_seed = seed + replicate
        for mode in MODES:
            rng = random.Random(run_seed)
            if mode == "adaptive_toy":
                result = simulate_adaptive(steps, rng)
            else:
                result = simulate(mode, steps, rng)
            for metric in METRICS:
                samples[mode][metric].append(getattr(result, metric))

    summary = {}
    for mode in MODES:
        summary[mode] = {}
        for metric, values in samples[mode].items():
            summary[mode][metric] = {
                "mean": statistics.fmean(values),
                "stdev": statistics.stdev(values) if len(values) > 1 else 0.0,
                "min": min(values),
                "max": max(values),
            }

    return {
        "study": "LUMEN-DL1 illustrative Monte Carlo replicate study",\n        "parameter_sensitivity_analysis": False,\n        "transition_probabilities_varied": False,
        "seed": seed,
        "replicates": replicates,
        "steps_per_replicate": steps,
        "units": "dimensionless simulator units; not physical units",
        "interpretation": (
            "Exploratory model comparison only. Parameters are uncalibrated; "
            "results are not molecular dynamics, biochemical kinetics, "
            "experimental measurements, or biological predictions."
        ),
        "results": summary,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replicates", type=int, default=100)
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20261225)
    args = parser.parse_args()
    try:
        report = run_study(args.replicates, args.steps, args.seed)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
