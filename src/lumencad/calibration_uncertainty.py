from __future__ import annotations

import math


def propagate_scale_uncertainty(
    reference_mm: float,
    reference_pixels: float,
    reference_standard_uncertainty_mm: float,
    pixel_standard_uncertainty_px: float,
    coverage_factor: float = 2.0,
) -> dict:
    """Propagate independent reference-length and pixel-span standard uncertainties."""
    values = (reference_mm, reference_pixels, reference_standard_uncertainty_mm,
              pixel_standard_uncertainty_px, coverage_factor)
    if not all(math.isfinite(float(v)) for v in values):
        raise ValueError("Calibration inputs must be finite")
    if reference_mm <= 0 or reference_pixels <= 0:
        raise ValueError("Reference lengths must be positive")
    if reference_standard_uncertainty_mm < 0 or pixel_standard_uncertainty_px < 0:
        raise ValueError("Standard uncertainties cannot be negative")
    if coverage_factor <= 0:
        raise ValueError("coverage_factor must be positive")
    scale = reference_mm / reference_pixels
    relative_standard = math.hypot(
        reference_standard_uncertainty_mm / reference_mm,
        pixel_standard_uncertainty_px / reference_pixels,
    )
    standard = scale * relative_standard
    expanded = coverage_factor * standard
    return {
        "scale_mm_per_px": scale,
        "standard_uncertainty_mm_per_px": standard,
        "expanded_uncertainty_mm_per_px": expanded,
        "coverage_factor": coverage_factor,
        "relative_standard_uncertainty": relative_standard,
        "assumption": "Independent input uncertainties; covariance not modeled.",
    }


def evaluate_tolerance(measured: float, nominal: float, bilateral_tolerance: float,
                       expanded_uncertainty: float = 0.0) -> dict:
    """Apply a conservative guard band: |error| + expanded uncertainty <= tolerance."""
    values = (measured, nominal, bilateral_tolerance, expanded_uncertainty)
    if not all(math.isfinite(float(v)) for v in values):
        raise ValueError("Tolerance inputs must be finite")
    if bilateral_tolerance < 0 or expanded_uncertainty < 0:
        raise ValueError("Tolerance and uncertainty must be non-negative")
    error = abs(measured - nominal)
    guarded = error + expanded_uncertainty
    return {
        "absolute_error": error,
        "expanded_uncertainty": expanded_uncertainty,
        "acceptance_tolerance": bilateral_tolerance,
        "guarded_error": guarded,
        "within_tolerance_with_guard_band": guarded <= bilateral_tolerance,
        "decision_rule": "absolute_error + expanded_uncertainty <= bilateral_tolerance",
    }


def propagate_dimension_uncertainty(scale_result: dict, target_pixels: float,
                                    target_pixel_standard_uncertainty_px: float) -> dict:
    """Propagate scale uncertainty and the separately measured feature pixel span."""
    import math
    scale = float(scale_result["scale_mm_per_px"])
    scale_u = float(scale_result["expanded_uncertainty_mm_per_px"])
    if not all(math.isfinite(v) for v in (scale, scale_u, target_pixels, target_pixel_standard_uncertainty_px)):
        raise ValueError("Dimension uncertainty inputs must be finite")
    if target_pixels <= 0 or target_pixel_standard_uncertainty_px < 0:
        raise ValueError("Target pixel span must be positive and its uncertainty non-negative")
    expanded = math.hypot(target_pixels * scale_u,
                          scale * target_pixel_standard_uncertainty_px)
    return {
        "target_pixels": target_pixels,
        "target_pixel_standard_uncertainty_px": target_pixel_standard_uncertainty_px,
        "expanded_dimension_uncertainty_mm": expanded,
        "assumption": "Scale and target-span uncertainties treated as independent.",
    }
