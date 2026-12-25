# DL1.20 — Attachment, Locomotion, and Adaptation State Model

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / computational architecture; synthetic inputs only.

## Objective
Create a reproducible, discrete-time state model that keeps three concerns distinct:
1. **Attachment:** transitions between attached and detached states.
2. **Locomotion:** discrete position increments only while attached.
3. **Adaptation:** a condition-gated policy switch that changes the step probability.

## Model contract
- Every probability is a dimensionless per-tick software parameter in [0, 1].
- A detached agent may reattach; a currently attached agent may detach or take a step.
- The adaptation policy is selected from a supplied condition value and threshold.
- Randomness is controlled by an explicit seed.
- The trace records each tick's state, position, condition, and selected policy.

## Interpretation boundaries
This is not molecular dynamics, a chemical-kinetics model, a physical DNA walker, or a biological prediction. The state variables are abstractions. Position is counted in model steps, not nanometres; no time calibration, energy accounting, or empirical parameter fit is implied. Synthetic condition values are for software verification only. Different molecular systems must not be pooled or treated as physically equivalent.

## Artifacts
- `tools/dl1_state_sim.py`: validated deterministic-seed state-transition simulator.
- `tests/test_dl1_state_sim.py`: six tests for reproducibility, event consistency, condition gating, disabled transitions, and invalid inputs.

## Next research gate
Before any empirical interpretation, define system-specific observables, source-traceable parameter ranges, uncertainty conventions, and independent validation data. Keep protein motors, artificial DNA walkers, and DNA polymer translocation as distinct model classes.
