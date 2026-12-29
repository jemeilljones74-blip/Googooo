# DL1.32 — Stochastic Molecular Movement

**Date:** 2026-12-25  
**Research owner:** Jemeill Llamar Jones  
**Status:** Parameterized computational model; not calibrated or biologically validated.

## Objective

Introduce a separate continuous-time stochastic stepping model inspired by conventional kinesin-1. This model is independent of the DL1 graph-navigation engine and does not change earlier milestones.

## State and transitions

The minimal state is motor position (x) and attachment state (A\in\{0,1\}). While detached, attachment occurs at supplied rate (k_{on}). While attached, forward stepping, backward stepping, and detachment occur at supplied rates. Each transition is sampled by the Gillespie direct method.

ATP dependence is represented by a Michaelis-style saturation factor:

\[
f([ATP])=\frac{[ATP]}{K_M+[ATP]}
\]

The effective stepping rates use a declared symmetric transition-state load approximation:

\[
k_+(F)=k_{+,0} f([ATP])e^{-Fd/(2k_BT)},\qquad
k_-(F)=k_{-,0} f([ATP])e^{+Fd/(2k_BT)}.
\]

Here (d) is the supplied step length, (F) is opposing load, and (k_BT) is a supplied thermal-energy scale. The rates (k_{+,0}), (k_{-,0}), (k_{on}), and (k_{off}) are independent model inputs. The model does not infer these rates from the DL1.31 registry.

## Explicit assumptions

- A single motor is represented by one position and one binary attachment state.
- The track is one-dimensional and unbounded.
- Forward/backward stepping is Poissonian conditional on the current state.
- The ATP saturation term is phenomenological, not a complete nucleotide-state cycle.
- One ATP is counted per forward or backward step as a simplifying assumption, not a validated coupling rule for every event or condition.
- Load modifies rates through a symmetric transition-state factor. This is not a complete kinesin force-velocity model and does not capture directional gating, two-head coordination, elastic linker mechanics, or load-dependent detachment.
- Detached motors may reattach only when a nonzero attachment rate is supplied.
- Inputs are user-specified; default values are software demonstration settings, not measured calibration values.

## Outputs

The simulator returns event timestamps, forward/backward step counts, attachment/detachment counts, displacement, terminal attachment state, model ATP count, and effective rates. Explicit seeds make runs reproducible.

## Verification

Nine tests cover seeded reproducibility, zero duration, zero stepping rates, ATP accounting, reattachment, ATP gating, invalid inputs, qualitative load-rate response, and displacement arithmetic.

## Validation plan

1. Extract condition-matched step/dwell data from one specified kinesin-1 construct and assay.
2. Fit only identifiable rates using a training subset; preserve uncertainty and parameter covariance.
3. Compare predicted dwell-time distributions and velocity-versus-ATP behavior with held-out measurements.
4. Validate force response separately against data collected under matching load geometry and temperature.
5. Report model failure where the simplified transition structure cannot reproduce observed behavior; add two-head/nucleotide states only with evidence.

## Interpretation boundary

This is a minimal stochastic model, not molecular dynamics. Its Gillespie event randomness is not itself a simulation of solvent atoms or thermal trajectories. It is not a validated kinesin mechanism, DNA walker model, quantum tunneling simulation, or physical energy meter. No biological prediction or new experimental discovery is claimed.
