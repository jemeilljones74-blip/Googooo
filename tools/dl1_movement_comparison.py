"""DL1.18 typed comparison rules for molecular movement evidence.

This module compares records only when their observable definitions, units,
measurement basis, and comparability group match. It does not infer mechanism
equivalence or rank unlike molecular systems.
"""
from __future__ import annotations

from typing import Any

REQUIRED = (
    "record_id", "system_class", "moving_object", "track_or_substrate",
    "attachment_mechanism", "release_trigger", "energy_source",
    "directionality_source", "observable", "value", "unit", "conditions",
    "method", "source", "comparability_group",
)


def validate_record(record: dict[str, Any]) -> list[str]:
    """Return missing/invalid metadata fields; an empty list means schema-valid."""
    errors = [f"missing:{key}" for key in REQUIRED if key not in record or record[key] is None]
    if "value" in record and record["value"] is not None:
        if isinstance(record["value"], bool) or not isinstance(record["value"], (int, float)):
            errors.append("invalid:value")
    for key in ("conditions",):
        if key in record and not isinstance(record[key], dict):
            errors.append(f"invalid:{key}")
    for key in ("record_id", "system_class", "moving_object", "observable",
                "unit", "method", "source", "comparability_group"):
        if key in record and not isinstance(record[key], str):
            errors.append(f"invalid:{key}")
    return errors


def compare_records(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    """Assess comparability without converting unlike measurements into a ranking."""
    left_errors = validate_record(left)
    right_errors = validate_record(right)
    reasons: list[str] = []
    if left_errors or right_errors:
        reasons.append("one or both records lack required provenance or typed fields")
    if left.get("observable") != right.get("observable"):
        reasons.append("observable definitions differ")
    if left.get("unit") != right.get("unit"):
        reasons.append("units differ; no conversion is inferred")
    if left.get("comparability_group") != right.get("comparability_group"):
        reasons.append("records belong to different comparability groups")
    if left.get("system_class") != right.get("system_class"):
        reasons.append("system classes differ")
    if left.get("conditions") != right.get("conditions"):
        reasons.append("experimental conditions differ")
    if left.get("method") != right.get("method"):
        reasons.append("measurement methods differ")
    eligible = not left_errors and not right_errors and not reasons
    return {
        "eligible_for_direct_comparison": eligible,
        "left_record_id": left.get("record_id"),
        "right_record_id": right.get("record_id"),
        "reasons": reasons,
        "numeric_difference": (float(left["value"]) - float(right["value"])) if eligible else None,
        "interpretation": (
            "Direct numeric comparison is permitted for this matched observable and context."
            if eligible else
            "Do not rank or subtract these records; report their measurements separately."
        ),
    }


def movement_profile(record: dict[str, Any]) -> dict[str, Any]:
    """Return the mechanism questions as a stable, non-ranking profile."""
    errors = validate_record(record)
    if errors:
        raise ValueError("; ".join(errors))
    return {key: record[key] for key in (
        "record_id", "system_class", "moving_object", "track_or_substrate",
        "attachment_mechanism", "release_trigger", "energy_source",
        "directionality_source", "observable", "value", "unit",
        "conditions", "method", "source", "comparability_group",
    )}
