# DL1.18 — Unified Molecular Movement Comparison Framework

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / evidence-organization framework; no biological validation or novelty claim.

## Purpose

Create one consistent set of questions for describing molecular movement without treating different machines as the same mechanism. The framework separates the moving object, its track or substrate, attachment, release, energy, directionality, measured movement, and continuation.

## Mechanism profile

Every evidence record should answer:

1. **What moves?** DNA polymer, synthetic DNA walker, protein motor, or a coupled construct.
2. **What is the reference substrate?** DNA contour, surface-bound track, microtubule, actin filament, nanopore, or other defined substrate.
3. **What attaches it?** Hybridization, motor-domain binding, covalent tether, confinement, or another reported interaction.
4. **What releases it?** Strand displacement, nucleotide-state transition, bond dissociation, environmental change, or a documented alternative.
5. **What supplies energy?** ATP/GTP hydrolysis, strand-exchange free energy, externally applied voltage/force, or another stated source. “Energy source” must not be inferred from motion alone.
6. **What sets direction?** Track polarity, sequence asymmetry, chemical/mechanical cycle, external field, or biased stochastic transitions.
7. **What is measured?** Step size, step rate, velocity, run length, processivity, contour translocation, center-of-mass displacement, or conformation change. These are separate observables.

## Comparability rules

A direct numeric comparison is allowed only when all of the following match or have been explicitly harmonized and documented:
- same observable definition;
- compatible units with an explicit conversion;
- same comparability group and system class;
- sufficiently matched experimental conditions;
- compatible measurement method and analysis basis;
- complete source and provenance metadata.

The initial software gate is intentionally stricter: exact observable, unit, group, system class, conditions, and method must match. It does not attempt automatic unit conversion or infer equivalence. Ineligible records remain side-by-side descriptions, not a leaderboard.

## Important non-equivalences

- A DNA walker moving along an immobilized track is not the same observable as a kinesin motor moving along a microtubule.
- A kinesin step size (nm per step) is not a DNA-walker stepping rate (s^-1).
- DNA polymer translocation through a nanopore is not automatically a DNA walker traversing a surface track.
- Run length/processivity is not velocity; a long run does not by itself imply fast movement.
- ATP-per-step coupling is not interchangeable with strand-displacement free energy.
- Conformation change (bending, folding, looping) does not establish net translation unless translation is separately measured.

## Software artifact

- `tools/dl1_movement_comparison.py`: metadata validation, mechanism profiles, and conservative direct-comparison eligibility.
- `tests/test_dl1_movement_comparison.py`: six tests covering provenance, matched comparisons, unlike DNA-walker/kinesin observables, condition mismatch, and unit mismatch.

## Research interpretation

The framework can organize published measurements and expose missing evidence. It cannot establish a new biological mechanism, predict a real molecular machine, or validate a design. Any future unified model must retain mechanism-specific state variables and coordinate frames; common labels are an indexing layer, not proof of shared physics.

## Next evidence gate

Populate records only from primary papers with exact source locations and assay conditions. Extract distributions, sample sizes, uncertainty definitions, and figure/table provenance before attempting any normalized comparison. Leave unavailable fields unknown rather than filling them by analogy.
