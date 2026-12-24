import json
import subprocess

import pytest

from lumencad.step_export import export_mesh_to_step


def test_step_export_requires_existing_mesh(tmp_path):
    with pytest.raises(FileNotFoundError):
        export_mesh_to_step(tmp_path / "missing.stl", tmp_path / "out.step", freecad_cmd="FreeCADCmd")


def test_step_export_rejects_nonpositive_tolerance(tmp_path):
    mesh = tmp_path / "input.stl"
    mesh.write_bytes(b"mesh")
    with pytest.raises(ValueError, match="tolerance"):
        export_mesh_to_step(mesh, tmp_path / "out.step", freecad_cmd="FreeCADCmd", tolerance=0)


def test_step_export_requires_freecad(tmp_path, monkeypatch):
    mesh = tmp_path / "input.stl"
    mesh.write_bytes(b"mesh")
    monkeypatch.setattr("lumencad.step_export.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="FreeCAD"):
        export_mesh_to_step(mesh, tmp_path / "out.step")
