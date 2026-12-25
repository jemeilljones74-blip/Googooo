# DL1.36 — DNA Walker Environmental Sensitivity

**Status:** DRAFT — computational sensitivity analysis  
**Date:** 2026-12-25

## Objective

Measure how changing one reaction's effective rate affects the modeled DNA-walker reaction sequence. This milestone builds on the DL1.35 serial continuous-time Markov model and keeps DNA-walker kinetics separate from kinesin protein-motor kinetics.

## Experimental design

The runner performs a one-factor-at-a-time sweep for one selected reaction. Each sweep must include multiplier 1.0 as the baseline. Other selected multipliers change only that reaction's rate; the remaining reaction rates, duration, initial condition, and seed set are held fixed.

Each condition uses the exact same unique integer seeds. This paired-seed design supports within-seed descriptive comparisons and reduces some Monte Carlo variation in comparisons; it does not establish statistical significance or eliminate all simulation variance.

The five reaction targets are:
- Initial attachment
- Foothold recognition
- Strand displacement
- Release
- Reattachment

## Mathematical formulation

For selected reaction (j), the condition-specific effective hazard is

\[
k_{j,\mathrm{eff}}=m_j k_{j,0},
\]

where (k_{j,0}) is the explicit baseline rate in s(^{-1}), and (m_j) is a dimensionless condition multiplier. Other reaction hazards remain at their supplied baseline values.

For a constant hazard over interval \(\Delta t\), the event probability is

\[
P_j(\Delta t)=1-\exp(-m_j k_{j,0}\Delta t).
\]

The runner repeats each condition over the same seed list and reports per-condition means, medians, 5th/95th percentiles, minima, and maxima. It also reports paired per-seed differences from multiplier 1.0.

## Outputs

The output includes the selected reaction, condition multipliers, seed set, trial count, summary metrics for all five transition counts plus completed cycles, total events, and abstract position, and paired differences from baseline.

Percentiles are descriptive sample summaries, not confidence intervals. The paired differences are model-output contrasts, not causal estimates about a real molecular system.

## Interpretation controls

- Only one reaction multiplier changes in a given sweep.
- The environment is constant throughout each individual trial.
- Rates and multipliers are explicit inputs; they are not inferred from molecular experiments.
- A higher transition count can reflect more opportunities to reach that state, not solely a direct effect on that reaction.
- Serial state order constrains downstream counts. Results must be interpreted alongside the full transition sequence and final state.
- No DNA sequence, toehold length, salt concentration, temperature, fuel concentration, geometry, diffusion coefficient, or free-energy landscape is represented by a multiplier unless a separate calibration establishes that mapping.

## Verification and next gate

Automated tests cover paired seed reuse, required baseline, selected-reaction isolation, paired differences, deterministic replay, invalid inputs, and summary integrity. Exact-head CI must pass before this milestone is considered verified.

Next, use primary experimental data to replace illustrative rate multipliers with condition-specific estimates for a clearly defined DNA walker design. Fit on a calibration subset, then evaluate held-out conditions. Keep all kinesin measurements outside the DNA-walker calibration set.

**Scientific status:** computational sensitivity framework only. No wet-lab experiment, calibrated prediction, autonomous adaptation, or new biological discovery is claimed.
