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
    assert "evidence_hash_missing_or_mismatched:geometry_model.path" in result["blockers"]


def test_evidence_path_traversal_is_rejected(tmp_path):
    outside = tmp_path / "outside.txt"
    outside.write_text("must not be accepted as dossier evidence")
    dossier = tmp_path / "dossier"
    dossier.mkdir()
    manifest = dossier / "qualification.json"
    manifest.write_text(json.dumps({
        "part_number": "LUMEN-TEST",
        "revision": "A",
        "coordinate_units": "mm",
        "calibration": {
            "evidence_file": "../outside.txt",
            "sha256": hashlib.sha256(outside.read_bytes()).hexdigest(),
            "method": "test",
            "uncertainty": 0.1,
            "uncertainty_units": "mm",
        },
    }))
    result = evaluate_manufacturing_qualification(manifest, tmp_path / "out")
    assert "evidence_path_outside_dossier:calibration.evidence_file" in result["blockers"]
    assert result["qualification_status"] == "not_qualified"


def test_evidence_absolute_path_is_rejected(tmp_path):
    evidence = tmp_path / "outside.txt"
    evidence.write_text("outside")
    dossier = tmp_path / "dossier"
    dossier.mkdir()
    manifest = dossier / "qualification.json"
    manifest.write_text(json.dumps({
        "part_number": "LUMEN-TEST",
        "revision": "A",
        "coordinate_units": "mm",
        "geometry_model": {"path": str(evidence), "sha256": hashlib.sha256(evidence.read_bytes()).hexdigest()},
    }))
    result = evaluate_manufacturing_qualification(manifest, tmp_path / "out")
    assert "evidence_path_outside_dossier:geometry_model.path" in result["blockers"]
    assert result["qualification_status"] == "not_qualified"


def test_duplicate_manifest_keys_are_rejected(tmp_path):
    manifest = tmp_path / "qualification.json"
    manifest.write_text('{"part_number":"A","part_number":"B"}')
    import pytest

    with pytest.raises(ValueError, match="Duplicate JSON object key"):
        evaluate_manufacturing_qualification(manifest, tmp_path / "out")


def test_oversized_evidence_is_blocked_without_loading_it(tmp_path, monkeypatch):
    import lumencad.qualification as qualification

    monkeypatch.setattr(qualification, "_MAX_EVIDENCE_BYTES", 4)
    evidence = tmp_path / "geometry.stl"
    evidence.write_bytes(b"12345")
    manifest = tmp_path / "qualification.json"
    manifest.write_text(json.dumps({
        "part_number": "LUMEN-TEST",
        "revision": "A",
        "coordinate_units": "mm",
        "geometry_model": {
            "path": "geometry.stl",
            "sha256": hashlib.sha256(evidence.read_bytes()).hexdigest(),
        },
    }))
    result = evaluate_manufacturing_qualification(manifest, tmp_path / "out")
    assert "evidence_file_too_large:geometry_model.path" in result["blockers"]
    assert result["qualification_status"] == "not_qualified"


def test_oversized_manifest_is_rejected(tmp_path, monkeypatch):
    import lumencad.qualification as qualification
    import pytest

    monkeypatch.setattr(qualification, "_MAX_MANIFEST_BYTES", 8)
    manifest = tmp_path / "qualification.json"
    manifest.write_text('{"part_number":"too-large"}')
    with pytest.raises(ValueError, match="1 MiB safety limit"):
        evaluate_manufacturing_qualification(manifest, tmp_path / "out")
