# DL1.19 — Quantitative Mechanism Calibration Diagnostics

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / computational evaluation utility; no biological calibration dataset included.

## Objective

Provide a reproducible way to compare model predictions with independently sourced observations when—and only when—the pairs refer to the same observable, units, system class, and comparability group. This milestone creates diagnostic software, not a calibrated molecular model.

## Required matched-pair record

Each pair includes:
- stable pair ID;
- system class and observable;
- unit and comparability group;
- observed value and model-predicted value;
- uncertainty for each value (standard deviations, if that is the source's stated convention);
- primary source identifier.

At least two matched pairs are required. Pairs with different observables, units, system classes, or comparability groups cannot be pooled. Negative uncertainties and missing provenance are rejected.

## Reported diagnostics

For residuals (r_i = hat y_i-y_i):
- Mean bias: average residual.
- MAE: average absolute residual.
- RMSE: square root of average squared residual.
- Maximum absolute error.
- Standardized residual using combined stated uncertainty, when nonzero:
  (z_i = r_i / \sqrt{\sigma_{obs,i}^2+\sigma_{pred,i}^2}).
- Fraction of pairs with (|z_i|\leq 1), reported descriptively—not as a formal coverage guarantee.

The implementation does not fit parameters, select a preferred mechanism, or infer a biological law. The uncertainty calculation assumes independent reported uncertainties for this descriptive diagnostic; correlated errors require a separate covariance model.

## Interpretation limits

1. Calibration is specific to the measured observable and conditions.
2. A good fit on a small or selected dataset does not establish predictive validity.
3. A model prediction is never relabeled as an experimental observation.
4. Synthetic test fixtures are software tests, not biological data.
5. No DL1 biological dataset is currently marked calibrated. Full-text extraction and independent validation remain prerequisites.

## Artifacts

- `tools/dl1_calibration.py`: matched-pair validation and diagnostic calculations.
- `tests/test_dl1_calibration.py`: six tests for known diagnostics, sample-size gate, observable mismatch, uncertainty validity, zero-uncertainty handling, and comparability-group separation.

## Next gate

Populate matched pairs only after the primary-paper values, uncertainty definitions, and model output are traceably aligned. Then use a held-out source or independent experiment to test predictive performance.
