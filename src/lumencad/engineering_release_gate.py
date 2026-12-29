"""Manufacturing release gate for image-derived CAD pipeline manifests.

A successful contour extraction is not proof of calibrated dimensions.
This gate evaluates evidence explicitly and never infers missing measurements.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EngineeringReleaseDecision:
    status: str
    manufacturing_release_allowed: bool
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]


def evaluate_engineering_release(manifest: dict) -> EngineeringReleaseDecision:
    if not isinstance(manifest, dict):
        raise TypeError("manifest must be a dictionary")
    calibration = manifest.get("calibration") or {}
    feedback = manifest.get("calculation_feedback") or {}
    blockers: list[str] = []
    warnings: list[str] = []

    if calibration.get("status") != "calibrated":
        blockers.append("REAL_WORLD_SCALE_NOT_CALIBRATED")
    if calibration.get("scale_is_independently_verified") is not True:
        blockers.append("SCALE_NOT_INDEPENDENTLY_VERIFIED")
    if feedback.get("extrusion_depth_is_measured") is not True:
        blockers.append("EXTRUSION_DEPTH_NOT_MEASURED")
    if manifest.get("independent_metrology_passed") is not True:
        blockers.append("INDEPENDENT_METROLOGY_NOT_PASSED")
    if manifest.get("geometry_validation_passed") is not True:
        blockers.append("GEOMETRY_VALIDATION_NOT_PASSED")
    if not manifest.get("source_sha256"):
        blockers.append("SOURCE_PROVENANCE_MISSING")
    if manifest.get("contour_count", 0) <= 0:
        blockers.append("NO_VALID_CONTOURS")

    limitations = manifest.get("limitations") or []
    if limitations:
        warnings.extend(str(item) for item in limitations)
    allowed = not blockers
    return EngineeringReleaseDecision(
        status="MANUFACTURING_RELEASE_VERIFIED" if allowed else "RESEARCH_OR_PROTOTYPE_ONLY",
        manufacturing_release_allowed=allowed,
        blockers=tuple(blockers),
        warnings=tuple(warnings),
    )
