# DL1.21 — Parameter Sensitivity and Uncertainty Mapping

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / computational diagnostics; no biological dataset or uncertainty distributions supplied.

## Purpose
Measure how supplied model outputs change when one declared input parameter is perturbed at a time. This identifies influential parameters within a particular model, baseline, and perturbation design; it does not establish biological causation.

## Inputs
- Baseline parameter values and baseline output metrics.
- One perturbation scenario per parameter, with a changed parameter value and a complete matching output vector.
- Scenario IDs for traceability.

The software enforces an output-key match and one-at-a-time uniqueness in a single analysis batch. Parameters and outputs are numeric; the calling experiment must document units, model version, random seed, and whether stochastic replicates were averaged.

## Diagnostics
For parameter (p) and output (y), report:
- absolute output change: (|y_{perturbed}-y_{baseline}|);
- signed output change;
- local elasticity when both baselines are nonzero:
  [
  E_{p,y}=\frac{(y_1-y_0)/y_0}{(p_1-p_0)/p_0}.
  ]
- descriptive parameter ranking by summed absolute output changes.

The summed absolute-change ranking is scale-dependent. It must not be used across outputs with different units or scales unless they are normalized using a declared, justified method. Elasticity is undefined where a baseline is zero and is returned as null.

## Uncertainty boundary
This milestone does not perform probabilistic uncertainty propagation, confidence intervals, global sensitivity analysis, or parameter fitting. Those require defined input distributions, dependence/covariance assumptions, repeated runs, and a declared output uncertainty method. The report must preserve those as future work rather than implying that a local perturbation sweep answers them.

## Mechanism separation
Run sensitivity analyses separately for synthetic DNA walkers, protein motors, and DNA polymer translocation. Similar variable names do not make mechanisms interchangeable. Do not compare raw output changes across system classes.

## Artifacts
- `tools/dl1_sensitivity.py`: validated one-at-a-time sensitivity calculations.
- `tests/test_dl1_sensitivity.py`: six tests for arithmetic, ranking, schema, duplicate parameter, unknown parameter, and zero-baseline handling.

## Interpretation
The output is a property of the supplied model and scenario design. It is not a measurement of a real molecular system, a discovery of a biological control variable, or proof of a new locomotion mechanism.
