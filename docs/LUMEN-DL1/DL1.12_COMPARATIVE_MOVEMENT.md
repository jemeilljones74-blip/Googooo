# DL1.12 — Paired Comparative Movement Strategies

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / computational research milestone  
**Mission:** CREATE. DISCOVER. IMPROVE. CONTRIBUTE.

## Purpose

DL1.12 adds a reproducible comparison of three explicitly prescribed movement
rules under the same dimensionless controls and paired random seeds:

1. **Baseline:** fixed forward and backward movement probabilities.
2. **Attachment-gated:** forward movement is permitted only on ticks where the
   abstract attachment state is present.
3. **Environment-responsive:** a fixed probability adjustment is applied after
   the midpoint of the run. This is a programmed rule, not autonomous learning.

Each replicate records forward steps, backward steps, pauses, net displacement
proxy, and attachment occupancy. The paired-difference function compares each
strategy with the baseline on the same metric and seed.

## Reproducibility and controls

- Every strategy for a given seed restarts the same pseudorandom stream.
- Each tick consumes the movement draw and attachment draw in the same order.
- The input seed list, trial count, controls, strategy names, and per-replicate
  metrics are preserved in the result.
- Duplicate seeds, invalid probabilities, nonpositive trials, and missing paired
  replicates are rejected.
- Differences are calculated per seed; users should inspect the full replicate
  distribution rather than treating one run as a general result.

## Interpretation limits

This is a dimensionless illustrative software model. It is not molecular
dynamics, a model of a particular DNA walker or protein motor, calibrated
biochemical kinetics, a claim of quantum tunneling, or evidence of biological
locomotion. The attachment state is a simplified Bernoulli control and is not
a measured molecular bond. The environment-responsive strategy is a prescribed
parameter change, not adaptive intelligence or learning. No physical,
biological, or manufacturing validation is claimed.

## Verification

Tests cover deterministic replay, paired strategy/seed coverage, exact paired
differences, prescribed-rule labeling, invalid controls, and missing replicates.
CI status must be recorded against the exact commit that includes code, tests,
documentation, and the milestone-register update.
