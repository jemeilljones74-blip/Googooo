"""Independent metrology comparison for LUMEN CAD dimensional inspection.

This module compares CAD nominal dimensions with externally measured values.
Instrument and certificate details are user-supplied evidence; the software
checks completeness and arithmetic, but does not authenticate certificates or
certify a measuring instrument.
"""
from __future__ import annotations

from datetime import date, datetime
import math
from typing import Mapping, Sequence


_REQUIRED_TEXT = (
    "feature_id", "instrument_id", "calibration_certificate_id",
    "measurement_id", "traceability_reference",
)


def _finite_positive(value: object, name: str, *, allow_zero: bool = False) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be numeric")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be numeric")
    if not math.isfinite(number) or (number < 0 if allow_zero else number <= 0):
        qualifier = "non-negative" if allow_zero else "positive"
        raise ValueError(f"{name} must be finite and {qualifier}")
    return number


def evaluate_independent_measurements(
    cad_dimensions: Mapping[str, float],
    measurements: Sequence[Mapping[str, object]],
) -> dict:
    """Compare externally measured feature dimensions with CAD nominal values.

    Each measurement requires feature_id, measured_mm, expanded_uncertainty_mm,
    tolerance_mm, instrument_id, calibration_certificate_id, calibration_due,
    measured_at, measurement_id, traceability_reference, and calibration_status.
    calibration_status must be the explicit user-supplied value "valid".
    """
    if not isinstance(cad_dimensions, Mapping) or not cad_dimensions:
        raise ValueError("cad_dimensions must be a non-empty feature-to-mm mapping")
    nominal = {}
    for feature, value in cad_dimensions.items():
        if not isinstance(feature, str) or not feature.strip():
            raise ValueError("CAD feature identifiers must be non-empty strings")
        nominal[feature] = _finite_positive(value, f"CAD nominal for {feature}")
    if not isinstance(measurements, (list, tuple)) or not measurements or len(measurements) > 10000:
        raise ValueError("Provide between 1 and 10000 independent measurements")

    results = []
    seen_ids = set()
    for index, item in enumerate(measurements):
        if not isinstance(item, Mapping):
            raise ValueError(f"measurement {index} must be an object")
        missing = [key for key in (*_REQUIRED_TEXT, "calibration_due", "measured_at", "calibration_status")
                   if not isinstance(item.get(key), str) or not item[key].strip()]
        if missing:
            raise ValueError(f"measurement {index} missing required fields: {', '.join(missing)}")
        measurement_id = item["measurement_id"].strip()
        if measurement_id in seen_ids:
            raise ValueError(f"duplicate measurement_id: {measurement_id}")
        seen_ids.add(measurement_id)
        feature = item["feature_id"].strip()
        if feature not in nominal:
            raise ValueError(f"measurement references unknown CAD feature: {feature}")
        try:
            measured_date = date.fromisoformat(item["measured_at"][:10])
            due_date = date.fromisoformat(item["calibration_due"][:10])
        except ValueError:
            raise ValueError(f"measurement {index} dates must use ISO YYYY-MM-DD format")
        if due_date < measured_date:
            calibration_state = "expired_on_measurement_date"
        elif item["calibration_status"].strip().lower() != "valid":
            calibration_state = "instrument_calibration_not_confirmed"
        else:
            calibration_state = "user_attested_calibration_current"
        measured = _finite_positive(item.get("measured_mm"), "measured_mm")
        uncertainty = _finite_positive(item.get("expanded_uncertainty_mm"), "expanded_uncertainty_mm", allow_zero=True)
        tolerance = _finite_positive(item.get("tolerance_mm"), "tolerance_mm", allow_zero=True)
        deviation = measured - nominal[feature]
        guarded_deviation = abs(deviation) + uncertainty
        within = guarded_deviation <= tolerance
        evidence_complete = calibration_state == "user_attested_calibration_current"
        results.append({
            "measurement_id": measurement_id,
            "feature_id": feature,
            "unit": "mm",
            "cad_nominal_mm": nominal[feature],
            "measured_mm": measured,
            "deviation_mm": deviation,
            "absolute_deviation_mm": abs(deviation),
            "expanded_uncertainty_mm": uncertainty,
            "tolerance_mm": tolerance,
            "guarded_deviation_mm": guarded_deviation,
            "within_tolerance_with_guard_band": within,
            "instrument_id": item["instrument_id"].strip(),
            "calibration_certificate_id": item["calibration_certificate_id"].strip(),
            "calibration_due": due_date.isoformat(),
            "measured_at": measured_date.isoformat(),
            "traceability_reference": item["traceability_reference"].strip(),
            "calibration_evidence_status": calibration_state,
            "evidence_complete_for_review": evidence_complete,
            "decision": "PASS_FOR_REVIEW" if within and evidence_complete else (
                "OUT_OF_TOLERANCE" if not within else "EVIDENCE_REVIEW_REQUIRED"
            ),
        })

    failed = sum(row["decision"] == "OUT_OF_TOLERANCE" for row in results)
    evidence_gaps = sum(not row["evidence_complete_for_review"] for row in results)
    return {
        "schema": "LUMEN-CAD-independent-metrology-v1",
        "unit": "mm",
        "measurement_count": len(results),
        "pass_for_review_count": sum(row["decision"] == "PASS_FOR_REVIEW" for row in results),
        "out_of_tolerance_count": failed,
        "evidence_review_required_count": evidence_gaps,
        "overall_status": "OUT_OF_TOLERANCE" if failed else (
            "EVIDENCE_REVIEW_REQUIRED" if evidence_gaps else "PASS_FOR_ENGINEERING_REVIEW"
        ),
        "independent_measurement_source": "user_supplied_external_metrology_records",
        "certificate_authentication": "not_performed",
        "instrument_calibration_authentication": "not_performed",
        "manufacturing_release_authorized": False,
        "decision_rule": "abs(measured_mm - cad_nominal_mm) + expanded_uncertainty_mm <= tolerance_mm",
        "results": results,
        "limitations": [
            "The software does not authenticate instrument identities or calibration certificates.",
            "Calibration status is user-attested and requires documentary review.",
            "Measurement uncertainty must be supplied by the measurement process.",
            "A passing comparison is evidence for engineering review, not automatic manufacturing release.",
        ],
    }
