import json

import cv2
import numpy as np
import pytest

from lumencad.pipeline import PipelineConfig, run_pipeline


def make_test_image(path):
    image = np.full((240, 320, 3), 255, dtype=np.uint8)
    cv2.rectangle(image, (60, 50), (260, 190), (0, 0, 0), thickness=4)
    assert cv2.imwrite(str(path), image)


def test_pipeline_writes_profile_and_manifest(tmp_path):
    source = tmp_path / "source.png"
    output = tmp_path / "out"
    make_test_image(source)
    result = run_pipeline(source, output)
    assert (output / "profile.svg").is_file()
    assert (output / "profile.scad").is_file()
    assert (output / "profile_preview.png").is_file()
    preview = cv2.imread(str(output / "profile_preview.png"))
    assert preview is not None and preview.shape[:2] == (240, 320)
    assert result["contour_count"] >= 1
    saved = json.loads((output / "manifest.json").read_text())
    assert saved["calibration"]["status"] == "uncalibrated"
    assert len(saved["source_sha256"]) == 64


def test_calibration_requires_both_values(tmp_path):
    source = tmp_path / "source.png"
    make_test_image(source)
    with pytest.raises(ValueError, match="both reference_pixels"):
        run_pipeline(source, tmp_path / "out", PipelineConfig(reference_pixels=100))


def test_nonpositive_extrusion_rejected(tmp_path):
    source = tmp_path / "source.png"
    make_test_image(source)
    with pytest.raises(ValueError, match="extrusion_mm"):
        run_pipeline(source, tmp_path / "out", PipelineConfig(extrusion_mm=0))
