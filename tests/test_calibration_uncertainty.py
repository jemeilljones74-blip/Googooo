import pytest

from lumencad.calibration_uncertainty import evaluate_tolerance, propagate_scale_uncertainty, propagate_dimension_uncertainty


def test_scale_uncertainty_propagates_independent_inputs():
    result = propagate_scale_uncertainty(10, 100, 0.1, 0.5)
    assert result["scale_mm_per_px"] == pytest.approx(0.1)
    assert result["expanded_uncertainty_mm_per_px"] > 0


def test_tolerance_guard_band_rejects_measurement_inside_nominal_limit_but_uncertain():
    result = evaluate_tolerance(10.08, 10, 0.1, 0.03)
    assert result["within_tolerance_with_guard_band"] is False


def test_invalid_uncertainty_rejected():
    with pytest.raises(ValueError):
        propagate_scale_uncertainty(10, 100, -0.1, 0.5)


def test_dimension_uncertainty_includes_target_pixel_span():
    scale = propagate_scale_uncertainty(10, 100, 0.1, 0.5)
    result = propagate_dimension_uncertainty(scale, 200, 0.5)
    assert result["expanded_dimension_uncertainty_mm"] > 0
