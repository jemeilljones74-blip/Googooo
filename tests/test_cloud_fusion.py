import csv
import json

import numpy as np
import pytest

from lumencad.cloud_fusion import fuse_registered_clouds


def _write(path, points):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["x", "y", "z"])
        writer.writerows(points)


def test_fuses_two_registered_clouds_and_preserves_source_labels(tmp_path):
    a = tmp_path / "camera.csv"
    b = tmp_path / "lidar.csv"
    _write(a, [[0, 0, 0], [1, 0, 0]])
    _write(b, [[0, 1, 0]])
    manifest = tmp_path / "fusion.json"
    manifest.write_text(json.dumps({
        "coordinate_units": "m",
        "coordinate_frame_id": "building-grid-v1",
        "clouds": [{"name": "camera", "file": "camera.csv", "coordinate_units": "m", "coordinate_frame_id": "building-grid-v1"},
                   {"name": "lidar", "file": "lidar.csv", "coordinate_units": "m", "coordinate_frame_id": "building-grid-v1"}],
    }))
    out = tmp_path / "out"
    result = fuse_registered_clouds(manifest, out)
    assert result["total_point_count"] == 3
    assert result["bounds_min"] == pytest.approx([0, 0, 0])
    assert result["bounds_max"] == pytest.approx([1, 1, 0])
    rows = list(csv.DictReader((out / "fused_registered_cloud.csv").open()))
    assert [row["source"] for row in rows] == ["camera", "camera", "lidar"]
    assert (out / "fused_registered_cloud.ply").is_file()
    assert (out / "fusion_report.json").is_file()


def test_rejects_single_cloud_or_missing_frame(tmp_path):
    cloud = tmp_path / "one.csv"
    _write(cloud, [[0, 0, 0]])
    manifest = tmp_path / "fusion.json"
    manifest.write_text(json.dumps({
        "coordinate_units": "mm",
        "coordinate_frame_id": "",
        "clouds": [{"name": "one", "file": "one.csv"}],
    }))
    with pytest.raises(ValueError, match="coordinate_frame_id"):
        fuse_registered_clouds(manifest, tmp_path / "out")


def test_rejects_non_finite_cloud_points(tmp_path):
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    _write(a, [[0, 0, 0]])
    _write(b, [[float("nan"), 0, 0]])
    manifest = tmp_path / "fusion.json"
    manifest.write_text(json.dumps({
        "coordinate_units": "mm", "coordinate_frame_id": "frame-1",
        "clouds": [{"name": "a", "file": "a.csv", "coordinate_units": "mm", "coordinate_frame_id": "frame-1"},
                    {"name": "b", "file": "b.csv", "coordinate_units": "mm", "coordinate_frame_id": "frame-1"}],
    }))
    with pytest.raises(ValueError, match="finite"):
        fuse_registered_clouds(manifest, tmp_path / "out")

def test_rejects_cloud_with_mismatched_coordinate_frame_or_units(tmp_path):
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    _write(a, [[0, 0, 0]])
    _write(b, [[1, 0, 0]])
    manifest = tmp_path / "fusion.json"
    manifest.write_text(json.dumps({
        "coordinate_units": "m",
        "coordinate_frame_id": "building-frame",
        "clouds": [
            {"name": "camera", "file": "a.csv", "coordinate_units": "m", "coordinate_frame_id": "building-frame"},
            {"name": "lidar", "file": "b.csv", "coordinate_units": "mm", "coordinate_frame_id": "building-frame"}
        ],
    }))
    with pytest.raises(ValueError, match="coordinate_units"):
        fuse_registered_clouds(manifest, tmp_path / "out")

    manifest_data = json.loads(manifest.read_text())
    manifest_data["clouds"][1]["coordinate_units"] = "m"
    manifest_data["clouds"][1]["coordinate_frame_id"] = "lidar-local-frame"
    manifest.write_text(json.dumps(manifest_data))
    with pytest.raises(ValueError, match="coordinate_frame_id"):
        fuse_registered_clouds(manifest, tmp_path / "out")
