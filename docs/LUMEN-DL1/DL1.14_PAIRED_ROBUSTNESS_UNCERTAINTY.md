# DL1.14 — Paired Robustness Uncertainty Analysis

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / computational research milestone

## Objective
DL1.14 adds deterministic percentile-bootstrap summaries for the paired per-seed
movement differences produced by DL1.13. It preserves control-cell and strategy
separation and reports the number of paired seeds, mean and median difference,
observed minimum and maximum, sign consistency, and a 95% percentile interval
when at least two paired seeds are available.

## Reproducibility
- Bootstrap resampling uses an explicit seed and resample count.
- The analysis derives separate deterministic bootstrap seeds for each control
  cell and strategy.
- A single paired seed produces descriptive point summaries but no interval.
- Empty, non-finite, or invalid inputs are rejected.

## Interpretation
The interval describes resampling variation in the supplied paired seed
differences only. It is not a calibrated biological confidence interval, does
not imply population-level coverage, and cannot establish causal or biological
validity. All underlying controls and movement outputs remain dimensionless
illustrative software quantities.

## Acceptance tests
Known summary values and deterministic replay; single-seed interval suppression;
cell/strategy separation; rejection of empty, non-finite, and invalid inputs.
