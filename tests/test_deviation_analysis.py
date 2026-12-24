import sys

import pytest

from lumencad.deviation_analysis import compare_registered_point_clouds


def test_comparison_requires_both_clouds(tmp_path):
    with pytest.raises(FileNotFoundError):
        compare_registered_point_clouds(tmp_path / "missing.ply", tmp_path / "ref.ply", tmp_path / "out", 0.1, "mm")


def test_comparison_rejects_invalid_distance(tmp_path):
    source = tmp_path / "source.ply"
    reference = tmp_path / "reference.ply"
    source.write_text("fixture")
    reference.write_text("fixture")
    with pytest.raises(ValueError, match="max_correspondence_distance"):
        compare_registered_point_clouds(source, reference, tmp_path / "out", 0, "mm")


def test_comparison_requires_open3d(tmp_path, monkeypatch):
    source = tmp_path / "source.ply"
    reference = tmp_path / "reference.ply"
    source.write_text("fixture")
    reference.write_text("fixture")
    monkeypatch.setitem(sys.modules, "open3d", None)
    with pytest.raises(RuntimeError, match="Open3D"):
        compare_registered_point_clouds(source, reference, tmp_path / "out", 0.1, "mm")
