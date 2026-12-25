"""DL1.33 repeatable parameter-grid experiment harness.

Runs independent seeded replicates of the DL1.32 CTMC motor model. This
module summarizes model outputs; it does not calibrate parameters or validate
the model against biological observations.
"""
from __future__ import annotations
import itertools
import math
from typing import Any
from tools.dl1_stochastic_motor import simulate_motor

_ALLOWED = {
    "duration_s", "initial_position_nm", "initially_attached", "step_nm",
    "forward_rate_s", "backward_rate_s", "attach_rate_s", "detach_rate_s",
    "atp_uM", "atp_km_uM", "load_pN", "kbt_pN_nm", "max_events",
}
_METRICS = ("net_displacement_nm", "final_position_nm", "forward_steps",
            "backward_steps", "event_count", "atp_used_model_count")

def _quantile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot summarize an empty sample")
    index = (len(ordered) - 1) * q
    low, high = math.floor(index), math.ceil(index)
    if low == high:
        return float(ordered[low])
    fraction = index - low
    return float(ordered[low] * (1 - fraction) + ordered[high] * fraction)

def _summary(values: list[float]) -> dict[str, float | int]:
    if not values:
        raise ValueError("cannot summarize an empty sample")
    return {
        "n": len(values),
        "mean": sum(values) / len(values),
        "median": _quantile(values, 0.5),
        "minimum": min(values),
        "maximum": max(values),
        "q05": _quantile(values, 0.05),
        "q95": _quantile(values, 0.95),
    }

def run_parameter_sweep(*, base_parameters: dict[str, Any],
                        parameter_grid: dict[str, list[Any]],
                        seeds: list[int]) -> dict[str, Any]:
    """Run a Cartesian parameter grid with the same declared seeds per cell."""
    if not isinstance(base_parameters, dict) or not isinstance(parameter_grid, dict):
        raise ValueError("base_parameters and parameter_grid must be mappings")
    if not isinstance(seeds, list) or not seeds:
        raise ValueError("seeds must be a non-empty list of integers")
    if any(isinstance(s, bool) or not isinstance(s, int) for s in seeds):
        raise ValueError("every seed must be an integer")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    unknown = (set(base_parameters) | set(parameter_grid)) - _ALLOWED
    if unknown:
        raise ValueError(f"unsupported parameter(s): {sorted(unknown)}")
    if not parameter_grid:
        raise ValueError("parameter_grid must contain at least one parameter")
    for name, values in parameter_grid.items():
        if not isinstance(values, list) or not values:
            raise ValueError(f"grid values for {name} must be a non-empty list")
    names = list(parameter_grid)
    cells = []
    for values in itertools.product(*(parameter_grid[name] for name in names)):
        parameters = dict(base_parameters)
        parameters.update(dict(zip(names, values)))
        trials = []
        for seed in seeds:
            result = simulate_motor(**parameters, seed=seed)
            trials.append({
                "seed": seed,
                **{metric: result[metric] for metric in _METRICS},
                "attached_at_end": result["attached_at_end"],
                "attachment_events": result["attachment_events"],
                "detachment_events": result["detachment_events"],
            })
        summaries = {
            metric: _summary([float(trial[metric]) for trial in trials])
            for metric in _METRICS
        }
        cells.append({
            "parameters": {name: parameters[name] for name in names},
            "trial_count": len(trials),
            "trials": trials,
            "summaries": summaries,
        })
    return {
        "milestone": "DL1.33",
        "model": "DL1.32 Gillespie CTMC",
        "grid_parameter_names": names,
        "seed_set": list(seeds),
        "cell_count": len(cells),
        "cells": cells,
        "interpretation": {
            "same_seed_set_per_cell": True,
            "summaries_are_descriptive": True,
            "parameter_calibration_performed": False,
            "biological_validation_performed": False,
        },
    }
