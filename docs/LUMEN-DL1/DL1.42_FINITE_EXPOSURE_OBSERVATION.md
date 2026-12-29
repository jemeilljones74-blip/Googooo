# DL1.42 — Finite-Exposure Observation Engine

**Status:** DRAFT / implementation committed; exact-head CI pending  
**Date:** 2026-12-25  
**Program owner and originator:** Jemeill Llamar Jones

## Objective
Extend DL1.41's right-continuous point-sampled categorical output with finite-exposure observation. One exposure window can contain multiple hidden-state categories, so an instantaneous sample can miss transitions within the window.

## Implementation
- Integrates dwell time in each qualitative category over every exposure window.
- Reports occupancy duration and occupancy fraction per category.
- Reports the dominant occupancy category with deterministic tie-breaking. Equal occupancy is resolved by the declared `CATEGORIES` order; `FOOTHOLD_S1` precedes hybrid categories, so an exact 50/50 tie selects `FOOTHOLD_S1`.
- Supports a partial final exposure window.
- Supports seeded categorical-confusion and missing-frame controls.
- Preserves distinct S1+2 and S2+1′ hybrid identities.

The implementation is in tools/dl1_finite_time_observation.py; regression tests are in tests/test_dl1_finite_time_observation.py.

## Mathematical definition
For category c and exposure window [ta,tb]:
O_c = integral from ta to tb of 1[C(t)=c] dt
f_c = O_c / (tb-ta)
Occupancy fractions sum to one for every non-empty exposure window.

## Interpretation and limits
This is a deterministic post-processor of a supplied hidden-state event trajectory. The confusion control is a categorical misclassification proxy, not a calibrated detector confusion matrix. Missing-frame probability is a software stress-test control, not an experimentally estimated dropout rate.

The module does not generate numerical FRET efficiencies, photon counts, donor/acceptor anticorrelation, photobleaching, blinking, detector impulse response, or calibrated camera integration. No experimental trajectory has been fitted; no biological validation or new experimental discovery is claimed. Upstream rates remain caller-supplied CTMC rates.

## Acceptance gates
1. Dedicated DL1 tests pass on the exact commit.
2. LUMEN CAD checks pass on the exact PR head.
3. A later validation task compares predicted observation statistics against compatible, digitized primary-source trajectories with provenance and condition matching.
4. No biological calibration claim until held-out trajectory validation is complete.

## Next milestone
DL1.43 will add physically typed kinetic inputs: first-order rates (s^-1), second-order association constants (M^-1 s^-1), concentration (M), and pseudo-first-order effective rates (s^-1). No conversion may infer a missing concentration.
