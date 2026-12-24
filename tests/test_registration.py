import json

import numpy as np
import pytest

from lumencad.registration import register_corresponding_points


def test_known_correspondence_registration_recovers_rigid_transform(tmp_path):
    source = np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.], [0., 0., 1.]])
    angle = np.deg2rad(30)
    rotation = np.array([[np.cos(angle), -np.sin(angle), 0.],
                         [np.sin(angle), np.cos(angle), 0.],
                         [0., 0., 1.]])
    translation = np.array([4., -2., 7.])
    target = (rotation @ source.T).T + translation
    path = tmp_path / "pairs.json"
    path.write_text(json.dumps({"coordinate_units": "m",
                                "source_points": source.tolist(),
                                "reference_points": target.tolist()}))
    result = register_corresponding_points(path, tmp_path / "out")
    recovered = np.asarray(result["transformation_source_to_reference"])
    assert recovered == pytest.approx(np.block([[rotation, translation[:, None]],
                                                 [np.zeros((1, 3)), np.ones((1, 1))]]))
    assert result["rms_residual"] == pytest.approx(0, abs=1e-12)
    assert result["rotation_determinant"] == pytest.approx(1.0)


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
