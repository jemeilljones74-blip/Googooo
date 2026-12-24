import sys

import pytest

from lumencad.geometry_analysis import analyze_mesh_geometry


def test_geometry_analysis_requires_existing_mesh(tmp_path):
    with pytest.raises(FileNotFoundError):
        analyze_mesh_geometry(tmp_path / "missing.stl", tmp_path / "out")


def test_geometry_analysis_rejects_invalid_parameters(tmp_path):
    mesh = tmp_path / "input.stl"
    mesh.write_bytes(b"mesh")
    with pytest.raises(ValueError, match="plane_distance"):
        analyze_mesh_geometry(mesh, tmp_path / "out", plane_distance=0)


def test_geometry_analysis_requires_open3d(tmp_path, monkeypatch):
    mesh = tmp_path / "input.stl"
    mesh.write_bytes(b"mesh")
    monkeypatch.setitem(sys.modules, "open3d", None)
    with pytest.raises(RuntimeError, match="Open3D"):
        analyze_mesh_geometry(mesh, tmp_path / "out")
