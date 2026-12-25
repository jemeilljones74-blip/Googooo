# DL1.35 — DNA Walker Reaction & Adaptation Engine

**Status:** DRAFT — computational research scaffold  
**Date:** 2026-12-25

## Objective

Implement a mechanism-specific, reproducible reaction-state model for a synthetic DNA walker. Keep this track separate from the kinesin protein-motor model introduced in DL1.32. The two tracks may share abstract questions (attachment, directional progress, detachment, energy/chemical input, and response to conditions), but their rate constants, state definitions, observables, and validation data are not interchangeable.

## Reaction sequence

The engine represents a serial cycle:

1. **Initial attachment:** detached walker binds to its starting foothold.
2. **Second foothold recognition:** attached walker recognizes the next compatible site.
3. **Strand displacement:** a lumped strand-displacement transition changes the walker to a displaced state.
4. **Release:** the prior foothold is released.
5. **Reattachment:** the walker binds at the next abstract position and advances the position counter by one step.

After reattachment, the cycle repeats through foothold recognition. The initial attachment reaction is used only for the first binding event; later binding events use the reattachment rate.

## Mathematical model

For the currently enabled reaction (j), the effective first-order propensity is

\[
k_{j,\mathrm{eff}}(t)=k_{j,0}\,m_j(c(t)),
\]

where (k_{j,0}\) is a user-supplied rate in s(^{-1}), and (m_j(c(t))\) is a user-supplied, dimensionless environmental multiplier. The environment is piecewise constant and externally scheduled.

For a constant rate over interval \(\Delta t\), the event probability is

\[
P(\text{event in }\Delta t)=1-e^{-k_{j,\mathrm{eff}}\Delta t}.
\]

The simulator samples exponential waiting times and advances the schedule at condition-change boundaries. This is a serial continuous-time Markov chain with one enabled reaction at a time, not a full multi-species chemical reaction network.

## Environment and adaptation boundary

A schedule can change one or more reaction multipliers at specified times. This permits controlled tests of how a prescribed condition changes transition waiting times and event frequencies. It does **not** infer a response, learn a policy, or autonomously adapt. The environmental response is only as meaningful as the supplied multipliers and rate constants.

A zero multiplier blocks that reaction while the condition remains active. A multiplier of one leaves the baseline rate unchanged. Multipliers greater than one accelerate the modeled hazard. These are sensitivity controls, not claims about any particular salt concentration, temperature, fuel concentration, sequence design, or molecular mechanism.

## Outputs

The engine records per-event time, reaction name, state before/after, active environment label, effective rate, and abstract track position. Summary outputs include transition counts, completed reattachment cycles, final state, and net abstract displacement.

## Verification

The automated tests cover the full reaction ordering, initial attachment behavior, deterministic seeded replay, environmental switching, blocked transitions, exponential event probability, zero-duration behavior, and invalid inputs. CI status must be checked on the exact resulting branch head.

## Scientific limits and next evidence gate

- All reaction rates and condition multipliers are explicit inputs; none are fitted from primary-study data in this milestone.
- Strand displacement is lumped into one state transition; toehold binding, branch migration, product release, and sequence-dependent free-energy landscapes are not resolved.
- The model omits explicit DNA sequence, walker geometry, multiple footholds, competing walkers, diffusion, steric effects, thermal fluctuations beyond exponential waiting times, and detailed mass balance.
- The one-step position increment on reattachment is a bookkeeping convention, not universal behavior across DNA walker designs.
- The model is not molecular dynamics, not a validated biochemical kinetics model, and not a claim of biological discovery.
- No wet-lab experiment, calibrated prediction, or independent biological validation is claimed.

**Next validation gate:** extract reaction-specific observables and complete assay metadata from primary DNA-walker studies; define a design-specific state diagram; fit only to a designated calibration subset; compare against held-out conditions and report uncertainty without pooling kinesin data into the DNA-walker fit.
