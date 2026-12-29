# DL1.41 — Hybrid Identity and Completed-Step Tracking

**Status:** PENDING REVIEW — implementation and regression coverage committed; exact-head CI pending  
**Date:** 2026-12-25  
**Program owner and originator:** Jemeill Llamar Jones

## Objective

Refine the DL1.39 reduced cartwheeling-walker CTMC so that its two branch-migration ladders remain distinguishable in the observation output and completed steps are counted only when a trajectory crosses from one hybrid configuration to the other through the shared middle foothold state S2.

## Source basis

Li et al. describe two hybrid configurations in the three-foothold system: S1+2 and S2+1′. Their Supplementary Note 1 defines a completed step by a trajectory crossing between those two hybrid configurations. A trajectory may visit the middle state with a toehold dissociated and then return to its original foothold; that excursion is not counted as a step. The supplementary trajectory is binned to a finite time resolution for comparison with the donor–acceptor anticorrelation measurement.

This milestone implements the hybrid identity and crossing-count semantics only. It does not yet implement a full FRET emission model or reproduce the authors' complete simulation.

## Implementation changes

Updated `tools/dl1_dna_walker_cartwheeling.py`:

- Branch ladder B1_β is now reported as the symbolic hybrid configuration S1+2.
- Branch ladder B2_β is now reported as S2+1′.
- Terminal foothold states S1, S2, and S1′ receive distinct symbolic labels.
- A completed step is recorded only when the event sequence leaves one hybrid ladder for the other through S2.
- A return from S2 to the same hybrid ladder is not counted as a completed step.
- Step events record time, source hybrid, destination hybrid, shared intermediate S2, and the transition that entered the destination ladder.
- The cumulative completed-step count is included in event and observation-frame records.

The observation labels are qualitative state identities. They are not numerical FRET efficiencies, calibrated high/low-FRET values, or photon-level measurements.

## Regression coverage

Updated `tests/test_dl1_dna_walker_cartwheeling.py` to cover:

- Separate observation labels for S1+2 and S2+1′.
- Distinct labels for S1, S2, and S1′.
- A directed crossing between hybrid ladders increments the completed-step count.
- A return to the same hybrid ladder does not increment the count.
- Existing state-count, network, seeded replay, frame timing, zero-hazard, validation, and event-log tests remain in place.

## Interpretation and limits

This adds an explicit step-counting observable consistent with the source's definition at the reduced state-graph level. It does not establish sequence-specific kinetics, reproduce all source simulation parameters, infer actual FRET efficiency, or model photon noise, bleaching, finite exposure integration, detector response, or trajectory censoring.

The current frame sampler remains a right-continuous point sample at the configured interval. It is not yet a time-bin occupancy average or a finite-exposure camera model. Those belong in a later observation-model milestone.

All rates remain caller-supplied, finite, non-negative values in s⁻¹ for this abstract CTMC. The model still does not accept second-order association constants or concentration-dependent binding inputs; physically typed rate handling is a separate follow-on task.

No raw experimental trajectories were fitted. No parameter calibration, wet-lab result, biological validation, or new biological discovery is claimed.

## Next acceptance gates

1. Add finite-time-bin observation handling and explicitly compare point sampling with bin occupancy.
2. Separate physically distinct kinetic parameters and their units, including any second-order association constants and pseudo-first-order effective rates.
3. Preserve construct-specific source conditions and rate provenance.
4. Fit only against compatible observables and evaluate on held-out constructs/conditions.

## References

1. Li J, Johnson-Buck A, Yang YR, Shih WM, Yan H, Walter NG. Exploring the speed limit of toehold exchange with a cartwheeling DNA acrobat. *Nature Nanotechnology*. 2018;13:723–729. DOI: [10.1038/s41565-018-0130-2](https://doi.org/10.1038/s41565-018-0130-2).
2. Supplementary Information, Supplementary Note 1 and Supplementary Fig. 5: https://sites.lsa.umich.edu/walter-lab/wp-content/uploads/sites/94/2018/09/LiJohnson-Buck_et_al_DNAWalker_NatNanotechnol2018__Suppl-1.pdf
