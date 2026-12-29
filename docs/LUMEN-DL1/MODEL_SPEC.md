# LUMEN-DL1 Model Specification — Version 0.2

## Objective

Compare four distinct movement classes with a transparent stochastic model. This is an abstract systems model, not molecular dynamics, not a biochemical kinetics model, and not a predictor of real DNA/protein behavior.

## Coordinate and state definitions

- x: displacement coordinate in model units.
- F, B: forward and backward step counts.
- q: attachment state for a track walker (attached/detached).
- c: conformational state for shape-coupled motion.
- m: active movement mode.
- E: dimensionless energy-input proxy. It is not ATP count or a physical energy measurement.

## Mode definitions

1. **Polymer translocation:** biased displacement under a specified external-drive abstraction. Real nanopore DNA translocation is commonly electrophoretically driven; the model omits polymer tension, hydrodynamics, electrolyte ions, and pore geometry.
2. **DNA track walker:** persistent two-foot attachment state; a detachment event temporarily pauses movement. This abstraction does not resolve base-pair kinetics or strand-displacement chemistry.
3. **Protein motor:** motor-step, backstep, and pause outcomes. The model does not resolve ATP binding/hydrolysis cycles or protein structure.
4. **Shape-coupled:** persistent conformational state changes; only selected transitions are coupled to displacement. This is a hypothetical coupling abstraction, not a claim that DNA folds itself into a motor.
5. **Adaptive controller:** selects a mode from an abstract environment. Mode selection is a software policy, not biological intelligence.

## Required outputs

- net displacement;
- average displacement per simulation tick;
- directional bias among nonzero steps;
- forward and backward counts;
- detachment count;
- dimensionless energy proxy;
- number of adaptive mode switches.

## Interpretation constraints

- Do not compare dimensionless outputs to experimental velocities without a calibrated mapping.
- Do not infer physical energy efficiency from the energy proxy.
- Do not equate a protein's motion along DNA with DNA's own displacement.
- Do not call pathway navigation “quantum tunneling” unless quantum transport is directly modeled and supported.
- Any model extension must identify missing physics and add validation tests before biological interpretation.

## Verification requirements

- deterministic output for a fixed random seed;
- probability bounds and nonnegative counts;
- state persistence across simulation ticks;
- mode-switch behavior checked separately from locomotion performance;
- sensitivity analysis before selecting a preferred architecture.
