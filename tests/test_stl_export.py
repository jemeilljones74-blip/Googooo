import sys
from pathlib import Path
import pytest

from lumencad.stl_export import export_stl_from_scad


def test_stl_export_requires_scad_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        export_stl_from_scad(tmp_path / "missing.scad", tmp_path / "out.stl", "openscad")


def test_stl_export_requires_openscad(tmp_path, monkeypatch):
    scad = tmp_path / "part.scad"
    scad.write_text("cube([1,1,1]);")
    monkeypatch.setattr("lumencad.stl_export.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="OpenSCAD"):
        export_stl_from_scad(scad, tmp_path / "part.stl")
