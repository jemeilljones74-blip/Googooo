# LUMEN QS-001F.3 — Calibration & Uncertainty Engine

**Program owner / originator:** Jemeill Llamar Jones  
**Status:** Implementation and tests committed; workflow result pending.  
**Branch:** `research/lumen-qs-001f-photon-signature-imaging`

## Purpose

This module establishes a transparent calibration path between measured detector counts and a user-defined sample quantity. It requires blank replicates and multiple known standards. It does not treat raw photon counts as concentration.

## Implemented

- Linear response-rate calibration using counts divided by exposure time.
- Blank mean and sample standard deviation.
- Slope, intercept, residual standard deviation, degrees of freedom, and R-squared.
- Screening LOD = 3 × blank standard deviation / slope.
- Screening LOQ = 10 × blank standard deviation / slope.
- Sample estimate from a measured count total and exposure time.
- Approximate uncertainty interval combining Poisson count noise and calibration residual scatter.
- Input validation and explicit limitations.

## Input schema

Each standard contains `concentration`, `detected_counts`, and `exposure_s`. Include at least three blank replicates and three distinct positive standard levels. Concentration units are user-defined and must be consistent across standards and samples.

## API

```python
from tools.lumen_qs001f_calibration import (
    fit_linear_calibration, estimate_sample_concentration
)

cal = fit_linear_calibration(standards)
sample = estimate_sample_concentration(
    cal, detected_counts=sample_counts, exposure_s=sample_exposure_s
)
```

## Scientific boundaries

The fitted curve is linear and must be checked for residual structure, working range, matrix effects, and recovery. LOD/LOQ values are screening estimates only, not validated analytical-method limits. The approximate sample interval is not a complete inverse-calibration prediction interval and excludes preparation, dilution, sampling, detector efficiency, dark counts, dead time, and model-selection uncertainty.

Before reporting real micro-quantity results, the method needs traceable standards, matrix-matched blanks, detector linearity and efficiency characterization, replicate precision studies, recovery experiments, and independent validation. The software reports estimates only when supplied with an appropriate calibration; it does not itself certify the calibration.

## Tests

Tests cover fit behavior, estimated limits, sample estimates, missing blank/standard coverage, nonpositive response slope, and invalid sample counts. Test execution is not claimed until the automated workflow reports a result.
