"""DL1.16 evidence ledger with explicit provenance and validation gates.

The registry stores claims and source metadata; it does not validate the
scientific truth of a claim or convert model output into an observation.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

EVIDENCE_CLASSES = {
    "experimental_observation",
    "computational_result",
    "theoretical_claim",
    "review_summary",
}
VALIDATION_STATUSES = {"reported", "independently_reproduced", "unverified"}
REQUIRED = {
    "id", "claim", "evidence_class", "source_id", "observable",
    "conditions", "units", "method", "uncertainty", "limitations",
    "validation_status",
}


def validate_evidence_record(record: dict[str, Any]) -> list[str]:
    """Return all schema/provenance problems; an empty list means structurally valid."""
    errors: list[str] = []
    missing = REQUIRED - set(record)
    if missing:
        errors.append("missing required fields: " + ", ".join(sorted(missing)))
        return errors
    for field in ("id", "claim", "source_id", "observable", "method", "limitations"):
        if not isinstance(record[field], str) or not record[field].strip():
            errors.append(f"{field} must be a non-empty string")
    if record["evidence_class"] not in EVIDENCE_CLASSES:
        errors.append("unsupported evidence_class")
    if record["validation_status"] not in VALIDATION_STATUSES:
        errors.append("unsupported validation_status")
    if not isinstance(record["conditions"], dict):
        errors.append("conditions must be a dictionary")
    if not isinstance(record["uncertainty"], (str, dict, type(None))):
        errors.append("uncertainty must be text, a dictionary, or null")
    units = record["units"]
    if units is not None and (not isinstance(units, str) or not units.strip()):
        errors.append("units must be a non-empty string or null")

    measured_value = record.get("measured_value")
    if measured_value is not None:
        if isinstance(measured_value, bool) or not isinstance(measured_value, (int, float)):
            errors.append("measured_value must be numeric when supplied")
        if not units:
            errors.append("numeric measured_value requires explicit units")
        if not record["method"].strip():
            errors.append("numeric measured_value requires a method")
        if not record["conditions"]:
            errors.append("numeric measured_value requires conditions")
        if not record["source_id"].strip():
            errors.append("numeric measured_value requires a source identifier")
    if record["evidence_class"] == "experimental_observation":
        for field in ("source_id", "observable", "method", "units"):
            if not record[field]:
                errors.append(f"experimental_observation requires {field}")
        if not record["conditions"]:
            errors.append("experimental_observation requires conditions")
    if record["evidence_class"] == "computational_result" and not record["limitations"]:
        errors.append("computational_result requires explicit limitations")
    return errors


def register_evidence(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate and copy records; reject the entire batch if any record is invalid."""
    if not isinstance(records, list) or not records:
        raise ValueError("records must be a non-empty list")
    seen: set[str] = set()
    copied = deepcopy(records)
    problems: list[str] = []
    for index, record in enumerate(copied):
        if not isinstance(record, dict):
            problems.append(f"record {index}: must be a dictionary")
            continue
        problems.extend(f"record {index}: {problem}" for problem in validate_evidence_record(record))
        record_id = record.get("id")
        if isinstance(record_id, str):
            if record_id in seen:
                problems.append(f"record {index}: duplicate id {record_id}")
            seen.add(record_id)
    if problems:
        raise ValueError("; ".join(problems))
    return {
        "milestone": "DL1.16",
        "record_count": len(copied),
        "records": copied,
        "evidence_classes": sorted(EVIDENCE_CLASSES),
        "interpretation": (
            "Structural provenance checks only. A valid record is not proof "
            "that its claim is true, independently reproduced, or biologically valid."
        ),
    }
