"""Evidence-gated reconstruction planner for LUMEN CAD.

Selects the strongest available reconstruction path without inventing scale,
hidden geometry, or manufacturing readiness. This module plans and validates
evidence; it does not pretend a single photograph uniquely defines a solid.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class ReconstructionPlan:
    mode: str
    geometry_source: str
    scale_status: str
    hidden_geometry_status: str
    required_inputs: tuple[str, ...]
    validation_gates: tuple[str, ...]
    export_policy: str
    reasons: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        for key, value in result.items():
            if isinstance(value, tuple):
                result[key] = list(value)
        return result


def plan_reconstruction(
    *,
    image_count: int = 1,
    has_metric_reference: bool = False,
    reference_count: int = 0,
    has_camera_intrinsics: bool = False,
    has_depth_map: bool = False,
    has_scan: bool = False,
    scan_registered_to_cad: bool = False,
    has_external_measurements: bool = False,
    has_hidden_feature_evidence: bool = False,
    contour_review_passed: bool = False,
) -> dict[str, Any]:
    """Choose an evidence-appropriate workflow and state its missing gates.

    Priority: registered scan + independent metrology; multi-view capture;
    calibrated planar profile; otherwise single-image inference. A metric
    reference only establishes user-supplied scale, not instrument traceability.
    """
    integer_values = (image_count, reference_count)
    if any(isinstance(v, bool) or not isinstance(v, int) for v in integer_values):
        raise ValueError("image_count and reference_count must be integers")
    if image_count < 1 or image_count > 10000:
        raise ValueError("image_count must be between 1 and 10000")
    if reference_count < 0 or reference_count > 100:
        raise ValueError("reference_count must be between 0 and 100")
    if reference_count and not has_metric_reference:
        raise ValueError("reference_count requires has_metric_reference=True")

    reasons: list[str] = []
    required: list[str] = []
    gates = ["review_contours_and_feature_correspondence",
             "validate_mesh_topology_and_units",
             "retain_source_hash_and_reconstruction_manifest"]
    scale = "unknown"
    hidden = "not_observed"
    export = "preview_only"

    if has_scan and scan_registered_to_cad:
        mode, source = "registered_scan_validation", "registered_3d_scan"
        reasons.append("A registered scan is available for CAD-to-scan comparison.")
        if not has_external_measurements:
            required.append("independent_traceable_measurement_records")
        else:
            gates.append("evaluate_independent_measurements_with_uncertainty_guard_band")
        scale = "scan_coordinate_units_require_documented_metric_traceability"
        export = "engineering_review_package_only"
    elif image_count >= 3:
        mode, source = "multi_view_reconstruction", "multi_view_photographs"
        reasons.append("Three or more views support structure-from-motion reconstruction.")
        required.extend(["overlapping_views_with_parallax",
                         "camera_pose_and_feature_match_review"])
        if has_camera_intrinsics:
            reasons.append("Camera intrinsics are supplied for improved calibration.")
        else:
            required.append("camera_intrinsics_or_calibration_target")
        if has_metric_reference:
            scale = "user_supplied_metric_scale_pending_independent_verification"
            if reference_count < 2:
                required.append("second_independent_scale_reference")
        else:
            scale = "arbitrary_scale"
            required.append("measured_metric_scale_reference")
        hidden = "partially_observed_surfaces_only"
        if not has_hidden_feature_evidence:
            required.append("additional_views_or_scan_for_occluded_surfaces")
        export = "review_mesh_not_manufacturing_release"
    elif has_metric_reference:
        mode, source = "calibrated_planar_profile", "single_image_planar_contours"
        reasons.append("A measured reference can calibrate a planar surface only.")
        scale = "user_supplied_metric_scale_pending_independent_verification"
        if reference_count < 2:
            required.append("second_independent_scale_reference_for_consistency_check")
        if not contour_review_passed:
            required.append("human_review_of_outer_boundaries_holes_and_shadows")
        if not has_hidden_feature_evidence:
            required.append("orthographic_views_or_scan_for_thickness_and_hidden_features")
        gates.append("check_planarity_and_perspective_rectification")
        export = "dimensioned_2d_profile_and_user_depth_preview"
    else:
        mode, source = "single_image_inference", "single_image_contours_and_optional_ai_mesh"
        reasons.append("One uncalibrated view cannot uniquely determine scale or hidden surfaces.")
        required.extend(["measured_reference_length",
                         "additional_orthographic_views_or_3d_scan",
                         "human_review_of_contours"])
        if has_depth_map:
            reasons.append("A depth map is available, but metric scale still needs calibration.")
        scale = "unknown"
        hidden = "model_inferred_not_observed"
        export = "visual_preview_only_no_dimension_claims"

    if has_depth_map and scale == "unknown":
        required.append("metric_depth_calibration_or_measured_reference")
    if has_hidden_feature_evidence:
        hidden = "supported_by_supplied_evidence_pending_review"
    if has_external_measurements:
        gates.append("compare_critical_dimensions_against_external_measurements")
    gates.extend(["record_uncertainty_and_provenance",
                  "block_manufacturing_release_until_engineering_signoff"])

    return ReconstructionPlan(
        mode=mode,
        geometry_source=source,
        scale_status=scale,
        hidden_geometry_status=hidden,
        required_inputs=tuple(dict.fromkeys(required)),
        validation_gates=tuple(dict.fromkeys(gates)),
        export_policy=export,
        reasons=tuple(reasons),
    ).to_dict()
