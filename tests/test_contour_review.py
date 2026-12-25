import cv2
import numpy as np
import pytest

from lumencad.contour_review import build_contour_review, export_selected_contours
from lumencad.pipeline import PipelineConfig


def make_image(path):
    image = np.full((180, 240, 3), 255, dtype=np.uint8)
    cv2.rectangle(image, (25, 30), (105, 145), (0, 0, 0), 3)
    cv2.circle(image, (175, 85), 35, (0, 0, 0), 3)
    assert cv2.imwrite(str(path), image)


def test_review_lists_candidates_and_numbered_preview(tmp_path):
    source = tmp_path / "part.png"
    make_image(source)
    result = build_contour_review(source, tmp_path / "review")
    assert result["candidate_count"] >= 2
    assert len(result["candidates"]) == result["candidate_count"]
    assert (tmp_path / "review" / "contour_candidates.png").is_file()


def test_export_includes_only_selected_ids_and_provenance(tmp_path):
    source = tmp_path / "part.png"
    make_image(source)
    candidates = build_contour_review(source, tmp_path / "candidates")
    selected = [0]
    manifest = export_selected_contours(source, tmp_path / "export", selected)
    assert manifest["selected_contour_ids"] == selected
    assert len(manifest["excluded_contour_ids"]) == candidates["candidate_count"] - 1
    assert manifest["operator_reviewed"] is True
    assert manifest["coordinate_unit"] == "source_pixel_units"
    assert manifest["extrusion_depth_is_measured"] is False
    assert (tmp_path / "export" / "reviewed_profile.svg").is_file()
    assert (tmp_path / "export" / "contour_review_manifest.json").is_file()


def test_export_rejects_empty_or_invalid_selection(tmp_path):
    source = tmp_path / "part.png"
    make_image(source)
    with pytest.raises(ValueError, match="at least one"):
        export_selected_contours(source, tmp_path / "empty", [])
    with pytest.raises(ValueError, match="unknown contour"):
        export_selected_contours(source, tmp_path / "invalid", [999])


def test_export_records_calibration_as_unverified(tmp_path):
    source = tmp_path / "part.png"
    make_image(source)
    manifest = export_selected_contours(
        source, tmp_path / "calibrated", [0],
        PipelineConfig(reference_pixels=100, reference_mm=25),
    )
    assert manifest["calibration_status"] == "user_reference_pending_independent_verification"
    assert manifest["coordinate_unit"] == "mm"
