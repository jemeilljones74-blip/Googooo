import pytest

from lumencad.metrology_verification import evaluate_independent_measurements


def _record(**updates):
    row = {
        "feature_id": "bore_diameter",
        "measured_mm": 10.02,
        "expanded_uncertainty_mm": 0.01,
        "tolerance_mm": 0.05,
        "instrument_id": "CAL-17",
        "calibration_certificate_id": "CERT-2026-17",
        "calibration_due": "2027-06-30",
        "measured_at": "2026-12-28",
        "measurement_id": "MEAS-001",
        "traceability_reference": "LAB-RECORD-17",
        "calibration_status": "valid",
    }
    row.update(updates)
    return row


def test_independent_measurement_passes_guard_banded_tolerance():
    result = evaluate_independent_measurements({"bore_diameter": 10.0}, [_record()])
    assert result["overall_status"] == "PASS_FOR_ENGINEERING_REVIEW"
    row = result["results"][0]
    assert row["deviation_mm"] == pytest.approx(0.02)
    assert row["guarded_deviation_mm"] == pytest.approx(0.03)
    assert row["decision"] == "PASS_FOR_REVIEW"
    assert result["manufacturing_release_authorized"] is False


def test_measurement_fails_when_uncertainty_crosses_tolerance():
    result = evaluate_independent_measurements(
        {"bore_diameter": 10.0},
        [_record(measured_mm=10.04, expanded_uncertainty_mm=0.02)],
    )
    assert result["overall_status"] == "OUT_OF_TOLERANCE"
    assert result["results"][0]["decision"] == "OUT_OF_TOLERANCE"


def test_expired_calibration_requires_evidence_review():
    result = evaluate_independent_measurements(
        {"bore_diameter": 10.0},
        [_record(calibration_due="2026-01-01")],
    )
    assert result["overall_status"] == "EVIDENCE_REVIEW_REQUIRED"
    assert result["results"][0]["calibration_evidence_status"] == "expired_on_measurement_date"


def test_unattested_calibration_is_not_passed_as_verified():
    result = evaluate_independent_measurements(
        {"bore_diameter": 10.0},
        [_record(calibration_status="unknown")],
    )
    assert result["results"][0]["decision"] == "EVIDENCE_REVIEW_REQUIRED"
    assert result["certificate_authentication"] == "not_performed"


def test_unknown_feature_and_duplicate_measurement_rejected():
    with pytest.raises(ValueError, match="unknown CAD feature"):
        evaluate_independent_measurements({"bore_diameter": 10}, [_record(feature_id="unknown")])
    with pytest.raises(ValueError, match="duplicate measurement_id"):
        evaluate_independent_measurements({"bore_diameter": 10}, [_record(), _record()])


@pytest.mark.parametrize("value", [0, -1, float("nan"), float("inf"), True])
def test_invalid_measurement_values_rejected(value):
    with pytest.raises(ValueError):
        evaluate_independent_measurements({"bore_diameter": 10}, [_record(measured_mm=value)])


def test_missing_traceability_fields_rejected():
    row = _record()
    del row["calibration_certificate_id"]
    with pytest.raises(ValueError, match="calibration_certificate_id"):
        evaluate_independent_measurements({"bore_diameter": 10}, [row])
