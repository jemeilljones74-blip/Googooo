import json

import pytest
from lumencad.dna_launch_guardian import (
    Check, CheckState, evaluate_launch, standard_launch_checks,
)


def test_all_required_evidence_passes_release_gate():
    result = standard_launch_checks(
        build_ok=True, tests_ok=True, security_ok=True,
        deployment_live=True, public_route_ok=True,
        expected_content_ok=True, persistence_ok=True,
    )
    assert result.status == "VERIFIED"
    assert result.release_allowed is True
    assert result.checks_passed == 7


def test_one_failure_blocks_release():
    result = standard_launch_checks(
        build_ok=True, tests_ok=True, security_ok=False,
        deployment_live=True, public_route_ok=True,
        expected_content_ok=True, persistence_ok=True,
    )
    assert result.status == "BLOCKED_FAILURE"
    assert result.release_allowed is False
    assert result.failed_required == ("security",)


def test_missing_evidence_never_counts_as_success():
    result = standard_launch_checks(
        build_ok=True, tests_ok=True, security_ok=True,
        deployment_live=True, public_route_ok=True,
        expected_content_ok=True, persistence_ok=None,
    )
    assert result.status == "BLOCKED_INCOMPLETE"
    assert result.release_allowed is False
    assert result.unknown_required == ("persistent_data",)


def test_duplicate_names_rejected():
    with pytest.raises(ValueError, match="unique"):
        evaluate_launch([
            Check("health", CheckState.PASS, "HTTP 200"),
            Check("health", CheckState.PASS, "UI loaded"),
        ])


def test_empty_or_missing_evidence_rejected():
    with pytest.raises(ValueError):
        evaluate_launch([])
    with pytest.raises(ValueError, match="evidence"):
        evaluate_launch([Check("health", CheckState.PASS, "")])


def test_optional_failed_check_is_recorded_but_does_not_block():
    result = evaluate_launch([
        Check("public_route", CheckState.PASS, "Opened public URL"),
        Check("optional_analytics", CheckState.FAIL, "Analytics endpoint disabled", required=False),
    ])
    assert result.release_allowed is True
    assert result.checks_failed == 1


def test_audit_report_is_json_serializable_and_has_digest():
    result = evaluate_launch([Check("health", CheckState.PASS, "HTTP 200")])
    payload = result.to_dict()
    assert json.loads(json.dumps(payload))["status"] == "VERIFIED"
    assert len(payload["evidence_sha256"]) == 64
    assert payload["evidence"][0]["state"] == "PASS"


def test_evidence_digest_changes_when_evidence_changes():
    a = evaluate_launch([Check("health", CheckState.PASS, "HTTP 200")])
    b = evaluate_launch([Check("health", CheckState.PASS, "HTTP 204")])
    assert a.evidence_sha256 != b.evidence_sha256


def test_non_check_input_rejected():
    with pytest.raises(TypeError, match="Check"):
        evaluate_launch([{"name": "health"}])
