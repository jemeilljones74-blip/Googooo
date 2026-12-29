# DL1.40 — Published Reaction-Network Topology Audit

**Status:** PENDING REVIEW — source topology audited; observation-model refinement remains open  
**Date:** 2026-12-25  
**Program owner and originator:** Jemeill Llamar Jones

## Objective

Audit the DL1.39 reduced cartwheeling-walker CTMC against Li et al. (2018), Supplementary Note 1 and Supplementary Fig. 5a. Determine whether the state count and transition topology are consistent with the published three-foothold kinetic scheme, and identify what must change before parameter fitting or quantitative FRET comparison.

## Source-grounded topology

The supplementary scheme contains three single-foothold terminal states, S1, S2, and S1′, and two branch-migration sequences. Each sequence contains Bβ states for β = 0…b. The two sequences share S2, so the total is:

\[
N = 3 + 2(b+1) = 2b + 5.
\]

For b = 13, N = 31 states.

The graph can be represented as two connected pathways:

- S1 ↔ B1,0 ↔ B1,1 … ↔ B1,b ↔ S2
- S2 ↔ B2,0 ↔ B2,1 … ↔ B2,b ↔ S1′

Here B1,β and B2,β are explicit labels used by this implementation to distinguish the two branch-migration sequences; they are not the paper's literal state notation.

The paper's Supplementary Note 1 describes a single-base-resolution Gillespie simulation. It states that the branch-migration index changes to an adjacent state and that the simplified model permits toehold dissociation only at terminal branch-migration states (for b = 13, B0 and B13). A trajectory can enter the middle foothold state without necessarily completing a step; it can return to its previous foothold. A step is counted only when the trajectory crosses between the two hybrid configurations.

## DL1.39 comparison

| Feature | Published scheme | DL1.39 implementation | Audit |
|---|---|---|---|
| Terminal states | S1, S2, S1′ | S1, S2, S1_prime | Consistent naming abstraction |
| Branch states | Two Bβ sequences, β = 0…b | B1_β and B2_β | Consistent |
| Shared middle state | S2 | S2 | Consistent |
| State count | 2b + 5 | 2b + 5 | Consistent |
| Migration | Adjacent single-base states | Reversible adjacent ladder edges | Topologically consistent |
| Dissociation access | Restricted to terminal branch states B0 and Bb | Abort edge at each ladder's B0; completion/reverse-completion at each ladder's Bb | Consistent as a reduced endpoint-only scheme |
| Step definition | Crossing between hybrid configurations | Not explicitly counted as a separate stepping observable | Missing analysis layer |
| FRET mapping | Two distinct hybrid configurations and terminal-state-dependent signals | Both ladders collapsed to one HYBRID_BRANCH_MIGRATION category | Insufficient for the published three-foothold observation process |

**Topology conclusion:** DL1.39's two-ladder, shared-S2 graph has the same state-count structure and endpoint-restricted connectivity pattern shown in Supplementary Fig. 5a. The audit does not support replacing the graph. It supports retaining it as a topology-level abstraction while tightening its reaction and observation semantics.

## Observation-model discrepancy

The published three-foothold scheme distinguishes the hybrid configurations S1+2 and S2+1′. They are not interchangeable observations: the paper reports an additional FRET state associated with the second hybrid configuration. DL1.39 currently maps every B state on both ladders to one generic hybrid label. That mapping discards which foothold pair is engaged and cannot represent the two hybrid FRET populations.

The paper also reports rapid, continuous fluctuations during branch migration, and its simulation comparisons explicitly apply finite time binning. Therefore, the existing categorical frame sampler is a bookkeeping proxy—not a calibrated smFRET observation model. A future layer must distinguish at least the two hybrid configurations and model time resolution before comparing simulated observations to experimental trajectories. Numeric FRET efficiencies require source-supported emission parameters and instrument/construct information.

## Literature rate inputs — provenance only, not adopted defaults

Supplementary Note 1 reports approximate modeling choices:
- Toehold binding: 3.0 × 10^6 M^-1 s^-1 as a second-order rate estimate.
- Local effective concentration: approximately 100 μM in that model, yielding an estimated pseudo-first-order binding rate near 300 s^-1.
- Branch migration: 10,000 s^-1 selected to reproduce the approximate branch-state autocorrelation timescale.
- Branch-migration initiation: approximately 1,400 s^-1, assigned as slower than propagation.
- Toehold dissociation: an approximate empirical relationship dependent on toehold length.

These are published simulation inputs/estimates, not a set of directly measured elementary rates. The main article separately refers to a 250 μM effective concentration measured in a similar tile-based system; that value must not be silently substituted for the 100 μM modeling estimate. The authors also discuss disagreement between simple-model predictions and some measured stepping lifetimes, attributing possible effects to scaffold geometry, foothold spacing, and binding asymmetry.

DL1.39's rate names and values remain caller-supplied and uncalibrated. No values are assigned from this audit.

## Required follow-on work

1. Add explicit hybrid identity to observations: one category for the S1+2 ladder and another for the S2+1′ ladder, while preserving branch index as a hidden state.
2. Define the stepping event as a crossing between the two hybrid configurations, distinct from an endpoint excursion that returns to its starting foothold.
3. Separate rate parameters by physical meaning: toehold binding, toehold dissociation, branch-migration initiation, and branch-migration propagation. Keep second-order and pseudo-first-order units distinct.
4. Add a time-binning/observation layer that matches a declared assay frame interval; do not equate hidden-state labels with numeric FRET efficiencies.
5. Preserve construct-specific sequence, scaffold geometry, effective-concentration assumptions, and source provenance before any calibration.
6. Fit only to compatible experimental observables and evaluate held-out constructs/conditions. Do not tune against the same observables used for acceptance.

## Validation boundary

This audit establishes source-to-code topology correspondence at the reduced state-graph level. It does not establish that DL1.39 reproduces the authors' complete MATLAB implementation, exact sequence-dependent kinetics, FRET emission physics, or experimental trajectories. No new biological discovery, wet-lab result, calibrated rate set, or predictive validation is claimed.

## References

1. Li J, Johnson-Buck A, Yang YR, Shih WM, Yan H, Walter NG. Exploring the speed limit of toehold exchange with a cartwheeling DNA acrobat. *Nature Nanotechnology*. 2018;13:723–729. DOI: [10.1038/s41565-018-0130-2](https://doi.org/10.1038/s41565-018-0130-2).
2. Supplementary Information, Supplementary Note 1 and Supplementary Fig. 5a–f: https://sites.lsa.umich.edu/walter-lab/wp-content/uploads/sites/94/2018/09/LiJohnson-Buck_et_al_DNAWalker_NatNanotechnol2018__Suppl-1.pdf
