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
    assert saved["calibration"]["mm_per_pixel"] is None
    assert saved["calibration"]["coordinate_unit"] == "source_pixel_units"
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



@pytest.mark.parametrize(
    "config, message",
    [
        (PipelineConfig(canny_low=160, canny_high=60), "Canny thresholds"),
        (PipelineConfig(canny_low=-1), "Canny thresholds"),
        (PipelineConfig(canny_high=256), "Canny thresholds"),
        (PipelineConfig(blur_kernel=0), "blur_kernel"),
        (PipelineConfig(blur_kernel=32), "blur_kernel"),
        (PipelineConfig(min_contour_area_px=-1), "min_contour_area_px"),
        (PipelineConfig(simplify_epsilon_px=-1), "simplify_epsilon_px"),
        (PipelineConfig(extrusion_mm=float("inf")), "extrusion_mm"),
        (PipelineConfig(reference_pixels=100), "both reference_pixels"),
        (PipelineConfig(reference_pixels=100, reference_mm=float("nan")), "both reference_pixels"),
    ],
)
def test_invalid_processing_configuration_rejected(tmp_path, config, message):
    source = tmp_path / "source.png"
    make_test_image(source)
    with pytest.raises(ValueError, match=message):
        run_pipeline(source, tmp_path / "out", config)


def test_calibration_records_explicit_unit_and_unverified_status(tmp_path):
    source = tmp_path / "source.png"
    output = tmp_path / "out"
    make_test_image(source)
    result = run_pipeline(
        source,
        output,
        PipelineConfig(reference_pixels=200, reference_mm=20),
    )
    calibration = result["calibration"]
    assert calibration["mm_per_pixel"] == pytest.approx(0.1)
    assert calibration["coordinate_unit"] == "mm"
    assert calibration["scale_is_independently_verified"] is False


def test_invalid_image_is_rejected(tmp_path):
    source = tmp_path / "not-an-image.png"
    source.write_text("not image bytes")
    with pytest.raises(ValueError, match="Could not read image"):
        run_pipeline(source, tmp_path / "out")


def test_calculation_feedback_reports_success_and_unresolved_scale(tmp_path):
    source = tmp_path / "source.png"
    make_test_image(source)
    uncalibrated = run_pipeline(source, tmp_path / "uncalibrated")
    feedback = uncalibrated["calculation_feedback"]
    assert feedback["status"] == "outline_calculated_scale_unresolved"
    assert "completed successfully" in feedback["message"]
    assert feedback["calculated_mm_per_pixel"] is None
    assert feedback["extrusion_depth_is_measured"] is False

    calibrated = run_pipeline(
        source,
        tmp_path / "calibrated",
        PipelineConfig(reference_pixels=200, reference_mm=20),
    )
    feedback = calibrated["calculation_feedback"]
    assert feedback["status"] == "calculated_reference_scale_pending_independent_verification"
    assert feedback["calculated_mm_per_pixel"] == pytest.approx(0.1)
    assert "independent measurement verification" in feedback["message"]


def test_calibrated_pipeline_records_propagated_scale_uncertainty(tmp_path):
    source = tmp_path / "source.png"
    output = tmp_path / "out"
    make_test_image(source)
    result = run_pipeline(
        source, output,
        PipelineConfig(
            reference_pixels=200,
            reference_mm=20,
            reference_standard_uncertainty_mm=0.1,
            reference_pixels_standard_uncertainty_px=0.5,
        ),
    )
    uncertainty = result["calibration"]["uncertainty"]
    assert uncertainty["scale_mm_per_px"] == pytest.approx(0.1)
    assert uncertainty["expanded_uncertainty_mm_per_px"] > 0
    assert result["calculation_feedback"]["calibration_uncertainty_available"] is True
    saved = json.loads((output / "manifest.json").read_text())
    assert saved["calibration"]["uncertainty"] == uncertainty


@pytest.mark.parametrize(
    "config, message",
    [
        (PipelineConfig(reference_pixels=200, reference_mm=20,
                        reference_standard_uncertainty_mm=0.1), "both reference uncertainty"),
        (PipelineConfig(reference_pixels=200, reference_mm=20,
                        reference_standard_uncertainty_mm=-0.1,
                        reference_pixels_standard_uncertainty_px=0.5), "finite and non-negative"),
        (PipelineConfig(reference_standard_uncertainty_mm=0.1,
                        reference_pixels_standard_uncertainty_px=0.5), "requires a calibrated reference"),
    ],
)
def test_invalid_calibration_uncertainty_rejected(tmp_path, config, message):
    source = tmp_path / "source.png"
    make_test_image(source)
    with pytest.raises(ValueError, match=message):
        run_pipeline(source, tmp_path / "out", config)


def test_pipeline_rectifies_before_contour_extraction_and_records_transform(tmp_path):
    source = tmp_path / "source.png"
    output = tmp_path / "out"
    make_test_image(source)
    result = run_pipeline(
        source, output,
        PipelineConfig(rectification_corners=[[40, 30], [280, 30], [280, 210], [40, 210]]),
    )
    assert result["rectification"]["method"] == "four_point_planar_homography"
    assert result["processing_image"] == "rectified_source.png"
    assert (output / "rectified_source.png").is_file()
    assert result["image_width_px"] > 0 and result["image_height_px"] > 0
    assert "rectified_source.png" in result["outputs"]


def test_pipeline_uses_consistent_multi_reference_calibration(tmp_path):
    source = tmp_path / "source.png"
    make_test_image(source)
    result = run_pipeline(
        source, tmp_path / "out",
        PipelineConfig(calibration_references=[
            {"pixel_length": 100, "length_mm": 10},
            {"pixel_length": 200, "length_mm": 20},
        ]),
    )
    assert result["calibration"]["mm_per_pixel"] == pytest.approx(0.1)
    assert result["calibration"]["status"] == "calibrated_from_multiple_user_references"
    assert result["calibration"]["multi_reference"]["references_consistent"] is True


def test_pipeline_blocks_inconsistent_multi_reference_calibration(tmp_path):
    source = tmp_path / "source.png"
    make_test_image(source)
    with pytest.raises(ValueError, match="disagreement"):
        run_pipeline(
            source, tmp_path / "out",
            PipelineConfig(calibration_references=[
                {"pixel_length": 100, "length_mm": 10},
                {"pixel_length": 200, "length_mm": 30},
            ]),
        )


def test_pipeline_rejects_conflicting_calibration_modes(tmp_path):
    source = tmp_path / "source.png"
    make_test_image(source)
    with pytest.raises(ValueError, match="either one calibration reference"):
        run_pipeline(
            source, tmp_path / "out",
            PipelineConfig(
                reference_pixels=100, reference_mm=10,
                calibration_references=[
                    {"pixel_length": 100, "length_mm": 10},
                    {"pixel_length": 200, "length_mm": 20},
                ],
            ),
        )
