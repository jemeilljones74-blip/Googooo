"""DL1.39 reduced cartwheeling-walker CTMC and categorical FRET observation layer.

This is a deliberately reduced, explicit-state research model. It represents
two reversible branch-migration ladders between three terminal foothold states.
It is inspired by the published state-count/measurement scheme, but is NOT a
sequence-resolved reproduction of the paper's full kinetic model.
All rates are supplied by the caller; no defaults imply biological calibration.
"""
from __future__ import annotations

import math
import random
from typing import Any

RATE_NAMES = (
    "initiate_1", "abort_1", "migrate_forward_1", "migrate_reverse_1",
    "complete_1", "reverse_complete_1",
    "initiate_2", "abort_2", "migrate_forward_2", "migrate_reverse_2",
    "complete_2", "reverse_complete_2",
)


def build_state_network(branch_length: int) -> dict[str, tuple[tuple[str, str], ...]]:
    """Build a reduced 2(b+1)+3-state network with reversible branch ladders."""
    if isinstance(branch_length, bool) or not isinstance(branch_length, int) or branch_length < 1:
        raise ValueError("branch_length must be a positive integer")
    states: dict[str, list[tuple[str, str]]] = {
        "S1": [("initiate_1", "B1_0")],
        "S2": [("initiate_2", "B2_0")],
        "S1_prime": [],
    }
    for path in (1, 2):
        for beta in range(branch_length + 1):
            states[f"B{path}_{beta}"] = []
        for beta in range(branch_length + 1):
            current = f"B{path}_{beta}"
            if beta > 0:
                states[current].append(("migrate_reverse_" + str(path), f"B{path}_{beta-1}"))
            if beta < branch_length:
                states[current].append(("migrate_forward_" + str(path), f"B{path}_{beta+1}"))
    states["B1_0"].append(("abort_1", "S1"))
    states[f"B1_{branch_length}"].append(("complete_1", "S2"))
    states["S2"].append(("reverse_complete_1", f"B1_{branch_length}"))
    states["B2_0"].append(("abort_2", "S2"))
    states[f"B2_{branch_length}"].append(("complete_2", "S1_prime"))
    states["S1_prime"].append(("reverse_complete_2", f"B2_{branch_length}"))
    return {state: tuple(edges) for state, edges in states.items()}


def _hybrid_path(state: str) -> str | None:
    """Return the hybrid configuration represented by a branch ladder."""
    if state.startswith("B1_"):
        return "S1+2"
    if state.startswith("B2_"):
        return "S2+1_prime"
    return None


def _validate_rates(rate_constants_s: dict[str, float]) -> dict[str, float]:
    if not isinstance(rate_constants_s, dict) or set(rate_constants_s) != set(RATE_NAMES):
        raise ValueError("rate_constants_s must define exactly: " + ", ".join(RATE_NAMES))
    rates: dict[str, float] = {}
    for name, value in rate_constants_s.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError("all rates must be finite, non-negative numbers")
        rates[name] = float(value)
    return rates


