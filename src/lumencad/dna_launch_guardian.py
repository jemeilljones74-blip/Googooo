"""DNA Launch Guardian: evidence-based release verification.

A deployment is not healthy merely because its process started. This module
turns observable runtime checks into an auditable release decision. It does
not execute arbitrary code or treat missing evidence as success.
"""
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
        """Return a stable JSON-compatible audit record."""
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
    """Fail closed: every required check must PASS to allow release."""
    rows = tuple(checks)
    if not rows:
        raise ValueError("At least one launch check is required")
    if any(not isinstance(c, Check) for c in rows):
        raise TypeError("Every item must be a Check")
    names = [c.name.strip() for c in rows]
    if any(not n for n in names):
        raise ValueError("Every check needs a name")
    if len(set(names)) != len(names):
        raise ValueError("Check names must be unique")
    for c in rows:
        if not isinstance(c.state, CheckState):
            raise ValueError(f"Invalid state for check {c.name}")
        if not c.evidence.strip():
            raise ValueError(f"Check {c.name} must include evidence or an explicit reason")
    failed = tuple(c.name for c in rows if c.required and c.state is CheckState.FAIL)
    unknown = tuple(c.name for c in rows if c.required and c.state is CheckState.UNKNOWN)
    passed = sum(c.state is CheckState.PASS for c in rows)
    failed_count = sum(c.state is CheckState.FAIL for c in rows)
    unknown_count = sum(c.state is CheckState.UNKNOWN for c in rows)
    allowed = not failed and not unknown
    status = "VERIFIED" if allowed else ("BLOCKED_FAILURE" if failed else "BLOCKED_INCOMPLETE")
    return LaunchDecision(
        status=status,
        release_allowed=allowed,
        checks_total=len(rows),
        checks_passed=passed,
        checks_failed=failed_count,
        checks_unknown=unknown_count,
        failed_required=failed,
        unknown_required=unknown,
        evidence=tuple({**asdict(c), "state": c.state.value} for c in rows),
        evaluated_at=datetime.now(timezone.utc).isoformat(),
        evidence_sha256=sha256(json.dumps(
            [{**asdict(c), "state": c.state.value} for c in rows],
            sort_keys=True, separators=(",", ":"),
        ).encode("utf-8")).hexdigest(),
    )


def standard_launch_checks(
    *,
    build_ok: bool | None,
    tests_ok: bool | None,
    security_ok: bool | None,
    deployment_live: bool | None,
    public_route_ok: bool | None,
    expected_content_ok: bool | None,
    persistence_ok: bool | None,
) -> LaunchDecision:
    """Evaluate standard app launch evidence; None means not verified."""
    values = {
        "build": build_ok,
        "automated_tests": tests_ok,
        "security": security_ok,
        "deployment_live": deployment_live,
        "public_route": public_route_ok,
        "expected_application_content": expected_content_ok,
        "persistent_data": persistence_ok,
    }
    checks = []
    for name, value in values.items():
        state = CheckState.UNKNOWN if value is None else (
            CheckState.PASS if value else CheckState.FAIL
        )
        evidence = (
            "No verifiable result supplied"
            if value is None else
            ("Observed successful check" if value else "Observed unsuccessful check")
        )
        checks.append(Check(name, state, evidence, required=True))
    return evaluate_launch(checks)


def cad_manufacturing_checks(metadata: dict) -> LaunchDecision:
    """Gate CAD manufacturing release using explicit pipeline evidence.

    The input is a pipeline manifest/calculation-feedback mapping. Missing,
    unresolved, or user-entered-only dimensions remain UNKNOWN and block release.
    """
    if not isinstance(metadata, dict):
        raise TypeError("CAD metadata must be a dictionary")
    calibration = metadata.get("calibration") or {}
    feedback = metadata.get("calculation_feedback") or {}
    processing = metadata.get("processing") or {}
    contours = metadata.get("contours_review") or {}
    geometry = metadata.get("geometry_validation") or {}

    def observed_bool(value):
        return value if isinstance(value, bool) else None

    scale_verified = observed_bool(calibration.get("scale_is_independently_verified"))
    depth_measured = observed_bool(feedback.get("extrusion_depth_is_measured"))
    contour_reviewed = observed_bool(contours.get("approved"))
    geometry_valid = observed_bool(geometry.get("valid"))
    reference_count = calibration.get("reference_count")
    if not isinstance(reference_count, int) or isinstance(reference_count, bool):
        reference_count = None
    checks = [
        Check("real_world_scale", CheckState.PASS if scale_verified else CheckState.UNKNOWN,
              "Independent scale verification required; calibration status: "
              + str(calibration.get("status", "missing")), category="metrology"),
        Check("measured_extrusion_depth", CheckState.PASS if depth_measured else CheckState.UNKNOWN,
              "Extrusion depth must be measured, not merely user-selected", category="metrology"),
        Check("reference_evidence", CheckState.PASS if reference_count and reference_count >= 2
              and scale_verified else CheckState.UNKNOWN,
              f"Independent reference count: {reference_count}", category="metrology"),
        Check("contour_review", CheckState.PASS if contour_reviewed else CheckState.UNKNOWN,
              "Contour approval evidence: " + str(contours.get("approved", "not supplied")),
              category="geometry"),
        Check("geometry_validation", CheckState.PASS if geometry_valid else CheckState.UNKNOWN,
              "Geometry validation evidence: " + str(geometry.get("valid", "not supplied")),
              category="geometry"),
    ]
    return evaluate_launch(checks)
