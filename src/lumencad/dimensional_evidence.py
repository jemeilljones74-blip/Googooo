"""Evidence-fused image calibration with cross-checks and explicit release gates.

This module never upgrades user-entered dimensions to independently verified facts.
"""
from __future__ import annotations

from statistics import median
from typing import Iterable


def solve_dimensional_evidence(
    references: Iterable[dict],
    *,
    anisotropy_limit: float = 0.02,
    agreement_limit: float = 0.02,
) -> dict:
    """Solve image scale from >=2 measured references and report disagreement.

    Each reference: {pixel_length, length_mm, axis: 'x'|'y'|'any',
    label, independently_verified}. 'any' participates in the isotropic pool.
    At least two references are required. A result is only a candidate unless
    independent verification is explicitly recorded for every reference.
    """
    items = list(references)
    if len(items) < 2:
        raise ValueError("At least two independent reference spans are required")
    if not 0 < anisotropy_limit < 1 or not 0 < agreement_limit < 1:
        raise ValueError("Agreement limits must be between zero and one")
    ratios = []
    for i, item in enumerate(items):
        px = float(item["pixel_length"])
        mm = float(item["length_mm"])
        axis = item.get("axis", "any")
        if axis not in ("x", "y", "any"):
            raise ValueError(f"Reference {i}: axis must be x, y, or any")
        if not (px > 0 and mm > 0):
            raise ValueError(f"Reference {i}: lengths must be positive")
        if not (px < float("inf") and mm < float("inf")):
            raise ValueError(f"Reference {i}: lengths must be finite")
        ratios.append({**item, "scale": mm / px, "axis": axis})

    x = [r["scale"] for r in ratios if r["axis"] == "x"]
    y = [r["scale"] for r in ratios if r["axis"] == "y"]
    all_scales = [r["scale"] for r in ratios]
    sx = median(x) if x else None
    sy = median(y) if y else None
    scale = median(all_scales)
    spread = (max(all_scales) - min(all_scales)) / scale
    anisotropy = (abs(sx - sy) / median([sx, sy])) if sx and sy else None

    # Leave-one-out residuals expose a single inconsistent reference.
    loo = []
    if len(all_scales) >= 3:
        for i, value in enumerate(all_scales):
            peers = all_scales[:i] + all_scales[i + 1:]
            peer_scale = median(peers)
            loo.append({
                "label": ratios[i].get("label", f"reference_{i+1}"),
                "relative_error": abs(value - peer_scale) / peer_scale,
            })
    max_loo = max((v["relative_error"] for v in loo), default=0.0)
    perspective_warning = anisotropy is not None and anisotropy > anisotropy_limit
    disagreement = spread > agreement_limit or max_loo > agreement_limit
    verified = all(bool(r.get("independently_verified", False)) for r in ratios)
    status = "REVIEW_REQUIRED" if perspective_warning or disagreement else "CANDIDATE_SCALE"
    if verified and status == "CANDIDATE_SCALE":
        status = "INDEPENDENTLY_VERIFIED_REFERENCES"
    return {
        "method": "evidence_fusion_median_scale",
        "scale_mm_per_px": scale,
        "axis_scale_x_mm_per_px": sx,
        "axis_scale_y_mm_per_px": sy,
        "relative_reference_spread": spread,
        "axis_anisotropy": anisotropy,
        "leave_one_out_checks": loo,
        "status": status,
        "release_gate": "BLOCKED" if status != "INDEPENDENTLY_VERIFIED_REFERENCES" else "METROLOGY_REVIEW_REQUIRED",
        "reference_count": len(ratios),
        "all_references_independently_verified": verified,
        "limitations": [
            "Scale fusion does not recover hidden geometry.",
            "A planar single-view image cannot establish depth.",
            "Independent verification requires traceable measurements outside this image.",
            "Perspective, lens distortion, and non-planarity require separate correction.",
        ],
    }
