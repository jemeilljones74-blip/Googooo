import pytest
from lumencad.engineering_release_gate import evaluate_engineering_release


def sample_manifest():
    return {
        "source_sha256": "a" * 64,
        "contour_count": 6,
        "calibration": {
            "status": "uncalibrated",
            "scale_is_independently_verified": False,
        },
        "calculation_feedback": {"extrusion_depth_is_measured": False},
        "independent_metrology_passed": False,
        "geometry_validation_passed": False,
        "limitations": ["Scale unresolved"],
    }


def test_un calibrated_sample_is_blocked_from_manufacturing():
    result = evaluate_engineering_release(sample_manifest())
    assert result.manufacturing_release_allowed is False
    assert result.status == "RESEARCH_OR_PROTOTYPE_ONLY"
    assert "REAL_WORLD_SCALE_NOT_CALIBRATED" in result.blockers
    assert "EXTRUSION_DEPTH_NOT_MEASURED" in result.blockers


def test_complete_independent_evidence_allows_gate():
    manifest = sample_manifest()
    manifest["calibration"] = {
        "status": "calibrated",
        "scale_is_independently_verified": True,
    }
    manifest["calculation_feedback"]["extrusion_depth_is_measured"] = True
    manifest["independent_metrology_passed"] = True
    manifest["geometry_validation_passed"] = True
    result = evaluate_engineering_release(manifest)
    assert result.manufacturing_release_allowed is True
    assert result.blockers == ()


def test_missing_provenance_and_geometry_are_blockers():
    manifest = sample_manifest()
    manifest["source_sha256"] = ""
    manifest["contour_count"] = 0
    result = evaluate_engineering_release(manifest)
    assert "SOURCE_PROVENANCE_MISSING" in result.blockers
    assert "NO_VALID_CONTOURS" in result.blockers


def test_invalid_manifest_type_rejected():
    with pytest.raises(TypeError):
        evaluate_engineering_release(None)
