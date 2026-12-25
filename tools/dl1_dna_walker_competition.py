"""DL1.37 competing-pathway CTMC for a synthetic DNA walker.

A separate branching Gillespie-style model. It does not alter DL1.35's
serial CTMC. Rates are explicit illustrative inputs, not calibrated biology.
"""
from __future__ import annotations

import math
import random
from typing import Any

REACTIONS = (
    "initial_attachment",
    "off_pathway_attachment",
    "foothold_recognition_route_a",
    "foothold_recognition_route_b",
    "detachment",
    "strand_displacement_route_a",
    "strand_displacement_route_b",
    "release_route_a",
    "release_route_b",
    "reattachment_route_a",
    "reattachment_route_b",
    "off_pathway_detachment",
)

RATE_SOURCE_STATE = {
    "detached": (
        ("initial_attachment", "attached"),
        ("off_pathway_attachment", "off_pathway"),
    ),
    "attached": (
        ("foothold_recognition_route_a", "recognized_route_a"),
        ("foothold_recognition_route_b", "recognized_route_b"),
        ("detachment", "detached"),
    ),
    "recognized_route_a": (
        ("strand_displacement_route_a", "displaced_route_a"),
        ("detachment", "detached"),
    ),
    "recognized_route_b": (
        ("strand_displacement_route_b", "displaced_route_b"),
        ("detachment", "detached"),
    ),
    "displaced_route_a": (("release_route_a", "released_route_a"),),
    "displaced_route_b": (("release_route_b", "released_route_b"),),
    "released_route_a": (("reattachment_route_a", "attached"),),
    "released_route_b": (("reattachment_route_b", "attached"),),
    "off_pathway": (("off_pathway_detachment", "detached"),),
}


def simulate_competing_pathways(
    *,
    duration_s: float,
    rate_constants_s: dict[str, float],
    seed: int = 1,
    initial_position_steps: int = 0,
    route_a_step_length: int = 1,
    route_b_step_length: int = 2,
    max_events: int = 1_000_000,
) -> dict[str, Any]:
    """Simulate competing enabled hazards with an exact exponential race.

    At each state, all outgoing reaction hazards compete. The waiting time is
    exponential with rate equal to their sum; the selected reaction is sampled
    in proportion to its hazard. Route lengths are abstract bookkeeping inputs.
    """
    if isinstance(duration_s, bool) or not isinstance(duration_s, (int, float)) or not math.isfinite(duration_s) or duration_s < 0:
        raise ValueError("duration_s must be finite and non-negative")
    if not isinstance(rate_constants_s, dict) or set(rate_constants_s) != set(REACTIONS):
        raise ValueError(f"rate_constants_s must define exactly: {', '.join(REACTIONS)}")
    rates: dict[str, float] = {}
    for name, value in rate_constants_s.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError("reaction rates must be finite and non-negative")
        rates[name] = float(value)
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    if isinstance(initial_position_steps, bool) or not isinstance(initial_position_steps, int) or initial_position_steps < 0:
        raise ValueError("initial_position_steps must be a non-negative integer")
    for name, value in (("route_a_step_length", route_a_step_length), ("route_b_step_length", route_b_step_length)):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")
    if isinstance(max_events, bool) or not isinstance(max_events, int) or max_events <= 0:
        raise ValueError("max_events must be a positive integer")

    rng = random.Random(seed)
    state = "detached"
    time_s = 0.0
    position = initial_position_steps
    counts = {name: 0 for name in REACTIONS}
    route_counts = {"route_a": 0, "route_b": 0}
    event_log: list[dict[str, Any]] = []

    while time_s < duration_s:
        enabled = RATE_SOURCE_STATE[state]
        candidates = [(reaction, next_state, rates[reaction])
                      for reaction, next_state in enabled if rates[reaction] > 0]
        total_rate = sum(item[2] for item in candidates)
        if total_rate <= 0:
            time_s = float(duration_s)
            break

        wait = rng.expovariate(total_rate)
        if time_s + wait > duration_s:
            time_s = float(duration_s)
            break
        time_s += wait

        threshold = rng.random() * total_rate
        cumulative = 0.0
        selected = candidates[-1]
        for candidate in candidates:
            cumulative += candidate[2]
            if threshold < cumulative:
                selected = candidate
                break

        reaction, next_state, effective_rate = selected
        before = state
        state = next_state
        counts[reaction] += 1
        if reaction == "reattachment_route_a":
            position += route_a_step_length
            route_counts["route_a"] += 1
        elif reaction == "reattachment_route_b":
            position += route_b_step_length
            route_counts["route_b"] += 1

        event_log.append({
            "time_s": time_s,
            "state_before": before,
            "reaction": reaction,
            "state_after": state,
            "effective_rate_s": effective_rate,
            "total_competing_hazard_s": total_rate,
            "position_steps": position,
        })
        if len(event_log) >= max_events and time_s < duration_s:
            raise RuntimeError("max_events reached before duration; increase safety limit")

    return {
        "milestone": "DL1.37",
        "model": "branching_competing_hazards_ctmc",
        "duration_s": float(duration_s),
        "final_time_s": time_s,
        "final_state": state,
        "final_position_steps": position,
        "net_displacement_steps": position - initial_position_steps,
        "completed_cycles": counts["reattachment_route_a"] + counts["reattachment_route_b"],
        "transition_counts": counts,
        "route_counts": route_counts,
        "event_count": len(event_log),
        "events": event_log,
        "assumptions": {
            "outgoing_reaction_hazards_compete": True,
            "reaction_selection_proportional_to_hazard": True,
            "constant_rates_during_trial": True,
            "route_step_lengths_are_abstract_inputs": True,
            "off_pathway_binding_can_return_to_detached_state": True,
            "rates_calibrated_from_experiment": False,
            "wet_lab_data_used": False,
            "biological_validation": False,
            "kinesin_parameters_reused": False,
        },
    }
