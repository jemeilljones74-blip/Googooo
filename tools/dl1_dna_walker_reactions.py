"""DL1.35 DNA-walker reaction and environment-response engine.

A minimal serial continuous-time Markov model for a synthetic DNA walker.
All reaction rates and environmental multipliers are explicit inputs. The
engine is a computational scaffold, not molecular dynamics, a biochemical
kinetic fit, autonomous learning, or biological validation.
"""
from __future__ import annotations

import math
import random
from typing import Any

REACTIONS = (
    "initial_attachment",
    "foothold_recognition",
    "strand_displacement",
    "release",
    "reattachment",
)
STATES = ("detached", "attached", "foothold_recognized", "displaced", "released")


def transition_probability(rate_s: float, interval_s: float) -> float:
    """Probability of >=1 event in an interval for a constant first-order rate."""
    for value in (rate_s, interval_s):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError("rate and interval must be finite numbers")
    if rate_s < 0 or interval_s < 0:
        raise ValueError("rate and interval must be non-negative")
    return -math.expm1(-rate_s * interval_s)


def _validate_schedule(schedule: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(schedule, list):
        raise ValueError("environment_schedule must be a list")
    normalized = []
    previous = -1.0
    for item in schedule:
        if not isinstance(item, dict):
            raise ValueError("each environment entry must be a mapping")
        time_s = item.get("time_s")
        label = item.get("label")
        multipliers = item.get("multipliers", {})
        if isinstance(time_s, bool) or not isinstance(time_s, (int, float)) or not math.isfinite(time_s) or time_s < 0:
            raise ValueError("environment time_s must be finite and non-negative")
        if time_s <= previous:
            raise ValueError("environment times must be strictly increasing")
        if not isinstance(label, str) or not label.strip():
            raise ValueError("environment label must be a non-empty string")
        if not isinstance(multipliers, dict) or set(multipliers) - set(REACTIONS):
            raise ValueError("environment multipliers contain unknown reaction names")
        clean = {}
        for reaction, multiplier in multipliers.items():
            if isinstance(multiplier, bool) or not isinstance(multiplier, (int, float)) or not math.isfinite(multiplier) or multiplier < 0:
                raise ValueError("environment multipliers must be finite and non-negative")
            clean[reaction] = float(multiplier)
        normalized.append({"time_s": float(time_s), "label": label, "multipliers": clean})
        previous = float(time_s)
    return normalized


def simulate_dna_walker(
    *,
    duration_s: float,
    rate_constants_s: dict[str, float],
    environment_schedule: list[dict[str, Any]] | None = None,
    initially_attached: bool = False,
    initial_position_steps: int = 0,
    seed: int = 1,
    max_events: int = 1_000_000,
) -> dict[str, Any]:
    """Simulate attachment -> recognition -> displacement -> release -> reattachment.

    The schedule is piecewise constant and externally prescribed. On reattachment,
    the walker advances one abstract track step. This is a declared bookkeeping
    convention, not a universal property of DNA walker designs.
    """
    if isinstance(duration_s, bool) or not isinstance(duration_s, (int, float)) or not math.isfinite(duration_s) or duration_s < 0:
        raise ValueError("duration_s must be finite and non-negative")
    if not isinstance(rate_constants_s, dict) or set(rate_constants_s) != set(REACTIONS):
        raise ValueError(f"rate_constants_s must define exactly: {', '.join(REACTIONS)}")
    rates = {}
    for reaction, rate in rate_constants_s.items():
        if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not math.isfinite(rate) or rate < 0:
            raise ValueError("reaction rates must be finite and non-negative")
        rates[reaction] = float(rate)
    if not isinstance(initially_attached, bool):
        raise ValueError("initially_attached must be boolean")
    if isinstance(initial_position_steps, bool) or not isinstance(initial_position_steps, int) or initial_position_steps < 0:
        raise ValueError("initial_position_steps must be a non-negative integer")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    if isinstance(max_events, bool) or not isinstance(max_events, int) or max_events <= 0:
        raise ValueError("max_events must be a positive integer")

    schedule = _validate_schedule(environment_schedule or [])
    rng = random.Random(seed)
    state = "attached" if initially_attached else "detached"
    position = initial_position_steps
    t = 0.0
    event_log: list[dict[str, Any]] = []
    counts = {reaction: 0 for reaction in REACTIONS}
    schedule_index = -1
    active_label = "baseline"
    active_multipliers: dict[str, float] = {}
    next_change = schedule[0]["time_s"] if schedule else math.inf

    while t < duration_s:
        while schedule_index + 1 < len(schedule) and schedule[schedule_index + 1]["time_s"] <= t:
            schedule_index += 1
            active = schedule[schedule_index]
            active_label = active["label"]
            active_multipliers = active["multipliers"]
            next_change = schedule[schedule_index + 1]["time_s"] if schedule_index + 1 < len(schedule) else math.inf

        if state == "detached":
            reaction = "initial_attachment" if sum(counts.values()) == 0 else "reattachment"
            # The first binding event uses the initial-attachment rate; subsequent
            # binding events use the reattachment rate.
            rate_key = reaction
            next_state = "attached"
        elif state == "attached":
            reaction, rate_key, next_state = "foothold_recognition", "foothold_recognition", "foothold_recognized"
        elif state == "foothold_recognized":
            reaction, rate_key, next_state = "strand_displacement", "strand_displacement", "displaced"
        elif state == "displaced":
            reaction, rate_key, next_state = "release", "release", "released"
        else:  # released
            reaction, rate_key, next_state = "reattachment", "reattachment", "attached"

        effective_rate = rates[rate_key] * active_multipliers.get(rate_key, 1.0)
        if effective_rate <= 0:
            if next_change == math.inf or next_change >= duration_s:
                t = duration_s
                break
            t = next_change
            continue

        event_time = t + rng.expovariate(effective_rate)
        if next_change < event_time and next_change < duration_s:
            t = next_change
            continue
        if event_time > duration_s:
            t = duration_s
            break

        t = event_time
        before = state
        state = next_state
        if reaction == "reattachment":
            position += 1
        counts[reaction] += 1
        event_log.append({
            "time_s": t,
            "reaction": reaction,
            "state_before": before,
            "state_after": state,
            "environment": active_label,
            "effective_rate_s": effective_rate,
            "position_steps": position,
        })
        if len(event_log) >= max_events and t < duration_s:
            raise RuntimeError("max_events reached before duration; increase safety limit")

    completed_cycles = counts["reattachment"]
    return {
        "milestone": "DL1.35",
        "model": "serial_piecewise_constant_ctmc",
        "duration_s": float(duration_s),
        "final_time_s": t,
        "final_state": state,
        "final_position_steps": position,
        "net_displacement_steps": position - initial_position_steps,
        "completed_cycles": completed_cycles,
        "transition_counts": counts,
        "event_count": len(event_log),
        "events": event_log,
        "environment_schedule": schedule,
        "assumptions": {
            "serial_single_transition_at_a_time": True,
            "piecewise_constant_externally_prescribed_environment": True,
            "reaction_rates_are_explicit_inputs": True,
            "reattachment_advances_one_abstract_track_step": True,
            "strand_displacement_is_a_lumped_transition": True,
            "molecular_dynamics": False,
            "parameter_calibration": False,
            "autonomous_learning": False,
            "biological_validation": False,
        },
    }
