"""DAE-03 deterministic evidence correlation.

This module creates review recommendations from normalized observations.
It does not deploy policy, execute response actions, or claim calibrated probabilities.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping, Any


@dataclass(frozen=True)
class RecognitionDecision:
    subject_ref: str
    signal_type: str
    independent_groups: int
    evidence_score: float
    recommendation: str
    event_ids: tuple[str, ...]


def _validate_event(event: Mapping[str, Any]) -> None:
    required = {
        "event_id", "sensor_id", "independence_group", "subject_ref",
        "signal_type", "observed_at", "received_at",
        "evidence_strength", "provenance_confidence",
    }
    if not isinstance(event, Mapping) or set(event) != required:
        raise ValueError("invalid observation envelope")
    for key in ("event_id", "sensor_id", "independence_group", "subject_ref", "signal_type"):
        value = event[key]
        if not isinstance(value, str) or not value or len(value) > 256:
            raise ValueError(f"invalid {key}")
    for key in ("observed_at", "received_at"):
        if type(event[key]) is not int or event[key] < 0:
            raise ValueError(f"invalid {key}")
    for key in ("evidence_strength", "provenance_confidence"):
        value = event[key]
        if type(value) not in (int, float) or not 0.0 <= value <= 1.0:
            raise ValueError(f"invalid {key}")


def evaluate_window(
    observations: Iterable[Mapping[str, Any]],
    *,
    now: int,
    freshness_seconds: int = 300,
    minimum_independent_groups: int = 2,
    review_threshold: float = 0.70,
) -> RecognitionDecision:
    """Correlate fresh observations; return observe or human_review only.

    A source group contributes at most once. This is a transparent heuristic,
    not a probability and not authorization for automated containment.
    """
    if type(now) is not int or now < 0:
        raise ValueError("invalid current time")
    if type(freshness_seconds) is not int or freshness_seconds < 1:
        raise ValueError("invalid freshness window")
    if type(minimum_independent_groups) is not int or minimum_independent_groups < 1:
        raise ValueError("invalid quorum")
    if type(review_threshold) not in (int, float) or not 0.0 <= review_threshold <= 1.0:
        raise ValueError("invalid review threshold")

    unique: dict[str, Mapping[str, Any]] = {}
    for event in observations:
        _validate_event(event)
        event_id = event["event_id"]
        if event_id in unique:
            continue
        unique[event_id] = event

    fresh = [
        event for event in unique.values()
        if event["observed_at"] <= now
        and now - event["observed_at"] <= freshness_seconds
        and event["received_at"] <= now
    ]
    if not fresh:
        return RecognitionDecision("", "", 0, 0.0, "observe", ())

    subjects = {(e["subject_ref"], e["signal_type"]) for e in fresh}
    if len(subjects) != 1:
        raise ValueError("evaluate_window accepts one subject and signal type")
    subject_ref, signal_type = next(iter(subjects))

    # One contribution per independence group prevents duplicate sensors or
    # correlated upstreams from inflating the quorum.
    groups: dict[str, Mapping[str, Any]] = {}
    for event in fresh:
        group = event["independence_group"]
        current = groups.get(group)
        quality = event["evidence_strength"] * event["provenance_confidence"]
        if current is None or quality > current["evidence_strength"] * current["provenance_confidence"]:
            groups[group] = event

    count = len(groups)
    if count == 0:
        score = 0.0
    else:
        average_quality = sum(
            e["evidence_strength"] * e["provenance_confidence"] for e in groups.values()
        ) / count
        corroboration = min(1.0, count / minimum_independent_groups)
        score = round(0.70 * average_quality + 0.30 * corroboration, 6)

    recommendation = (
        "human_review"
        if count >= minimum_independent_groups and score >= review_threshold
        else "observe"
    )
    return RecognitionDecision(
        subject_ref=subject_ref,
        signal_type=signal_type,
        independent_groups=count,
        evidence_score=score,
        recommendation=recommendation,
        event_ids=tuple(sorted(e["event_id"] for e in fresh)),
    )
