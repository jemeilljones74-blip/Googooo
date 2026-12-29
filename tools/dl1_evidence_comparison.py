"""DL1.34 conservative evidence compatibility gate."""
from typing import Any

REQUIRED_MATCH_FIELDS = ("construct", "assay_geometry", "atp_uM", "temperature_C", "load_pN")


def compatibility(record_a: dict[str, Any], record_b: dict[str, Any], observable: str) -> dict[str, Any]:
    # Mechanism separation is the first gate. Different mechanism classes are
    # never pooled, even when an observable label is absent or happens to match.
    if record_a.get("mechanism_class") != record_b.get("mechanism_class"):
        return {
            "comparable": False,
            "reason": "mechanism classes differ",
            "matched_fields": [],
            "unknown_or_mismatched_fields": list(REQUIRED_MATCH_FIELDS),
            "observable": observable,
        }

    if observable not in record_a.get("observable", []) or observable not in record_b.get("observable", []):
        raise ValueError("observable must be present in both evidence records")

    matched = []
    unresolved = []
    conditions_a = record_a.get("conditions", {})
    conditions_b = record_b.get("conditions", {})
    for field in REQUIRED_MATCH_FIELDS:
        value_a, value_b = conditions_a.get(field), conditions_b.get(field)
        if value_a is not None and value_b is not None and value_a == value_b:
            matched.append(field)
        else:
            unresolved.append(field)

    return {
        "comparable": not unresolved,
        "reason": "all required condition fields match" if not unresolved else "condition metadata incomplete or mismatched",
        "matched_fields": matched,
        "unknown_or_mismatched_fields": unresolved,
        "observable": observable,
    }


def validate_registry(records: list[dict[str, Any]]) -> list[str]:
    errors = []
    seen = set()
    for index, record in enumerate(records):
        record_id = record.get("id")
        if not record_id or record_id in seen:
            errors.append(f"record {index}: missing or duplicate id")
        seen.add(record_id)
        for field in ("doi", "mechanism_class", "observable", "conditions"):
            if not record.get(field):
                errors.append(f"record {record_id}: missing {field}")
        if record.get("condition_completeness") not in {"partial", "complete"}:
            errors.append(f"record {record_id}: invalid completeness label")
    return errors
