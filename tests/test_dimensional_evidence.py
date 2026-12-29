import pytest
from lumencad.dimensional_evidence import solve_dimensional_evidence


def test_consistent_references_produce_candidate_scale_not_false_release():
    result = solve_dimensional_evidence([
        {"pixel_length": 100, "length_mm": 10, "axis": "x"},
        {"pixel_length": 200, "length_mm": 20, "axis": "y"},
    ])
    assert result["scale_mm_per_px"] == pytest.approx(0.1)
    assert result["status"] == "CANDIDATE_SCALE"
    assert result["release_gate"] == "BLOCKED"


def test_axis_disagreement_flags_perspective_or_nonuniform_scale():
    result = solve_dimensional_evidence([
        {"pixel_length": 100, "length_mm": 10, "axis": "x"},
        {"pixel_length": 100, "length_mm": 12, "axis": "y"},
    ])
    assert result["status"] == "REVIEW_REQUIRED"
    assert result["axis_anisotropy"] > 0.02


def test_outlier_detected_by_leave_one_out():
    result = solve_dimensional_evidence([
        {"pixel_length": 100, "length_mm": 10},
        {"pixel_length": 200, "length_mm": 20},
        {"pixel_length": 100, "length_mm": 14},
    ])
    assert result["status"] == "REVIEW_REQUIRED"
    assert result["leave_one_out_checks"]


def test_independent_verification_is_never_assumed():
    refs = [
        {"pixel_length": 100, "length_mm": 10, "independently_verified": True},
        {"pixel_length": 200, "length_mm": 20, "independently_verified": True},
    ]
    result = solve_dimensional_evidence(refs)
    assert result["status"] == "INDEPENDENTLY_VERIFIED_REFERENCES"
    assert result["release_gate"] == "METROLOGY_REVIEW_REQUIRED"


def test_rejects_single_or_invalid_reference():
    with pytest.raises(ValueError):
        solve_dimensional_evidence([{"pixel_length": 10, "length_mm": 1}])
    with pytest.raises(ValueError):
        solve_dimensional_evidence([
            {"pixel_length": 0, "length_mm": 1},
            {"pixel_length": 10, "length_mm": 1},
        ])
