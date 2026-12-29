"""DL1.42 finite-exposure observation layer for the reduced DNA-walker CTMC."""
from __future__ import annotations
import math
import random
from typing import Any

CATEGORY_BY_STATE = {"S1": "FOOTHOLD_S1", "S2": "FOOTHOLD_S2", "S1_prime": "FOOTHOLD_S1_PRIME"}
HYBRID_CATEGORY_BY_PREFIX = {"B1_": "HYBRID_S1_2", "B2_": "HYBRID_S2_1PRIME"}
CATEGORIES = tuple(CATEGORY_BY_STATE.values()) + tuple(HYBRID_CATEGORY_BY_PREFIX.values())

def state_category(state: str) -> str:
    if state in CATEGORY_BY_STATE:
        return CATEGORY_BY_STATE[state]
    for prefix, category in HYBRID_CATEGORY_BY_PREFIX.items():
        if state.startswith(prefix):
            return category
    raise ValueError(f"unrecognized hidden state: {state}")

def observe_finite_exposure(*, initial_state: str, events: list[dict[str, Any]],
    duration_s: float, frame_interval_s: float, exposure_s: float,
    missing_probability: float = 0.0, confusion_probability: float = 0.0,
    seed: int = 1) -> dict[str, Any]:
    """Integrate categorical dwell time over non-overlapping finite exposure windows."""
    for name, value in (("duration_s", duration_s), ("frame_interval_s", frame_interval_s),
        ("exposure_s", exposure_s), ("missing_probability", missing_probability),
        ("confusion_probability", confusion_probability)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")
    if duration_s < 0 or frame_interval_s <= 0 or exposure_s <= 0 or exposure_s > frame_interval_s:
        raise ValueError("duration must be non-negative and exposure must be positive and no longer than frame interval")
    if not 0 <= missing_probability <= 1 or not 0 <= confusion_probability <= 1:
        raise ValueError("observation probabilities must be between zero and one")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    state_category(initial_state)
    timeline = []
    previous = -math.inf
    for event in events:
        if not isinstance(event, dict) or "time_s" not in event or "state_after" not in event:
            raise ValueError("each event must contain time_s and state_after")
        t = event["time_s"]
        if isinstance(t, bool) or not isinstance(t, (int, float)) or not math.isfinite(t):
            raise ValueError("event times must be finite numbers")
        if t < 0 or t > duration_s or t < previous:
            raise ValueError("events must be chronological and within duration")
        state_category(event["state_after"])
        timeline.append((float(t), event["state_after"]))
        previous = t
    rng = random.Random(seed)
    frames, frame_start, event_index, current_state = [], 0.0, 0, initial_state
    while frame_start < duration_s - 1e-12:
        frame_end = min(frame_start + exposure_s, duration_s)
        while event_index < len(timeline) and timeline[event_index][0] <= frame_start + 1e-12:
            current_state = timeline[event_index][1]
            event_index += 1
        cursor, local_state, local_index = frame_start, current_state, event_index
        occupancy = {category: 0.0 for category in CATEGORIES}
        while local_index < len(timeline) and timeline[local_index][0] < frame_end - 1e-12:
            event_time, next_state = timeline[local_index]
            if event_time > cursor:
                occupancy[state_category(local_state)] += event_time - cursor
            cursor, local_state = max(cursor, event_time), next_state
            local_index += 1
        if frame_end > cursor:
            occupancy[state_category(local_state)] += frame_end - cursor
        total = frame_end - frame_start
        fractions = {k: v / total for k, v in occupancy.items()}
        dominant = max(CATEGORIES, key=lambda k: (fractions[k], -CATEGORIES.index(k)))
        missing = rng.random() < missing_probability
        observed, confused = (None if missing else dominant), False
        if not missing and rng.random() < confusion_probability:
            choices = [c for c in CATEGORIES if c != dominant]
            observed, confused = choices[rng.randrange(len(choices))], True
        frames.append({"start_s": round(frame_start, 12), "end_s": round(frame_end, 12),
            "midpoint_s": round((frame_start + frame_end) / 2, 12), "exposure_s": round(total, 12),
            "occupancy_s": {k: round(v, 12) for k, v in occupancy.items()},
            "occupancy_fraction": {k: round(v, 12) for k, v in fractions.items()},
            "dominant_category": dominant, "observed_category": observed,
            "missing": missing, "categorical_confusion_applied": confused})
        while event_index < len(timeline) and timeline[event_index][0] < frame_end - 1e-12:
            current_state = timeline[event_index][1]
            event_index += 1
        frame_start += frame_interval_s
    return {"milestone": "DL1.42", "model": "finite_exposure_categorical_occupancy_proxy",
        "duration_s": float(duration_s), "frame_interval_s": float(frame_interval_s),
        "exposure_s": float(exposure_s), "initial_state": initial_state,
        "frame_count": len(frames), "frames": frames,
        "observation_limits": {"uses_hidden_state_occupancy": True, "uses_point_sample": False,
            "categorical_confusion_is_photon_noise": False, "models_photon_counts_or_fret_efficiency": False,
            "models_bleaching_or_detector_response": False, "raw_experimental_trajectory_fit": False}}
