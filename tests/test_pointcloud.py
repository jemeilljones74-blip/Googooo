import numpy as np
import pytest
import cv2
from lumencad.pointcloud import backproject_depth_to_ply


def test_backproject_creates_point_cloud_and_manifest(tmp_path):
    image = tmp_path / "rgb.png"
    assert cv2.imwrite(str(image), np.full((3, 4, 3), (60, 40, 20), dtype=np.uint8))
    depth = tmp_path / "depth.npy"
    np.save(depth, np.ones((3, 4), dtype=np.float32) * 2)
    result = backproject_depth_to_ply(image, depth, tmp_path / "out", fx=2, stride=1)
    assert result["point_count"] == 12
    assert result["scale_status"].startswith("relative_or_model_defined")
    assert (tmp_path / "out" / "depth_point_cloud.ply").is_file()
    assert (tmp_path / "out" / "point_cloud_manifest.json").is_file()


def test_backproject_rejects_shape_mismatch(tmp_path):
    image = tmp_path / "rgb.png"
    assert cv2.imwrite(str(image), np.zeros((3, 4, 3), dtype=np.uint8))
    depth = tmp_path / "depth.npy"
    np.save(depth, np.ones((2, 2), dtype=np.float32))
    with pytest.raises(ValueError, match="does not match"):
        backproject_depth_to_ply(image, depth, tmp_path / "out", fx=2)
