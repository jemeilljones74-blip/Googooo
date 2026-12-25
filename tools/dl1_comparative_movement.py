"""DL1.12 paired comparison of prescribed locomotion strategies.

This is a dimensionless stochastic toy model. Strategies are fixed rules, not
molecular mechanisms, autonomous learning, or biological predictions.
"""
from __future__ import annotations

import random
from typing import Any

STRATEGIES = ("baseline", "attachment_gated", "environment_responsive")


def _probability(value: float, name: str) -> float:
    value = float(value)
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be between 0 and 1")
    return value


def run_comparative_movement(
    *, seeds: list[int], trials: int = 100,
    p_forward: float = 0.55, p_backward: float = 0.15,
    p_attach: float = 0.7, environment_delta: float = 0.15,
    response_gain: float = 0.5, step_size: float = 1.0,
) -> dict[str, Any]:
    """Run three prescribed strategies under paired seeds and shared controls.

    Each strategy consumes two random draws per tick in the same order, so
    replicate rows share seed-level random streams. Attachment gating allows a
    forward step only while attached; environment response applies a fixed
    probability shift after the midpoint.
    """
    if not seeds:
        raise ValueError("at least one seed is required")
    if trials <= 0:
        raise ValueError("trials must be positive")
    p_forward = _probability(p_forward, "p_forward")
    p_backward = _probability(p_backward, "p_backward")
    p_attach = _probability(p_attach, "p_attach")
    if p_forward + p_backward > 1.0:
        raise ValueError("p_forward + p_backward must not exceed 1")
    response_gain = float(response_gain)
    environment_delta = float(environment_delta)
    step_size = float(step_size)
    if not 0.0 <= response_gain <= 1.0:
        raise ValueError("response_gain must be between 0 and 1")
    if step_size <= 0:
        raise ValueError("step_size must be positive")

    rows = []
    for seed in seeds:
        for strategy in STRATEGIES:
            rng = random.Random(seed)
            attached = False
            forward = backward = pauses = attached_ticks = 0
            for tick in range(trials):
                move_draw = rng.random()
                attach_draw = rng.random()
                attached = attach_draw < p_attach
                attached_ticks += int(attached)
                current_forward = p_forward
                if strategy == "attachment_gated" and not attached:
                    current_forward = 0.0
                elif strategy == "environment_responsive" and tick >= trials // 2:
                    current_forward = _probability(
                        p_forward + response_gain * environment_delta,
                        "environment-adjusted forward probability",
                    )
                current_forward = min(current_forward, 1.0 - p_backward)
                if move_draw < current_forward:
                    forward += 1
                elif move_draw < current_forward + p_backward:
                    backward += 1
                else:
                    pauses += 1
            rows.append({
                "strategy": strategy,
                "seed": seed,
                "trials": trials,
                "metrics": {
                    "forward_steps": forward,
                    "backward_steps": backward,
                    "pauses": pauses,
                    "net_displacement_proxy": (forward - backward) * step_size,
                    "attachment_occupancy": attached_ticks / trials,
                },
                "rule": {
                    "baseline": "fixed forward/backward probabilities",
                    "attachment_gated": "forward probability is zero while detached",
                    "environment_responsive": "fixed probability shift after midpoint; not learning",
                }[strategy],
            })
    return {
        "model": "paired-seed comparative locomotion toy model",
        "strategies": list(STRATEGIES),
        "seeds": list(seeds),
        "trials_per_replicate": trials,
        "replicate_count": len(rows),
        "controls": {
            "p_forward": p_forward, "p_backward": p_backward,
            "p_attach": p_attach, "environment_delta": environment_delta,
            "response_gain": response_gain, "step_size": step_size,
        },
        "results": rows,
        "interpretation": (
            "Compare strategies on the same metric and seed. Rules are prescribed "
            "software abstractions; outputs are dimensionless proxies, not biological evidence."
        ),
    }


def paired_differences(result: dict[str, Any], metric: str,
                       reference: str = "baseline") -> dict[str, Any]:
    """Return per-seed metric differences versus a named reference strategy."""
    rows = result.get("results")
    if not isinstance(rows, list) or not rows:
        raise ValueError("result must contain non-empty results")
    by_key = {}
    for row in rows:
        key = (row.get("strategy"), row.get("seed"))
        value = row.get("metrics", {}).get(metric)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"metric {metric!r} must be numeric")
        if key in by_key:
            raise ValueError("duplicate strategy/seed replicate")
        by_key[key] = float(value)
    seeds = result.get("seeds", [])
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    output = []
    for strategy in result.get("strategies", []):
        if strategy == reference:
            continue
        for seed in seeds:
            ref_key, test_key = (reference, seed), (strategy, seed)
            if ref_key not in by_key or test_key not in by_key:
                raise ValueError("every strategy must have a matching replicate for each seed")
            output.append({
                "strategy": strategy,
                "reference": reference,
                "seed": seed,
                "metric": metric,
                "difference": by_key[test_key] - by_key[ref_key],
            })
    return {"metric": metric, "reference": reference, "paired_differences": output}
