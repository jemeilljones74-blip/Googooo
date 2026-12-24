import csv
import json

import numpy as np
import pytest

from lumencad.registration import register_corresponding_points


def _rigid_fixture():
    source = np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.], [0., 0., 1.]])
    angle = np.deg2rad(30)
    rotation = np.array([[np.cos(angle), -np.sin(angle), 0.],
                         [np.sin(angle), np.cos(angle), 0.],
                         [0., 0., 1.]])
    translation = np.array([4., -2., 7.])
    target = (rotation @ source.T).T + translation
    return source, target, rotation, translation


def test_known_correspondence_registration_recovers_rigid_transform(tmp_path):
    source, target, rotation, translation = _rigid_fixture()
    path = tmp_path / "pairs.json"
    path.write_text(json.dumps({"coordinate_units": "m",
                                "source_points": source.tolist(),
                                "reference_points": target.tolist()}))
    result = register_corresponding_points(path, tmp_path / "out")
    recovered = np.asarray(result["transformation_source_to_reference"])
    expected = np.eye(4)
    expected[:3, :3] = rotation
    expected[:3, 3] = translation
    assert recovered == pytest.approx(expected, abs=1e-12)
    assert result["rms_residual"] == pytest.approx(0, abs=1e-12)
    assert result["rotation_determinant"] == pytest.approx(1.0)


def test_registration_transforms_entire_csv_point_cloud(tmp_path):
    source, target, rotation, translation = _rigid_fixture()
    cloud = np.array([[2., 3., 4.], [-1., 2., 0.], [5., 1., -2.]])
    cloud_path = tmp_path / "scan.csv"
    with cloud_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["x", "y", "z"])
        writer.writerows(cloud.tolist())
    pairs_path = tmp_path / "pairs.json"
    pairs_path.write_text(json.dumps({
        "coordinate_units": "m",
        "source_points": source.tolist(),
        "reference_points": target.tolist(),
        "source_cloud_csv": "scan.csv",
    }))
    out = tmp_path / "registered"
    result = register_corresponding_points(pairs_path, out)
    expected = (rotation @ cloud.T).T + translation
    actual = np.loadtxt(out / "registered_source_cloud.csv", delimiter=",", skiprows=1)
    assert actual == pytest.approx(expected, abs=1e-12)
    assert result["source_cloud"]["point_count"] == len(cloud)
    assert (out / "registered_source_cloud.ply").is_file()
    assert result["source_cloud"]["coordinate_units"] == "m"


def test_registration_rejects_collinear_control_points(tmp_path):
    points = [[0, 0, 0], [1, 0, 0], [2, 0, 0]]
    path = tmp_path / "pairs.json"
    path.write_text(json.dumps({"coordinate_units": "mm",
                                "source_points": points, "reference_points": points}))
    with pytest.raises(ValueError, match="collinear"):
        register_corresponding_points(path, tmp_path / "out")


def test_registration_rejects_mismatched_shapes(tmp_path):
    path = tmp_path / "pairs.json"
    path.write_text(json.dumps({"coordinate_units": "mm",
                                "source_points": [[0,0,0],[1,0,0],[0,1,0]],
                                "reference_points": [[0,0,0],[1,0,0]]}))
    with pytest.raises(ValueError, match="identical Nx3"):
        register_corresponding_points(path, tmp_path / "out")


def test_registration_rejects_invalid_cloud_csv_columns(tmp_path):
    path = tmp_path / "scan.csv"
    path.write_text("east,north,up\n0,0,0\n")
    with pytest.raises(ValueError, match="x, y, and z"):
        from lumencad.registration import _read_xyz_csv
        _read_xyz_csv(path)
