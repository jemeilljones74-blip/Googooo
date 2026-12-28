import cv2
import numpy as np
import pytest

from lumencad.perspective import rectify_planar_image
from lumencad.multireference_calibration import calibrate_from_multiple_references


def test_multi_reference_calibration_combines_consistent_spans():
    result = calibrate_from_multiple_references([
        {"pixel_length": 100, "length_mm": 10},
        {"pixel_length": 200, "length_mm": 20.1},
        {"pixel_length": 50, "length_mm": 5.0},
    ])
    assert result["references_consistent"] is True
    assert result["mm_per_pixel"] == pytest.approx(35.1 / 350)
    assert result["scale_is_independently_verified"] is False


def test_multi_reference_calibration_flags_disagreement():
    result = calibrate_from_multiple_references([
        {"pixel_length": 100, "length_mm": 10},
        {"pixel_length": 100, "length_mm": 14},
    ])
    assert result["status"] == "reference_disagreement_review_required"
    assert result["references_consistent"] is False


@pytest.mark.parametrize("refs", [
    [{"pixel_length": 10, "length_mm": 1}],
    [{"pixel_length": 0, "length_mm": 1}, {"pixel_length": 10, "length_mm": 1}],
    [{"pixel_length": float("nan"), "length_mm": 1}, {"pixel_length": 10, "length_mm": 1}],
])
def test_multi_reference_rejects_invalid_spans(refs):
    with pytest.raises(ValueError):
        calibrate_from_multiple_references(refs)


def test_rectification_writes_expected_dimensions(tmp_path):
    source = tmp_path / "source.png"
    output = tmp_path / "rectified.png"
    image = np.full((240, 320, 3), 255, dtype=np.uint8)
    assert cv2.imwrite(str(source), image)
    result = rectify_planar_image(
        source, output, [(30, 20), (280, 30), (270, 210), (40, 220)],
        output_width_px=500, output_height_px=400,
    )
    rectified = cv2.imread(str(output))
    assert rectified.shape[:2] == (400, 500)
    assert result["method"] == "four_point_planar_homography"


@pytest.mark.parametrize("corners", [
    [(0, 0), (100, 100), (0, 100), (100, 0)],
    [(0, 0), (10, 0), (10, 10), (0, 0)],
    [(0, 0), (float("nan"), 1), (10, 10), (0, 10)],
])
def test_rectification_rejects_invalid_quadrilaterals(tmp_path, corners):
    source = tmp_path / "source.png"
    assert cv2.imwrite(str(source), np.full((120, 120, 3), 255, dtype=np.uint8))
    with pytest.raises(ValueError):
        rectify_planar_image(source, tmp_path / "out.png", corners)
