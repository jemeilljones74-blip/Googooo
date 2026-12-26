"""QS-001F.3 calibration and uncertainty utilities.

Fits a simple linear response to replicate standards, including zero-concentration
blanks. Intended for method development; use a validated calibration design and
matrix-matched standards before reporting real sample quantities.
"""
from __future__ import annotations
import math
from typing import Any, Iterable, Mapping


def _finite(name: str, value: Any, *, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    return value


def fit_linear_calibration(standards: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Fit response_rate = intercept + slope * concentration.

    Each record requires concentration, detected_counts, exposure_s.
    Include at least three blank replicates at concentration=0 and at least
    three distinct positive standard concentrations. Counts are treated as
    observed values; detector corrections are not silently applied.
    """
    rows = []
    for i, row in enumerate(standards):
        if not isinstance(row, Mapping):
            raise ValueError(f"standard {i} must be a mapping")
        c = _finite(f"standard {i} concentration", row.get("concentration"), minimum=0)
        counts = _finite(f"standard {i} detected_counts", row.get("detected_counts"), minimum=0)
        exposure = _finite(f"standard {i} exposure_s", row.get("exposure_s"), minimum=1e-15)
        if not float(counts).is_integer():
            raise ValueError("detected_counts must be integer-valued")
        rows.append((c, counts / exposure))
    blanks = [rate for c, rate in rows if c == 0]
    positive_levels = sorted({c for c, _ in rows if c > 0})
    if len(blanks) < 3:
        raise ValueError("at least three blank replicates are required")
    if len(positive_levels) < 3:
        raise ValueError("at least three distinct positive standard levels are required")
    xs = [c for c, _ in rows]
    ys = [r for _, r in rows]
    xbar, ybar = sum(xs)/len(xs), sum(ys)/len(ys)
    sxx = sum((x-xbar)**2 for x in xs)
    if sxx <= 0:
        raise ValueError("standards must span multiple concentrations")
    slope = sum((x-xbar)*(y-ybar) for x,y in zip(xs,ys))/sxx
    intercept = ybar - slope*xbar
    if slope <= 0:
        raise ValueError("calibration slope must be positive")
    residuals = [y-(intercept+slope*x) for x,y in zip(xs,ys)]
    dof = len(xs)-2
    residual_sd = math.sqrt(sum(r*r for r in residuals)/dof)
    ss_tot = sum((y-ybar)**2 for y in ys)
    r_squared = 1.0 - sum(r*r for r in residuals)/ss_tot if ss_tot > 0 else 1.0
    blank_mean = sum(blanks)/len(blanks)
    blank_sd = math.sqrt(sum((r-blank_mean)**2 for r in blanks)/(len(blanks)-1))
    return {
        "model": "linear_response_rate_vs_concentration",
        "equation": "response_rate = intercept + slope * concentration",
        "units": {"response_rate": "detected_counts_per_second", "concentration": "user_defined"},
        "replicate_count": len(rows),
        "blank_replicates": len(blanks),
        "positive_standard_levels": positive_levels,
        "fit": {"slope": slope, "intercept": intercept, "r_squared": r_squared,
                "residual_standard_deviation": residual_sd, "degrees_of_freedom": dof},
        "blank": {"mean_rate": blank_mean, "standard_deviation_rate": blank_sd},
        "estimated_limits": {
            "lod_concentration": 3.0*blank_sd/slope,
            "loq_concentration": 10.0*blank_sd/slope,
            "basis": "3x and 10x blank standard deviation divided by fitted slope; screening estimates only"
        },
        "limitations": [
            "linear model only; inspect residuals and verify the validated working range",
            "no dark-count, dead-time, pile-up, or detector-efficiency correction",
            "no matrix-effect or recovery correction",
            "LOD/LOQ formulas are screening estimates, not a validated method detection limit",
            "uncertainty excludes standard preparation, dilution, sampling, and model-selection components"
        ]
    }


def estimate_sample_concentration(calibration: Mapping[str, Any], *, detected_counts: int,
                                  exposure_s: float, replicate_count: int = 1) -> dict[str, Any]:
    """Estimate concentration from a fitted curve and report limited uncertainty."""
    if not isinstance(calibration, Mapping) or calibration.get("model") != "linear_response_rate_vs_concentration":
        raise ValueError("a QS-001F linear calibration result is required")
    if isinstance(detected_counts, bool) or not isinstance(detected_counts, int) or detected_counts < 0:
        raise ValueError("detected_counts must be a non-negative integer")
    exposure = _finite("exposure_s", exposure_s, minimum=1e-15)
    if isinstance(replicate_count, bool) or not isinstance(replicate_count, int) or replicate_count < 1:
        raise ValueError("replicate_count must be a positive integer")
    fit = calibration.get("fit", {})
    slope = _finite("slope", fit.get("slope"), minimum=1e-15)
    intercept = _finite("intercept", fit.get("intercept"))
    residual_sd = _finite("residual_standard_deviation", fit.get("residual_standard_deviation"), minimum=0)
    rate = detected_counts/exposure
    raw = (rate-intercept)/slope
    estimate = max(0.0, raw)
    # Approximate standard error combines Poisson count noise and calibration residual scatter.
    poisson_rate_sd = math.sqrt(detected_counts)/exposure
    response_sd = math.sqrt(poisson_rate_sd**2 + residual_sd**2)
    concentration_se = response_sd/slope/math.sqrt(replicate_count)
    lod = calibration.get("estimated_limits", {}).get("lod_concentration")
    below_lod = isinstance(lod, (int,float)) and estimate < lod
    return {
        "estimated_concentration": estimate,
        "unclipped_estimate": raw,
        "response_rate_counts_per_second": rate,
        "approximate_standard_error": concentration_se,
        "approximate_95_percent_interval": [max(0.0, estimate-1.96*concentration_se), estimate+1.96*concentration_se],
        "below_screening_lod": below_lod,
        "measurement_status": "below_screening_lod" if below_lod else "calibration_based_estimate",
        "limitations": [
            "approximate interval only; not a full inverse-calibration prediction interval",
            "assumes independent Poisson counting and a valid linear calibration",
            "sample matrix, recovery, dilution, and detector corrections are not included"
        ]
    }
