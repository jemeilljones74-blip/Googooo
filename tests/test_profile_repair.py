import numpy as np
import pytest

from lumencad.profile_repair import join_open_contours, validate_repaired_profile


def test_join_three_segments_in_reverse_order_and_orientation():
    joined = join_open_contours([
        [[10, 0], [5, 0]],
        [[15, 0], [10, 0]],
        [[0, 0], [5, 0]],
    ], tolerance_px=0)
    assert len(joined) == 1
    assert len(joined[0]) == 4
    assert {tuple(joined[0][0]), tuple(joined[0][-1])} == {(0, 0), (15, 0)}


def test_gap_repair_snaps_unique_endpoints_to_midpoint():
    joined = join_open_contours([[[0, 0], [5, 0]], [[5.5, 0], [10, 0]]], tolerance_px=1)
    assert len(joined) == 1
    assert np.array_equal(joined[0][1], [5, 0])


def test_ambiguous_junction_is_rejected():
    with pytest.raises(ValueError, match="Ambiguous"):
        join_open_contours([[[0,0],[5,0]], [[5,0],[10,0]], [[5,0],[5,10]]], 0.1)


def test_input_arrays_are_not_mutated():
    source = np.array([[0.,0.],[1.,0.]])
    before = source.copy()
    join_open_contours([source, [[1.,0.],[2.,0.]]], 0)
    assert np.array_equal(source, before)


def test_profile_validator_detects_bow_tie():
    result = validate_repaired_profile([[0,0],[10,10],[0,10],[10,0]])
    assert not result["valid"]
    assert "self_intersection" in result["errors"]


def test_closed_endpoint_loop_is_returned_with_closure_point():
    joined = join_open_contours([
        [[0, 0], [10, 0]],
        [[10, 0], [10, 10]],
        [[10, 10], [0, 10]],
        [[0, 10], [0, 0]],
    ], tolerance_px=0)
    assert len(joined) == 1
    assert np.array_equal(joined[0][0], joined[0][-1])


def test_profile_validator_detects_collinear_overlap():
    result = validate_repaired_profile([[0, 0], [10, 0], [5, 0], [5, 5]])
    assert not result["valid"]
    assert "self_intersection" in result["errors"]
