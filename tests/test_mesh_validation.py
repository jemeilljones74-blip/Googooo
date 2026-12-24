import sys

import pytest

from lumencad.mesh_validation import validate_triangle_mesh


def test_mesh_validation_requires_existing_mesh(tmp_path):
    with pytest.raises(FileNotFoundError):
        validate_triangle_mesh(tmp_path / "missing.glb", tmp_path / "out")


def test_mesh_validation_requires_optional_open3d(tmp_path, monkeypatch):
    mesh = tmp_path / "mesh.glb"
    mesh.write_bytes(b"placeholder")
    monkeypatch.setitem(sys.modules, "open3d", None)
    with pytest.raises(RuntimeError, match="optional geometry dependencies"):
        validate_triangle_mesh(mesh, tmp_path / "out")
