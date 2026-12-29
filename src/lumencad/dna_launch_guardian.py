"""DNA Launch Guardian: evidence-based deployment and CAD release decisions."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
from hashlib import sha256
import json
from typing import Iterable


class CheckState(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Check:
    name: str
    state: CheckState
    evidence: str
    required: bool = True
    category: str = "runtime"


@dataclass(frozen=True)
class LaunchDecision:
    status: str
    release_allowed: bool
    checks_total: int
    checks_passed: int
    checks_failed: int
    checks_unknown: int
    failed_required: tuple[str, ...]
    unknown_required: tuple[str, ...]
    evidence: tuple[dict, ...]
    evaluated_at: str
    evidence_sha256: str

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "release_allowed": self.release_allowed,
            "checks_total": self.checks_total,
            "checks_passed": self.checks_passed,
            "checks_failed": self.checks_failed,
            "checks_unknown": self.checks_unknown,
            "failed_required": list(self.failed_required),
            "unknown_required": list(self.unknown_required),
            "evidence": list(self.evidence),
            "evaluated_at": self.evaluated_at,
            "evidence_sha256": self.evidence_sha256,
        }


def evaluate_launch(checks: Iterable[Check]) -> LaunchDecision:
    rows = tuple(checks)
    if not rows:
        raise ValueError("At least one launch check is required")
    if any(not isinstance(item, Check) for item in rows):
        raise TypeError("Every item must be a Check")
    names = [item.name.strip() for item in rows]
    if any(not name for name in names) or len(set(names)) != len(names):
        raise ValueError("Check names must be non-empty and unique")
    for item in rows:
        if not isinstance(item.state, CheckState):
            raise ValueError(f"Invalid state for check {item.name}")
        if not isinstance(item.evidence, str) or not item.evidence.strip():
            raise ValueError(f"Check {item.name} must include evidence or an explicit reason")
    failed = tuple(item.name for item in rows if item.required and item.state is CheckState.FAIL)
    unknown = tuple(item.name for item in rows if item.required and item.state is CheckState.UNKNOWN)
    passed = sum(item.state is CheckState.PASS for item in rows)
    failed_count = sum(item.state is CheckState.FAIL for item in rows)
    unknown_count = sum(item.state is CheckState.UNKNOWN for item in rows)
    allowed = not failed and not unknown
    status = "VERIFIED" if allowed else ("BLOCKED_FAILURE" if failed else "BLOCKED_INCOMPLETE")
    evidence_rows = [{**asdict(item), "state": item.state.value} for item in rows]
    digest = sha256(json.dumps(evidence_rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return LaunchDecision(
        status, allowed, len(rows), passed, failed_count, unknown_count,
        failed, unknown, tuple(evidence_rows), datetime.now(timezone.utc).isoformat(), digest,
    )


def standard_launch_checks(*, build_ok: bool | None, tests_ok: bool | None,
                           security_ok: bool | None, deployment_live: bool | None,
                           public_route_ok: bool | None, expected_content_ok: bool | None,
                           persistence_ok: bool | None) -> LaunchDecision:
    values = {
        "build": build_ok, "automated_tests": tests_ok, "security": security_ok,
        "deployment_live": deployment_live, "public_route": public_route_ok,
        "expected_application_content": expected_content_ok, "persistent_data": persistence_ok,
    }
    checks = []
    for name, value in values.items():
        state = CheckState.UNKNOWN if value is None else (CheckState.PASS if value else CheckState.FAIL)
        evidence = "No verifiable result supplied" if value is None else (
            "Observed successful check" if value else "Observed unsuccessful check"
        )
        checks.append(Check(name, state, evidence))
    return evaluate_launch(checks)


def cad_manufacturing_checks(metadata: dict) -> LaunchDecision:
    """Require independent metrology and reviewed geometry; reject explicit failures."""
    if not isinstance(metadata, dict):
        raise TypeError("CAD metadata must be a dictionary")
    calibration = metadata.get("calibration")
    feedback = metadata.get("calculation_feedback")
    contours = metadata.get("contours_review")
    geometry = metadata.get("geometry_validation")
    calibration = calibration if isinstance(calibration, dict) else {}
    feedback = feedback if isinstance(feedback, dict) else {}
    contours = contours if isinstance(contours, dict) else {}
    geometry = geometry if isinstance(geometry, dict) else {}

    def state_for(value: object) -> CheckState:
        if value is True:
            return CheckState.PASS
        if value is False:
            return CheckState.FAIL
        return CheckState.UNKNOWN

    scale_state = state_for(calibration.get("scale_is_independently_verified"))
    depth_state = state_for(feedback.get("extrusion_depth_is_measured"))
    contour_state = state_for(contours.get("approved"))
    geometry_state = state_for(geometry.get("valid"))
    reference_count = calibration.get("reference_count")
    if isinstance(reference_count, bool) or not isinstance(reference_count, int) or reference_count < 0:
        reference_state = CheckState.UNKNOWN
    elif reference_count < 2:
        reference_state = CheckState.FAIL
    elif scale_state is CheckState.PASS:
        reference_state = CheckState.PASS
    elif scale_state is CheckState.FAIL:
        reference_state = CheckState.FAIL
    else:
        reference_state = CheckState.UNKNOWN

    checks = [
        Check("real_world_scale", scale_state,
              f"Independent scale verification: {calibration.get('status', 'not supplied')} / {calibration.get('scale_is_independently_verified', 'missing')}",
              category="metrology"),
        Check("measured_extrusion_depth", depth_state,
              f"Measured-depth evidence: {feedback.get('extrusion_depth_is_measured', 'missing')}; user-selected depth is not measurement",
              category="metrology"),
        Check("reference_evidence", reference_state,
              f"Independent reference count: {reference_count!r}; minimum required: 2",
              category="metrology"),
        Check("contour_review", contour_state,
              f"Contour approval evidence: {contours.get('approved', 'missing')}",
              category="geometry"),
        Check("geometry_validation", geometry_state,
              f"Geometry validation evidence: {geometry.get('valid', 'missing')}",
              category="geometry"),
    ]
    return evaluate_launch(checks)
