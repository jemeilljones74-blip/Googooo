# DL1.39 — Reduced Cartwheeling-Walker State Model and FRET Observation Layer

**Status:** PENDING REVIEW — model implementation and unit tests committed; experimental calibration not performed  
**Date:** 2026-12-25  
**Program owner and originator:** Jemeill Llamar Jones

## Objective

Advance from DL1.38's evidence map to an explicit-state continuous-time Markov model that can represent branch-migration intermediates and produce a simplified categorical observation trace. This is a model-structure milestone, not a fit to experimental trajectories.

## Literature basis and modeling boundary

Li et al. (2018) describe a cartwheeling DNA walker and a single-base-resolution kinetic Monte Carlo scheme. Their supplementary note describes terminal foothold states S1, S2, and S1′, branch-migration states Bβ, and a total state count of 2(b + 1) + 3 = 2b + 5 for branch-migration length b. The study also reports single-molecule FRET observations and a separate branch-migration fluctuation timescale.

DL1.39 adopts the **state-count scale and the idea of explicit branch-migration intermediates**, but its reduced two-ladder network is an intentionally simplified abstraction. It is not a transcription or reproduction of the paper's complete reaction graph, sequence rules, or kinetic Monte Carlo model. The terminal/ladder connectivity is a declared model design choice requiring review against the full supplementary figure before any claim of mechanistic equivalence.

## Implementation

Added `tools/dl1_dna_walker_cartwheeling.py`.

For positive integer branch length b, the reduced network contains:
- Three terminal states: S1, S2, and S1′.
- Two branch-migration ladders, each containing B(path, β) for β = 0…b.
- Total state count: 3 + 2(b + 1) = 2b + 5.

For b = 13, the reduced model therefore contains 31 hidden states.

Each ladder has:
- initiation from its designated terminal state;
- an abort transition back to that terminal state;
- reversible one-base migration transitions along the ladder;
- completion into the next terminal state; and
- a reverse-completion transition from that terminal state.

The model uses a Gillespie-style exponential race over all positive outgoing hazards. For state i, total hazard is λᵢ = Σⱼ kᵢⱼ; the next reaction is selected with probability kᵢⱼ / λᵢ. Rates are explicit caller-supplied constants. There are no calibrated defaults.

## Categorical observation layer

The simulator samples the hidden state at a caller-specified regular frame interval and maps it to qualitative categories:
- S1 and S1′ → FRET_F1
- S2 → FRET_F2
- all B states → HYBRID_BRANCH_MIGRATION

This is a symbolic observation proxy only. It does not calculate numeric FRET efficiency, fluorophore photophysics, photon-count noise, background, bleaching, instrument response, transition-detection artifacts, or experimental censoring. A future observation model must incorporate those before quantitative comparison to raw smFRET trajectories.

## Validation in software

Added `tests/test_dl1_dna_walker_cartwheeling.py` covering:
- the 2b + 5 state-count invariant at several branch lengths;
- reversible ladder edges and terminal connections;
- deterministic seeded replay;
- regular observation-frame timing and allowed categories;
- terminal-state observation mapping;
- zero-hazard behavior;
- input validation; and
- event-log consistency with the generated network.

A code correction ensures that waiting-time simulation advances correctly at observation boundaries using the memoryless property of exponential waiting times. CI must pass on the exact final milestone-register commit before this milestone is considered software-verified.

## Evidence and interpretation limits

- Literature establishes that a cartwheeling walker with explicit branch-migration intermediates has been experimentally studied.
- DL1.39 establishes that a reduced explicit-state CTMC and a categorical observation sampler have been implemented and tested in software.
- The model's rate constants remain uncalibrated.
- The reduced network is not yet demonstrated to be topologically identical to the published mechanism.
- No raw experimental trajectories were fitted or held out.
- No numerical FRET prediction, physical experiment, biological validation, or new biological discovery is claimed.

## Next acceptance gates

1. Review the full supplementary reaction graph and either prove the reduced connectivity is a valid coarse-graining or replace it with a faithful transition graph.
2. Add a sequence/construct configuration layer only where source sequences and reaction definitions are traceable.
3. Implement an observation process with explicit emission distributions and finite-time-resolution handling.
4. Obtain raw or author-provided trajectories and preserve source conditions and provenance.
5. Fit identifiable parameters on a declared calibration subset with uncertainty analysis.
6. Evaluate held-out construct conditions and independent particle-tracking observables without tuning against them.

## References

1. Li J, Johnson-Buck A, Yang YR, Shih WM, Yan H, Walter NG. Exploring the speed limit of toehold exchange with a cartwheeling DNA acrobat. *Nature Nanotechnology*. 2018;13:723–729. DOI: [10.1038/s41565-018-0130-2](https://doi.org/10.1038/s41565-018-0130-2).
2. Supplementary Information, Supplementary Note 1 and Supplementary Fig. 5: https://sites.lsa.umich.edu/walter-lab/wp-content/uploads/sites/94/2018/09/LiJohnson-Buck_et_al_DNAWalker_NatNanotechnol2018__Suppl-1.pdf
