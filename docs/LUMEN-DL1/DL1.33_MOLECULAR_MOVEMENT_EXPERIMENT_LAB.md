# DL1.33 — Molecular Movement Experiment Lab

**Date:** 2026-12-25  
**Model dependency:** DL1.32 Gillespie continuous-time Markov motor model

## Purpose

DL1.33 adds a repeatable experiment harness around DL1.32. It evaluates declared Cartesian parameter grids, applies the same explicit seed set to every grid cell, retains every trial record, and reports descriptive distributions. It is an experiment-management and analysis layer, not a new motor mechanism.

## Parameters and outputs

Any DL1.32 simulation argument can be supplied as a fixed base parameter or varied as a grid dimension. The first intended investigations are:

- ATP concentration (atp_uM) and the model's ATP saturation term;
- opposing load (load_pN) and the model's phenomenological load-dependent forward/backward rates;
- attachment and detachment rates (attach_rate_s, detach_rate_s);
- combinations of the above, with duration and all other assumptions held explicit.

Each cell preserves the input values, seed, net displacement, final position, forward/backward step counts, event count, modeled ATP count, attachment/detachment counts, and final attachment state. Numeric outcomes receive n, mean, median, minimum, maximum, and interpolated 5th/95th percentiles. Raw replicate results are retained so summaries can be audited.

## Reproducibility and interpretation

- Every cell uses the same declared unique integer seed list. This supports repeatable comparisons but does not guarantee statistically independent physical experiments.
- The Cartesian grid is explicit and fully retained in output.
- Percentiles are descriptive empirical quantiles, not confidence intervals.
- The model's rates are still user-supplied inputs; DL1.33 does not fit them to the DL1.31 literature registry.
- ATP-per-step, one-state attachment, and the symmetric load factor remain DL1.32 simplifications.
- A monotonic relationship in a sweep is a property of this model and tested parameter range, not proof of the corresponding biological law.
- No matched-condition experimental dataset has yet been extracted and held out for validation. No biological calibration, new biological discovery, wet-lab experiment, molecular-dynamics simulation, or manufacturing readiness is claimed.

## Verification

The automated tests cover grid cardinality, exact seeded replay, shared seed sets, summary ordering/counts, single-replicate handling, invalid grids/seeds, and propagation of invalid simulator inputs.

## Next evidence gate

Before quantitative biological comparison, extract condition-matched measurements from primary studies, including construct, assay geometry, ATP conditions, temperature, load protocol, sample size, uncertainty, and exact observable definitions. Keep incompatible studies separate and reserve independent observations for validation rather than fitting and scoring on the same data.
