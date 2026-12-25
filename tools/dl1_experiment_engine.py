"""DL1.10 reproducible toy experiment engine.

All parameters are dimensionless, user-specified software controls. This is not
molecular dynamics, quantum tunneling, biochemical kinetics, or a biological
prediction. The "barrier" family is a phenomenological threshold-crossing toy.
"""
from __future__ import annotations

from itertools import product
import math
import random
from typing import Any


TRACKS = ("attachment", "tunneling", "locomotion", "adaptation")


def _bounded(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, float(value)))


def run_experiment(track: str, parameters: dict[str, float], *,
                   seed: int, trials: int = 100) -> dict[str, Any]:
    """Run one repeatable experiment and return track-specific metrics."""
    if track not in TRACKS:
        raise ValueError(f"unsupported experiment track: {track}")
    if trials <= 0:
        raise ValueError("trials must be positive")
    rng = random.Random(seed)

    if track == "attachment":
        p_attach = _bounded(parameters.get("p_attach", 0.5))
        p_detach = _bounded(parameters.get("p_detach", 0.1))
        attached = False
        attached_ticks = attach_events = detach_events = 0
        for _ in range(trials):
            if attached and rng.random() < p_detach:
                attached = False
                detach_events += 1
            elif not attached and rng.random() < p_attach:
                attached = True
                attach_events += 1
            attached_ticks += int(attached)
        metrics = {
            "attachment_fraction": attached_ticks / trials,
            "attach_events": attach_events,
            "detach_events": detach_events,
        }

    elif track == "tunneling":
        barrier = float(parameters.get("barrier_index", 1.0))
        drive = float(parameters.get("drive_index", 0.5))
        slope = float(parameters.get("slope", 2.0))
        if slope <= 0:
            raise ValueError("slope must be positive")
        exponent = max(-60.0, min(60.0, -slope * (drive - barrier)))
        crossing_probability = 1.0 / (1.0 + math.exp(exponent))
        crossings = sum(rng.random() < crossing_probability for _ in range(trials))
        metrics = {
            "barrier_crossing_probability_proxy": crossing_probability,
            "crossings": crossings,
            "crossing_fraction": crossings / trials,
        }

    elif track == "locomotion":
        p_forward = _bounded(parameters.get("p_forward", 0.6))
        p_backward = _bounded(parameters.get("p_backward", 0.2))
        if p_forward + p_backward > 1.0:
            raise ValueError("p_forward + p_backward must not exceed 1")
        step_size = float(parameters.get("step_size", 1.0))
        if step_size <= 0:
            raise ValueError("step_size must be positive")
        forward = backward = pauses = 0
        for _ in range(trials):
            draw = rng.random()
            if draw < p_forward:
                forward += 1
            elif draw < p_forward + p_backward:
                backward += 1
            else:
                pauses += 1
        net = (forward - backward) * step_size
        metrics = {
            "forward_steps": forward,
            "backward_steps": backward,
            "pauses": pauses,
            "track_net_displacement_proxy": net,
            "directionality_proxy": abs(forward - backward) / max(1, forward + backward),
        }

    else:  # adaptation: prescribed response to a step change, not learning
        baseline = _bounded(parameters.get("baseline_forward_probability", 0.4))
        environment_delta = float(parameters.get("environment_delta", 0.2))
        response_gain = float(parameters.get("response_gain", 0.5))
        changed = _bounded(baseline + response_gain * environment_delta)
        before = after = 0
        split = trials // 2
        for index in range(trials):
            probability = baseline if index < split else changed
            if rng.random() < probability:
                if index < split:
                    before += 1
                else:
                    after += 1
        before_n = max(1, split)
        after_n = max(1, trials - split)
        metrics = {
            "pre_change_forward_fraction": before / before_n,
            "post_change_forward_fraction": after / after_n,
            "prescribed_probability_shift": changed - baseline,
            "adaptation_label": "fixed response rule; not autonomous learning",
        }

    return {
        "track": track,
        "seed": seed,
        "trials": trials,
        "parameters": dict(sorted(parameters.items())),
        "metrics": metrics,
        "model_scope": "dimensionless illustrative stochastic toy model; not biologically calibrated",
    }


def run_factorial_design(track: str, parameter_grid: dict[str, list[float]], *,
                         seeds: list[int], trials: int = 100) -> dict[str, Any]:
    """Run every parameter combination at every seed; preserve raw replicates."""
    if track not in TRACKS:
        raise ValueError(f"unsupported experiment track: {track}")
    if not parameter_grid or not seeds:
        raise ValueError("parameter_grid and seeds must both be non-empty")
    keys = sorted(parameter_grid)
    if any(not values for values in parameter_grid.values()):
        raise ValueError("parameter grid values must be non-empty")
    rows = []
    for values in product(*(parameter_grid[key] for key in keys)):
        parameters = dict(zip(keys, values))
        for seed in seeds:
            rows.append(run_experiment(track, parameters, seed=seed, trials=trials))
    return {
        "track": track,
        "design": {key: list(parameter_grid[key]) for key in keys},
        "seeds": list(seeds),
        "trials_per_replicate": trials,
        "replicate_count": len(rows),
        "results": rows,
        "interpretation": "Compare parameter settings within the same track and metric; do not rank unlike coordinate or mechanism outputs.",
    }
