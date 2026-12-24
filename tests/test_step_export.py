import json
import subprocess

import pytest

from lumencad.step_export import export_mesh_to_step


def test_step_export_requires_existing_mesh(tmp_path):
    with pytest.raises(FileNotFoundError):
        export_mesh_to_step(
            tmp_path / "missing.stl",
            tmp_path / "out.step",
            freecad_cmd="FreeCADCmd",
        )


def test_step_export_rejects_nonpositive_tolerance(tmp_path):
    mesh = tmp_path / "input.stl"
    mesh.write_bytes(b"mesh")
    with pytest.raises(ValueError, match="tolerance"):
        export_mesh_to_step(
            mesh,
            tmp_path / "out.step",
            freecad_cmd="FreeCADCmd",
            tolerance=0,
        )


def test_step_export_requires_freecad(tmp_path, monkeypatch):
    mesh = tmp_path / "input.stl"
    mesh.write_bytes(b"mesh")
    monkeypatch.setattr("lumencad.step_export.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="FreeCAD"):
        export_mesh_to_step(mesh, tmp_path / "out.step")


def test_step_export_success_contract(tmp_path, monkeypatch):
    mesh = tmp_path / "input.stl"
    mesh.write_bytes(b"synthetic mesh fixture")
    output = tmp_path / "nested" / "model.step"
    observed = {}

    def fake_run(command, **kwargs):
        observed["command"] = command
        observed["env"] = kwargs["env"]
        macro = open(command[1], encoding="utf-8").read()
        observed["macro"] = macro
        assert "mesh.Topology, 0.025" in macro
        assert kwargs["env"]["LUMENCAD_STEP_SOURCE"] == str(mesh.resolve())
        assert kwargs["env"]["LUMENCAD_STEP_TARGET"] == str(output.resolve())
        output.write_text("ISO-10303-21; synthetic test fixture", encoding="utf-8")
        report_path = kwargs["env"]["LUMENCAD_STEP_REPORT"]
        with open(report_path, "w", encoding="utf-8") as report_file:
            json.dump(
                {
                    "status": "exported",
                    "input_facets": 12,
                    "brep_faces": 12,
                    "shape_valid": True,
                    "step_bytes": output.stat().st_size,
                },
                report_file,
            )
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    monkeypatch.setattr("lumencad.step_export.subprocess.run", fake_run)
    result = export_mesh_to_step(
        mesh, output, freecad_cmd="FreeCADCmd", tolerance=0.025
    )

    assert output.is_file()
    assert result["conversion_type"] == "faceted_mesh_to_brep"
    assert result["parametric_feature_recognition"] is False
    assert result["tolerance_model_units"] == 0.025
    assert result["backend_report"]["shape_valid"] is True
    assert result["manufacturing_status"].startswith("not_approved")
