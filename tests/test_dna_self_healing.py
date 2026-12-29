from hashlib import sha256

import pytest
from lumencad.dna_self_healing import (
    ArtifactRecord, DriftRecord, IntegrityState, digest_bytes,
    inspect_integrity, prepare_recovery_plan, verify_recovery,
)


def record(path, payload, trusted=True):
    return ArtifactRecord(path, sha256(payload).hexdigest(), trusted)


def test_intact_artifact_matches_trusted_baseline():
    baseline = [record("app/main.py", b"trusted")]
    result = inspect_integrity(baseline, {"app/main.py": b"trusted"})
    assert result[0].state is IntegrityState.MATCH


def test_modified_artifact_is_detected_without_overwriting_it():
    baseline = [record("app/main.py", b"trusted")]
    observed = {"app/main.py": b"changed"}
    result = inspect_integrity(baseline, observed)
    assert result[0].state is IntegrityState.DRIFT
    assert observed["app/main.py"] == b"changed"


def test_missing_artifact_is_detected():
    result = inspect_integrity([record("app/main.py", b"x")], {})
    assert result[0].state is IntegrityState.MISSING


def test_untrusted_baseline_cannot_authorize_restore():
    baseline = [record("app/main.py", b"x", trusted=False)]
    finding = inspect_integrity(baseline, {"app/main.py": b"changed"})
    plan = prepare_recovery_plan(finding)
    assert plan.status == "BLOCKED_UNTRUSTED_BASELINE"
    assert plan.actions[0]["action"] == "QUARANTINE_AND_REVIEW"


def test_drift_produces_approval_gated_plan_not_repair():
    baseline = [record("app/main.py", b"trusted")]
    finding = inspect_integrity(baseline, {"app/main.py": b"changed"})
    plan = prepare_recovery_plan(finding)
    assert plan.status == "AWAITING_APPROVAL"
    assert plan.approval_required is True
    assert plan.actions[0]["action"] == "RESTORE_FROM_TRUSTED_BASELINE"


def test_recovery_verification_checks_exact_restored_bytes():
    baseline = [record("app/main.py", b"trusted")]
    result = verify_recovery(baseline, {"app/main.py": b"trusted"})
    assert result[0].state is IntegrityState.MATCH
    bad = verify_recovery(baseline, {"app/main.py": b"not trusted"})
    assert bad[0].state is IntegrityState.DRIFT


def test_rejects_path_traversal_duplicate_paths_and_empty_baseline():
    with pytest.raises(ValueError):
        inspect_integrity([], {})
    with pytest.raises(ValueError, match="safe"):
        inspect_integrity([record("../secrets", b"x")], {})
    item = record("same", b"x")
    with pytest.raises(ValueError, match="unique"):
        inspect_integrity([item, item], {})


def test_rejects_non_bytes_payload():
    with pytest.raises(TypeError):
        digest_bytes("not bytes")


def test_rejects_duplicate_findings():
    finding = DriftRecord("a", IntegrityState.DRIFT, "x", "y")
    with pytest.raises(ValueError, match="unique"):
        prepare_recovery_plan([finding, finding])
