from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

_MAX_MANIFEST_BYTES = 1 * 1024 * 1024
_MAX_EVIDENCE_BYTES = 250 * 1024 * 1024
_HASH_CHUNK_BYTES = 1024 * 1024


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(_HASH_CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()

_REQUIRED_TEXT = {
    "part_number": "part_number",
    "revision": "revision",
    "coordinate_units": "coordinate_units",
}
_EVIDENCE = (
    ("geometry_model", "path"),
    ("calibration", "evidence_file"),
    ("dimensional_inspection", "report_file"),
    ("material", "certificate_file"),
    ("manufacturing_process", "qualification_evidence"),
    ("structural_validation", "analysis_report"),
)


def _dossier_file(root: Path, value: str) -> Path | None:
    """Resolve a dossier-relative file without allowing absolute/path traversal escapes."""
    candidate = Path(value)
    if candidate.is_absolute():
        return None
    resolved = (root / candidate).resolve()
    if not resolved.is_relative_to(root):
        return None
    return resolved


def evaluate_manufacturing_qualification(
    manifest_path: str | Path, output_dir: str | Path
) -> dict:
    """Evaluate whether a part dossier is complete for independent release review.

    Evidence references are restricted to files inside the dossier directory.
    This function never certifies or releases a part.
    """
    manifest_file = Path(manifest_path).expanduser().resolve()
    dossier_root = manifest_file.parent.resolve()
    out = Path(output_dir).expanduser().resolve()
    if not manifest_file.is_file():
        raise FileNotFoundError(manifest_file)
    if manifest_file.stat().st_size > _MAX_MANIFEST_BYTES:
        raise ValueError("Qualification manifest exceeds the 1 MiB safety limit.")
    manifest = json.loads(
        manifest_file.read_text(encoding="utf-8"), object_pairs_hook=_unique_object
    )
    if not isinstance(manifest, dict):
        raise ValueError("Qualification manifest must be a JSON object.")

    blockers: list[str] = []
    for field in _REQUIRED_TEXT:
        value = manifest.get(field)
        if not isinstance(value, str) or not value.strip():
            blockers.append(f"missing_or_invalid:{field}")
    if manifest.get("coordinate_units") not in {"mm", "cm", "m", "in", "ft"}:
        blockers.append("coordinate_units_must_be_explicit_and_supported")

    for section, field in _EVIDENCE:
        record = manifest.get(section)
        if not isinstance(record, dict):
            blockers.append(f"missing_section:{section}")
            continue
        value = record.get(field)
        if not isinstance(value, str) or not value.strip():
            blockers.append(f"missing_evidence_reference:{section}.{field}")
            continue
        evidence = _dossier_file(dossier_root, value)
        if evidence is None:
            blockers.append(f"evidence_path_outside_dossier:{section}.{field}")
            continue
        if not evidence.is_file():
            blockers.append(f"evidence_file_not_found:{section}.{field}:{value}")
            continue
        if evidence.stat().st_size > _MAX_EVIDENCE_BYTES:
            blockers.append(f"evidence_file_too_large:{section}.{field}")
            continue
        expected_hash = record.get("sha256")
        actual_hash = _sha256_file(evidence)
        if not isinstance(expected_hash, str) or expected_hash.lower() != actual_hash:
            blockers.append(f"evidence_hash_missing_or_mismatched:{section}.{field}")

    calibration = manifest.get("calibration")
    if isinstance(calibration, dict):
        if not isinstance(calibration.get("method"), str) or not calibration["method"].strip():
            blockers.append("missing_calibration_method")
        uncertainty = calibration.get("uncertainty")
        if (not isinstance(uncertainty, (int, float)) or isinstance(uncertainty, bool)
                or not math.isfinite(uncertainty) or uncertainty < 0):
            blockers.append("missing_or_invalid_calibration_uncertainty")
        elif calibration.get("uncertainty_units") != manifest.get("coordinate_units"):
            blockers.append("calibration_uncertainty_units_mismatch")

    inspection = manifest.get("dimensional_inspection")
    if not isinstance(inspection, dict):
        blockers.append("missing_section:dimensional_inspection")
    else:
        if inspection.get("result") != "pass":
            blockers.append("dimensional_inspection_not_passed")
        if not isinstance(inspection.get("acceptance_criteria"), str) or not inspection["acceptance_criteria"].strip():
            blockers.append("missing_dimensional_acceptance_criteria")

    process = manifest.get("manufacturing_process")
    if isinstance(process, dict) and (
        not isinstance(process.get("process_specification"), str)
        or not process["process_specification"].strip()
    ):
        blockers.append("missing_manufacturing_process_specification")

    structural = manifest.get("structural_validation")
    if not isinstance(structural, dict):
        blockers.append("missing_section:structural_validation")
    else:
        if structural.get("result") != "pass":
            blockers.append("structural_validation_not_passed")
        if not isinstance(structural.get("load_cases"), list) or not structural["load_cases"]:
            blockers.append("missing_structural_load_cases")

    review = manifest.get("independent_engineering_review")
    if not isinstance(review, dict) or review.get("status") != "approved":
        blockers.append("independent_engineering_review_not_approved")
    elif not all(isinstance(review.get(k), str) and review[k].strip()
                 for k in ("reviewer", "approval_reference", "scope")):
        blockers.append("independent_engineering_review_details_incomplete")

    result = {
        "project": "LUMEN CAD",
        "part_number": manifest.get("part_number"),
        "revision": manifest.get("revision"),
        "qualification_manifest": manifest_file.name,
        "qualification_status": (
            "ready_for_independent_release_authority_review"
            if not blockers else "not_qualified"
        ),
        "manufacturing_release_authorized": False,
        "blockers": blockers,
        "evidence_files_checked": len(_EVIDENCE),
        "decision_boundary": (
            "Automated dossier screening only. This report is not a certification, "
            "engineering approval, regulatory approval, or manufacturing release. "
            "A legally authorized and appropriately qualified release authority must "
            "independently verify the part, evidence, applicable codes, and production controls."
        ),
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "manufacturing_qualification_report.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    return result
