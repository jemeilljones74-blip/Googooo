import pytest

from lumencad.scan_deviation import summarize_deviation_distances


def test_deviation_summary_passes_when_all_points_within_limit():
    report = summarize_deviation_distances([0.01, 0.02, 0.03], 0.05)
    assert report["status"] == "WITHIN_ENTERED_DEVIATION_LIMIT"
    assert report["points_within_tolerance"] == 3
    assert report["points_outside_tolerance"] == 0
    assert report["unit"] == "mm"


def test_deviation_summary_flags_points_outside_limit():
    report = summarize_deviation_distances([0.01, 0.2, 0.3], 0.1)
    assert report["status"] == "DEVIATION_LIMIT_EXCEEDED"
    assert report["points_outside_tolerance"] == 2
    assert report["maximum_deviation_mm"] == pytest.approx(0.3)


@pytest.mark.parametrize("values,tolerance", [([], 0.1), ([float("nan")], 0.1), ([-0.1], 0.1), ([0.1], -1)])
def test_deviation_summary_rejects_invalid_inputs(values, tolerance):
    with pytest.raises(ValueError):
        summarize_deviation_distances(values, tolerance)
