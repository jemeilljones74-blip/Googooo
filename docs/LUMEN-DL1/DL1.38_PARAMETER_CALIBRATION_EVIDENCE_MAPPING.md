# DL1.38 — Parameter Calibration and Experimental Evidence Mapping

**Status:** PENDING REVIEW — primary-literature evidence mapped; no parameter fit performed  
**Date:** 2026-12-25  
**Program owner and originator:** Jemeill Llamar Jones

## Objective

Establish a traceable bridge from the DL1.37 competing-pathway CTMC to a defined, experimentally studied DNA walker. The first reference system selected is the cartwheeling DNA acrobat reported by Li, Johnson-Buck, Yang, Shih, Yan, and Walter (2018), *Nature Nanotechnology* 13, 723–729, DOI: [10.1038/s41565-018-0130-2](https://doi.org/10.1038/s41565-018-0130-2).

This milestone maps evidence and model compatibility. It does not silently transfer reported observables into unrelated reaction-rate inputs.

## Selected experimental system

The published walker is a single-stranded DNA construct that moves by toehold-mediated strand exchange between complementary footholds. The study uses a cartwheeling mechanism and single-molecule FRET to characterize stepping, followed by single-particle tracking on a two-dimensional foothold array.

Reported architecture and observables:
- A walker with a central branch-migration domain of generally 13 nucleotides, flanked by two toehold domains of equal length in the studied constructs.
- Walker constructs include W8_13_8, W7_13_7, W6_13_6, and W5_13_5.
- Adjacent footholds on the DNA tile are designed with approximately 7 nm spacing.
- The three-foothold kinetic scheme includes single-foothold states S1, S2, and S1′ and intermediate hybrid/branch-migration states Bβ.
- The supplementary kinetic scheme has 2(b + 1) + 3 states for branch-migration domain length b.
- Single-molecule FRET reports dwell/transition behavior; particle tracking provides an independent longer-range movement observable.

## Evidence ledger

| ID | Evidence | Reported value / observation | Evidence class | Permitted use |
|---|---|---|---|---|
| E1 | W8_13_8 median stepping lifetime | 31.3 s; IQR 16.5–52.1 s | Published experimental smFRET summary | Target for matching apparent dwell-time distribution under matching construct/assay |
| E2 | W5_13_5 median stepping lifetime | 1.4 s; IQR 1.1–3.7 s | Published experimental smFRET summary | Target for matching apparent dwell-time distribution under matching construct/assay |
| E3 | Toehold-length series | Apparent stepping rate constants span 0.03–0.72 s⁻¹ across the studied constructs | Published experimental summary | Aggregate cross-check only; do not assign the full range to one reaction |
| E4 | Foothold spacing | Approximately 7 nm on the DNA tile | Design/structural specification | Geometry metadata; not a rate constant |
| E5 | W8_13_8 branch-migration fluctuations | Cross-correlation time constant 12 ± 3 ms in the two-foothold measurement | Published experimental smFRET observation | Fast intermediate-timescale constraint, distinct from full stepping dwell time |
| E6 | Long-range tracking | W6_13_6 and W8_13_8 diffusion coefficients reported as 17 and 2.3 nm² s⁻¹ in the principal comparison; control F1-only 0.33 nm² s⁻¹ | Published particle-tracking summary | Independent system-level check after geometry and track density are matched |

The published study reports the rate range and construct-dependent dwell summaries; it does not provide a one-to-one experimental measurement for every abstract reaction label in DL1.37.

## Supplementary kinetic model: provenance boundary

The paper's supplementary kinetic Monte Carlo model uses a more detailed single-base-resolution branch-migration network. Its stated model inputs include an estimated second-order toehold-binding rate of 3.0 × 10⁶ M⁻¹ s⁻¹, an assumed local effective concentration of approximately 100 µM (giving an approximate pseudo-first-order rate of 300 s⁻¹), a selected branch-migration rate of 10,000 s⁻¹, and a branch-migration initiation rate of 1,400 s⁻¹.

These are inputs/estimates used in the authors' supplementary simulation, not a set of directly measured elementary rate constants for the whole walker. Preserve their provenance as **literature-model inputs**, not **direct experimental measurements**. The authors also discuss discrepancies between simplified model predictions and measured stepping behavior, including possible geometry, local-concentration, and finite-time-resolution effects.

## Compatibility assessment against DL1.37

**Direct calibration is not yet valid.** DL1.37 currently contains a compact branching network with two alternative recognition routes and lumped strand-displacement, release, and reattachment events. The selected experimental walker has a specific cartwheeling topology, repeated foothold exchange, explicit branch-migration intermediates, and FRET-defined observation states.

Therefore:
1. The current DL1.37 route-A/route-B labels must not be equated with F1/F2 or S1/S2 without a formal state mapping.
2. A single apparent stepping rate must not be copied into each DL1.37 transition rate.
3. The 12 ms branch-migration correlation timescale and seconds-scale stepping dwell times are different observables and must remain separate.
4. The published supplementary model's estimated/selected rates must remain separately tagged from experimentally measured summaries.
5. A compatible observation model is needed to translate hidden molecular states into FRET state transitions and apparent dwell-time distributions.

## Calibration plan and acceptance gates

1. **Extract conditions:** transcribe the primary paper and supplementary methods into a condition ledger: exact construct/sequence identifiers, tile/origami geometry, buffer composition, salt and magnesium, temperature, concentrations, surface/immobilization conditions, imaging frame/time resolution, filtering, and sample counts.
2. **Acquire source data:** retrieve the article's underlying numerical data or request it from the corresponding author. Do not digitize plotted medians as if they were raw trajectories.
3. **Build a mechanism-specific state network:** represent the cartwheeling walker and branch-migration intermediates explicitly; retain the current DL1.37 model as a separate abstract comparator.
4. **Define observation mapping:** model FRET states, transition detection, finite temporal resolution, and censoring in the same way as the experiment.
5. **Fit only compatible calibration data:** estimate identifiable parameters from a declared calibration subset, report uncertainty and parameter correlations, and keep literature-model assumptions separate.
6. **Hold out validation data:** reserve at least one construct/toehold condition and an independent particle-tracking observable for validation. Do not tune against the held-out set.
7. **Report model adequacy:** compare predicted and observed dwell-time distributions, transition occupancy, stepping-rate trends, and long-range diffusion; record residuals and failed predictions as well as successful matches.

## Current result

The selected publication supplies real experimental constraints suitable for a future mechanism-specific calibration. The evidence review also reveals a concrete model-structure mismatch: DL1.37 is not yet the same mechanism at sufficient resolution. The defensible next engineering step is a separate detailed cartwheeling-walker state model and observation layer, followed by data extraction and calibration.

**No parameter calibration, independent validation, new biological discovery, or physical validation of the LUMEN model is claimed by this milestone.**

## References

1. Li J, Johnson-Buck A, Yang YR, Shih WM, Yan H, Walter NG. Exploring the speed limit of toehold exchange with a cartwheeling DNA acrobat. *Nature Nanotechnology*. 2018;13:723–729. DOI: 10.1038/s41565-018-0130-2.
2. Supplementary Information for the same article, including Supplementary Note 1 and the single-molecule kinetic Monte Carlo description: https://sites.lsa.umich.edu/walter-lab/wp-content/uploads/sites/94/2018/09/LiJohnson-Buck_et_al_DNAWalker_NatNanotechnol2018__Suppl-1.pdf
