import cv2
import numpy as np
import pytest

from lumencad.geometry_validation import (
    calibrate_multiple_references, calibrate_planar_homography,
    classify_contour_hierarchy, extract_hierarchy_contours, join_open_contours,
    validate_closed_profile,
)


def test_join_open_segments_all_endpoint_orientations():
    result = join_open_contours([
        np.array([[0, 0], [5, 0]]),
        np.array([[10, 0], [5, 0]]),
    ], tolerance_px=0.1)
    assert len(result) == 1
    assert len(result[0]) == 3


def test_join_does_not_force_gap_above_tolerance():
    result = join_open_contours([[[0,0],[1,0]], [[5,0],[6,0]]], tolerance_px=1)
    assert len(result) == 2


def test_nested_contours_alternate_outer_and_hole_roles():
    contours = [np.array([[0,0],[20,0],[20,20],[0,20]]),
                np.array([[3,3],[17,3],[17,17],[3,17]]),
                np.array([[6,6],[14,6],[14,14],[6,14]])]
    hierarchy = np.array([[-1,-1,1,-1],[-1,-1,2,0],[-1,-1,-1,1]])
    roles = classify_contour_hierarchy(contours, hierarchy)
    assert [x["role"] for x in roles] == ["outer_boundary","internal_hole","outer_boundary"]


def test_closed_profile_detects_bow_tie():
    result = validate_closed_profile(np.array([[0,0],[10,10],[0,10],[10,0]]))
    assert not result["valid"]
    assert "self_intersection" in result["errors"]


def test_closed_profile_accepts_rectangle():
    result = validate_closed_profile(np.array([[0,0],[10,0],[10,5],[0,5]]))
    assert result["valid"]
    assert result["area_px2"] == 50


def test_multi_reference_scale_uses_median_and_spread():
    result = calibrate_multiple_references([100,200,400],[10,20,40])
    assert result.scale_mm_per_px == pytest.approx(0.1)
    assert result.relative_scale_spread == pytest.approx(0)


def test_multi_reference_rejects_single_or_bad_measurements():
    with pytest.raises(ValueError):
        calibrate_multiple_references([100],[10])
    with pytest.raises(ValueError):
        calibrate_multiple_references([100,0],[10,20])


def test_homography_recovers_planar_transform():
    src = [[0,0],[100,0],[100,100],[0,100],[50,50]]
    dst = [[0,0],[20,0],[20,20],[0,20],[10,10]]
    result = calibrate_planar_homography(src,dst)
    assert result.reprojection_rmse_px < 1e-4
    assert np.asarray(result.matrix).shape == (3,3)


def test_homography_requires_four_pairs():
    with pytest.raises(ValueError):
        calibrate_planar_homography([[0,0],[1,0],[1,1]],[[0,0],[1,0],[1,1]])


def test_closed_profile_detects_collinear_overlap():
    result = validate_closed_profile(np.array([[0, 0], [10, 0], [5, 0], [5, 5]]))
    assert not result["valid"]
    assert "self_intersection" in result["errors"]



def test_extract_hierarchy_contours_preserves_nested_boundary_roles():
    image = np.full((220, 220, 3), 255, dtype=np.uint8)
    cv2.rectangle(image, (20, 20), (200, 200), (0, 0, 0), 4)
    cv2.rectangle(image, (65, 65), (155, 155), (0, 0, 0), 4)
    contours, hierarchy = extract_hierarchy_contours(
        image, canny_low=40, canny_high=120, min_contour_area_px=20,
        simplify_epsilon_px=1.0,
    )
    assert len(contours) >= 2
    roles = classify_contour_hierarchy(contours, hierarchy)
    assert any(item["role"] == "outer_boundary" for item in roles)
    assert any(item["role"] == "internal_hole" for item in roles)



def test_join_refuses_ambiguous_branch_endpoint():
    segments = [
        np.array([[0, 0], [5, 0]]),
        np.array([[5, 0], [10, 0]]),
        np.array([[5, 1], [10, 1]]),
    ]
    with pytest.raises(ValueError, match="Ambiguous contour junction"):
        join_open_contours(segments, tolerance_px=1.1)


def test_join_accepts_unambiguous_three_segment_chain():
    segments = [
        np.array([[0, 0], [5, 0]]),
        np.array([[10, 0], [5, 0]]),
        np.array([[10, 0], [15, 0]]),
    ]
    result = join_open_contours(segments, tolerance_px=0.1)
    assert len(result) == 1
    assert len(result[0]) == 4
