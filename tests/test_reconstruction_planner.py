import pytest

from lumencad.reconstruction_planner import plan_reconstruction


def test_single_unscaled_photo_is_preview_only_and_requests_missing_evidence():
    result = plan_reconstruction(image_count=1)
    assert result["mode"] == "single_image_inference"
    assert result["scale_status"] == "unknown"
    assert result["hidden_geometry_status"] == "model_inferred_not_observed"
    assert result["export_policy"] == "visual_preview_only_no_dimension_claims"
    assert "measured_reference_length" in result["required_inputs"]


def test_calibrated_single_image_only_claims_planar_scale():
    result = plan_reconstruction(
        has_metric_reference=True, reference_count=2, contour_review_passed=True
    )
    assert result["mode"] == "calibrated_planar_profile"
    assert result["scale_status"].startswith("user_supplied")
    assert "orthographic_views_or_scan_for_thickness_and_hidden_features" in result["required_inputs"]


def test_multiview_selects_photogrammetry_and_requires_scale():
    result = plan_reconstruction(image_count=5, has_camera_intrinsics=True)
    assert result["mode"] == "multi_view_reconstruction"
    assert result["scale_status"] == "arbitrary_scale"
    assert "measured_metric_scale_reference" in result["required_inputs"]


def test_multiview_metric_scale_is_not_called_independently_verified():
    result = plan_reconstruction(image_count=4, has_metric_reference=True, reference_count=2)
    assert result["scale_status"].startswith("user_supplied")
    assert "independent" in result["scale_status"]


def test_registered_scan_routes_to_independent_metrology():
    result = plan_reconstruction(
        has_scan=True, scan_registered_to_cad=True, has_external_measurements=True
    )
    assert result["mode"] == "registered_scan_validation"
    assert "evaluate_independent_measurements_with_uncertainty_guard_band" in result["validation_gates"]


def test_invalid_reference_configuration_rejected():
    with pytest.raises(ValueError):
        plan_reconstruction(reference_count=2, has_metric_reference=False)


def test_manufacturing_release_is_always_gated():
    for result in (
        plan_reconstruction(),
        plan_reconstruction(image_count=4),
        plan_reconstruction(has_scan=True, scan_registered_to_cad=True),
    ):
        assert "block_manufacturing_release_until_engineering_signoff" in result["validation_gates"]
