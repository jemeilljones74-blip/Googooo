import hashlib
import json

from lumencad.qualification import evaluate_manufacturing_qualification


def test_incomplete_dossier_is_not_qualified(tmp_path):
    manifest = tmp_path / "qualification.json"
    manifest.write_text(json.dumps({"part_number": "LUMEN-TEST", "revision": "A"}))
    result = evaluate_manufacturing_qualification(manifest, tmp_path / "out")
    assert result["qualification_status"] == "not_qualified"
    assert result["manufacturing_release_authorized"] is False
    assert "missing_section:calibration" in result["blockers"]


def test_complete_evidence_dossier_only_enters_external_review(tmp_path):
    files = {
        "geometry.stl": b"mesh",
        "calibration.json": b"calibration",
        "inspection.json": b"inspection",
        "material.pdf": b"material certificate",
        "process.json": b"process qualification",
        "structural.json": b"structural analysis",
    }
    for name, content in files.items():
        (tmp_path / name).write_bytes(content)

    def evidence(path):
        return {"path": path, "sha256": hashlib.sha256(files[path]).hexdigest()}

    manifest_data = {
        "part_number": "LUMEN-TEST",
        "revision": "A",
        "coordinate_units": "mm",
        "geometry_model": evidence("geometry.stl"),
        "calibration": {
            "evidence_file": "calibration.json",
            "method": "traceable reference artifact",
            "uncertainty": 0.05,
            "uncertainty_units": "mm",
            "sha256": hashlib.sha256(files["calibration.json"]).hexdigest(),
        },
        "dimensional_inspection": {
            "report_file": "inspection.json",
            "sha256": hashlib.sha256(files["inspection.json"]).hexdigest(),
            "result": "pass",
            "acceptance_criteria": "drawing tolerance table",
        },
        "material": {
            "certificate_file": "material.pdf",
            "sha256": hashlib.sha256(files["material.pdf"]).hexdigest(),
        },
        "manufacturing_process": {
            "qualification_evidence": "process.json",
            "sha256": hashlib.sha256(files["process.json"]).hexdigest(),
            "process_specification": "controlled process specification",
        },
        "structural_validation": {
            "analysis_report": "structural.json",
            "sha256": hashlib.sha256(files["structural.json"]).hexdigest(),
            "result": "pass",
            "load_cases": ["case-1"],
        },
        "independent_engineering_review": {
            "status": "approved",
            "reviewer": "Qualified reviewer",
            "approval_reference": "REV-001",
            "scope": "defined part and revision",
        },
    }
    manifest = tmp_path / "qualification.json"
    manifest.write_text(json.dumps(manifest_data))
    result = evaluate_manufacturing_qualification(manifest, tmp_path / "out")
    assert result["qualification_status"] == "ready_for_independent_release_authority_review"
    assert result["manufacturing_release_authorized"] is False
    assert result["blockers"] == []


def test_evidence_hash_mismatch_blocks_review(tmp_path):
    (tmp_path / "geometry.stl").write_bytes(b"actual")
    manifest_data = {
        "part_number": "LUMEN-TEST",
        "revision": "A",
        "coordinate_units": "mm",
        "geometry_model": {"path": "geometry.stl", "sha256": "0" * 64},
    }
    manifest = tmp_path / "qualification.json"
    manifest.write_text(json.dumps(manifest_data))
    result = evaluate_manufacturing_qualification(manifest, tmp_path / "out")
    assert "geometry_model_hash_missing_or_mismatched" in result["blockers"]
