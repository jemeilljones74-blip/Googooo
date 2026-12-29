"""DL1.20 abstract state-transition simulator.

All rates are dimensionless per-tick probabilities. This is a software
architecture model with synthetic inputs, not molecular dynamics or a
biological prediction.
"""
from __future__ import annotations

import random
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class SimulationConfig:
    ticks: int = 100
    seed: int = 1
    initial_attachment_probability: float = 0.8
    attach_probability: float = 0.25
    detach_probability: float = 0.05
    step_probability: float = 0.6
    adaptation_threshold: float = 0.5
    adaptation_step_probability: float = 0.3


def _probability(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
        raise ValueError(f"{name} must be a probability in [0, 1]")


def validate_config(config: SimulationConfig) -> None:
    if not isinstance(config.ticks, int) or isinstance(config.ticks, bool) or config.ticks < 1:
        raise ValueError("ticks must be a positive integer")
    if not isinstance(config.seed, int) or isinstance(config.seed, bool):
        raise ValueError("seed must be an integer")
    for name in ("initial_attachment_probability", "attach_probability",
                 "detach_probability", "step_probability",
                 "adaptation_threshold", "adaptation_step_probability"):
        _probability(name, getattr(config, name))


def simulate(config: SimulationConfig = SimulationConfig(),
             conditions: list[float] | None = None) -> dict[str, Any]:
    """Run an abstract attached/detached walker with condition-responsive policy."""
    validate_config(config)
    if conditions is None:
        conditions = [0.0] * config.ticks
    if len(conditions) != config.ticks:
        raise ValueError("conditions length must equal ticks")
    for value in conditions:
        _probability("condition", value)

    rng = random.Random(config.seed)
    attached = rng.random() < config.initial_attachment_probability
    position = 0
    attach_events = detach_events = step_events = adaptation_events = 0
    trace = []

    for tick, condition in enumerate(conditions):
        adapted = condition >= config.adaptation_threshold
        step_probability = (config.adaptation_step_probability if adapted
                            else config.step_probability)
        if adapted:
            adaptation_events += 1

        if attached:
            if rng.random() < config.detach_probability:
                attached = False
                detach_events += 1
            elif rng.random() < step_probability:
                position += 1
                step_events += 1
        elif rng.random() < config.attach_probability:
            attached = True
            attach_events += 1

        trace.append({"tick": tick, "attached": attached, "position": position,
                      "condition": condition, "adapted_policy": adapted})

    return {
        "model": "DL1.20_abstract_state_transition",
        "synthetic": True,
        "biological_prediction": False,
        "config": asdict(config),
        "summary": {
            "ticks": config.ticks, "final_position_steps": position,
            "attached_at_end": attached, "attach_events": attach_events,
            "detach_events": detach_events, "step_events": step_events,
            "adaptation_policy_ticks": adaptation_events,
        },
        "trace": trace,
        "interpretation": (
            "Dimensionless state-transition output only; not a molecular distance, "
            "speed, energy measurement, biological mechanism, or experimental result."
        ),
    }