def simulate_cartwheeling_reduced(
    *,
    duration_s: float,
    rate_constants_s: dict[str, float],
    branch_length: int = 13,
    frame_interval_s: float = 0.016,
    seed: int = 1,
    initial_state: str = "S1",
    max_events: int = 1_000_000,
) -> dict[str, Any]:
    """Simulate hidden CTMC events and sample categorical FRET observations.

    Categories are qualitative labels, not numeric FRET ratios. The two branch
    ladders remain distinct: B1 -> S1+2 and B2 -> S2+1_prime. Terminal states
    are separately labelled. A completed step is a crossing between hybrid
    configurations through S2, not merely a visit to S2.
    Sampling is right-continuous at event times (an event at t is visible at t).
    """
    for name, value in (("duration_s", duration_s), ("frame_interval_s", frame_interval_s)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be finite")
    if duration_s < 0 or frame_interval_s <= 0:
        raise ValueError("duration_s must be non-negative and frame_interval_s positive")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    if isinstance(max_events, bool) or not isinstance(max_events, int) or max_events <= 0:
        raise ValueError("max_events must be a positive integer")

    network = build_state_network(branch_length)
    rates = _validate_rates(rate_constants_s)
    if initial_state not in network:
        raise ValueError("initial_state is not in the generated state network")

    def observe(state: str) -> str:
        categories = {
            "S1": "FOOTHOLD_S1",
            "S2": "FOOTHOLD_S2",
            "S1_prime": "FOOTHOLD_S1_PRIME",
        }
        if state in categories:
            return categories[state]
        path = _hybrid_path(state)
        if path == "S1+2":
            return "HYBRID_S1_2"
        if path == "S2+1_prime":
            return "HYBRID_S2_1PRIME"
        raise ValueError(f"unrecognized hidden state: {state}")

    rng = random.Random(seed)
    state = initial_state
    time_s = 0.0
    events: list[dict[str, Any]] = []
    step_events: list[dict[str, Any]] = []
    pending_hybrid_path: str | None = None
    frames: list[dict[str, Any]] = []
    frame_index = 0
    next_frame = 0.0

    while next_frame <= duration_s + 1e-12:
        while time_s <= next_frame + 1e-12:
            enabled = [(reaction, target, rates[reaction])
                       for reaction, target in network[state] if rates[reaction] > 0]
            total = sum(item[2] for item in enabled)
            if total <= 0:
                time_s = math.inf
                break
            wait = rng.expovariate(total)
            event_time = time_s + wait
            if event_time > next_frame + 1e-12:
                # Exponential waiting times are memoryless: advance to the
                # observation boundary before drawing the next residual wait.
                time_s = next_frame
                break
            threshold = rng.random() * total
            cumulative = 0.0
            selected = enabled[-1]
            for item in enabled:
                cumulative += item[2]
                if threshold < cumulative:
                    selected = item
                    break
            before = state
            reaction, state, rate = selected
            time_s = event_time
            before_path = _hybrid_path(before)
            after_path = _hybrid_path(state)
            if state == "S2" and before_path is not None:
                pending_hybrid_path = before_path
            elif before == "S2" and after_path is not None:
                if pending_hybrid_path is not None and pending_hybrid_path != after_path:
                    step_events.append({
                        "time_s": time_s,
                        "from_hybrid": pending_hybrid_path,
                        "to_hybrid": after_path,
                        "via_state": "S2",
                        "transition_reaction": reaction,
                    })
                pending_hybrid_path = None
            events.append({
                "time_s": time_s, "state_before": before, "reaction": reaction,
                "state_after": state, "reaction_rate_s": rate,
                "total_hazard_s": total,
                "completed_step_count": len(step_events),
            })
            if len(events) >= max_events and time_s < duration_s:
                raise RuntimeError("max_events reached before duration; increase safety limit")
        frames.append({
            "time_s": round(next_frame, 12),
            "hidden_state": state,
            "fret_category": observe(state),
            "completed_step_count": len(step_events),
        })
        frame_index += 1
        next_frame = frame_index * frame_interval_s

    return {
        "milestone": "DL1.41",
        "model": "reduced_cartwheeling_branch_migration_ctmc",
        "branch_length": branch_length,
        "state_count": len(network),
        "expected_state_count": 2 * (branch_length + 1) + 3,
        "duration_s": float(duration_s),
        "initial_state": initial_state,
        "final_state": state,
        "event_count": len(events),
        "events": events,
        "completed_step_count": len(step_events),
        "step_events": step_events,
        "observation_model": {
            "type": "categorical_fret_proxy",
            "mapping": {
                "S1": "FOOTHOLD_S1",
                "S2": "FOOTHOLD_S2",
                "S1_prime": "FOOTHOLD_S1_PRIME",
                "B1_states": "HYBRID_S1_2",
                "B2_states": "HYBRID_S2_1PRIME",
            },
            "step_definition": "crossing from one hybrid ladder to the other via S2",
            "frame_interval_s": float(frame_interval_s),
            "numeric_fret_efficiencies_generated": False,
            "instrument_noise_or_photophysics_modeled": False,
        },
        "frames": frames,
        "assumptions": {
            "constant_hazards": True,
            "branch_migration_is_reversible_on_each_ladder": True,
            "hybrid_ladders_are_observed_separately": True,
            "completed_steps_require_hybrid_to_hybrid_crossing": True,
            "three_terminal_states_and_two_ladders_are_reduced_abstraction": True,
            "sequence_specific_rates": False,
            "experimental_rate_calibration": False,
            "raw_experimental_trajectories_used": False,
            "biological_validation": False,
        },
    }
