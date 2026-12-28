"""Reproducible factorial scenario runner for DL1 software experiments.

Outputs are simulation proxies for software testing, not biological predictions.
"""
from __future__ import annotations

from itertools import product
import random
from typing import Any


def run_factorial_design(track: str, factors: dict[str, list[float]], *,
                         seeds: list[int], trials: int = 100) -> dict[str, Any]:
    if track not in {"locomotion", "attachment", "conformation"}:
        raise ValueError("unsupported DL1 track")
    if not factors or any(not isinstance(v, list) or not v for v in factors.values()):
        raise ValueError("each factor must have a non-empty list of settings")
    if not seeds or trials < 1:
        raise ValueError("seeds and positive trials are required")
    names = sorted(factors)
    settings = []
    for values in product(*(factors[n] for n in names)):
        parameters = dict(zip(names, values))
        replicate_metrics = []
        for seed in seeds:
            rng = random.Random(f"{seed}:{track}:{parameters}")
            if track == "locomotion":
                forward = float(parameters.get("p_forward", 0.5))
                backward = float(parameters.get("p_backward", 0.5))
                if not 0 <= forward <= 1 or not 0 <= backward <= 1:
                    raise ValueError("movement probabilities must be in [0, 1]")
                net = sum((1 if rng.random() < forward else 0) -
                          (1 if rng.random() < backward else 0) for _ in range(trials))
                metric = net / trials
            elif track == "attachment":
                probability = float(parameters.get("p_attach", 0.5))
                if not 0 <= probability <= 1:
                    raise ValueError("p_attach must be in [0, 1]")
                metric = sum(rng.random() < probability for _ in range(trials)) / trials
            else:
                stability = float(parameters.get("stability", 0.5))
                if not 0 <= stability <= 1:
                    raise ValueError("stability must be in [0, 1]")
                metric = sum(rng.random() < stability for _ in range(trials)) / trials
            replicate_metrics.append(float(metric))
        settings.append({"track": track, "parameters": parameters, "replicates": replicate_metrics,
                         "metrics": {"track_net_displacement_proxy":
                                     sum(replicate_metrics) / len(replicate_metrics)}})
    return {"track": track, "seeds": list(seeds), "trials": trials, "results": settings}
