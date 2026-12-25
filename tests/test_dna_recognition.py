import pytest

from lumencad.dna_recognition import evaluate_window


def event(event_id, sensor, group, strength=0.9, provenance=0.9, observed=990):
    return {
        "event_id": event_id,
        "sensor_id": sensor,
        "independence_group": group,
        "subject_ref": "service:login",
        "signal_type": "authentication_burst",
        "observed_at": observed,
        "received_at": 995,
        "evidence_strength": strength,
        "provenance_confidence": provenance,
    }


def test_single_source_only_observes():
    decision = evaluate_window([event("e1", "s1", "upstream-a")], now=1000)
    assert decision.independent_groups == 1
    assert decision.recommendation == "observe"


def test_duplicate_event_does_not_inflate_quorum():
    item = event("same", "s1", "upstream-a")
    decision = evaluate_window([item, item], now=1000)
    assert decision.independent_groups == 1
    assert decision.recommendation == "observe"


def test_correlated_sensors_count_as_one_group():
    events = [
        event("e1", "s1", "shared-upstream"),
        event("e2", "s2", "shared-upstream"),
        event("e3", "s3", "shared-upstream"),
    ]
    decision = evaluate_window(events, now=1000)
    assert decision.independent_groups == 1
    assert decision.recommendation == "observe"


def test_independent_high_quality_sources_request_review_only():
    events = [
        event("e1", "s1", "upstream-a"),
        event("e2", "s2", "upstream-b"),
    ]
    decision = evaluate_window(events, now=1000)
    assert decision.independent_groups == 2
    assert decision.recommendation == "human_review"


def test_stale_observations_are_ignored():
    decision = evaluate_window([event("e1", "s1", "upstream-a", observed=600)], now=1000)
    assert decision.independent_groups == 0
    assert decision.recommendation == "observe"


def test_invalid_confidence_rejected():
    item = event("e1", "s1", "upstream-a", strength=1.5)
    with pytest.raises(ValueError):
        evaluate_window([item], now=1000)


def test_mixed_subjects_rejected():
    first = event("e1", "s1", "upstream-a")
    second = event("e2", "s2", "upstream-b")
    second["subject_ref"] = "service:payments"
    with pytest.raises(ValueError):
        evaluate_window([first, second], now=1000)
