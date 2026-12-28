"""Multi-reference scale calibration for a single rectified planar image."""
from __future__ import annotations

import math
from typing import Mapping, Sequence


def calibrate_from_multiple_references(
    references: Sequence[Mapping[str, float]],
    maximum_relative_spread: float = 0.02,
) -> dict:
    """Combine independent same-plane spans and flag inconsistent references.

    Each reference requires positive finite pixel_length and length_mm values.
    The aggregate scale is total physical length / total pixel length. This
    ratio is reported only as a user-supplied calibration, never as verified.
    """
    if not isinstance(references, (list, tuple)) or len(references) < 2 or len(references) > 100:
        raise ValueError("provide between 2 and 100 reference spans")
    if isinstance(maximum_relative_spread, bool) or not math.isfinite(float(maximum_relative_spread)) or not 0 < maximum_relative_spread <= 0.25:
        raise ValueError("maximum_relative_spread must be greater than 0 and at most 0.25")
    spans = []
    for index, reference in enumerate(references):
        if not isinstance(reference, Mapping):
            raise ValueError("each reference must be an object")
        px = reference.get("pixel_length")
        mm = reference.get("length_mm")
        if isinstance(px, bool) or isinstance(mm, bool):
            raise ValueError("reference lengths must be numeric")
        try:
            px, mm = float(px), float(mm)
        except (TypeError, ValueError):
            raise ValueError("each reference needs numeric pixel_length and length_mm")
        if not math.isfinite(px) or not math.isfinite(mm) or px <= 0 or mm <= 0:
            raise ValueError("reference lengths must be positive and finite")
        spans.append({"index": index, "pixel_length": px, "length_mm": mm, "scale_mm_per_px": mm / px})
    aggregate = sum(x["length_mm"] for x in spans) / sum(x["pixel_length"] for x in spans)
    deviations = [abs(x["scale_mm_per_px"] - aggregate) / aggregate for x in spans]
    max_deviation = max(deviations)
    return {
        "status": "consistent_user_supplied_references" if max_deviation <= maximum_relative_spread else "reference_disagreement_review_required",
        "mm_per_pixel": aggregate,
        "reference_count": len(spans),
        "references": spans,
        "maximum_relative_spread": maximum_relative_spread,
        "observed_maximum_relative_deviation": max_deviation,
        "references_consistent": max_deviation <= maximum_relative_spread,
        "scale_is_independently_verified": False,
        "uncertainty": None,
        "limitations": [
            "All reference spans must lie on the same rectified plane.",
            "Reference lengths are user supplied and are not independently verified.",
            "This consistency check is not a substitute for traceable measurement uncertainty.",
        ],
    }
