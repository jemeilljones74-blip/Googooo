# DL1.34 — Experimental Evidence & Model Comparison

**Date:** 2026-12-25  
**Status:** Curated source-level evidence register; full-text extraction and condition-matched calibration remain pending.

## Separate research tracks

1. Protein motors (kinesin): ATP-coupled stepping on microtubules, load response, processivity, nucleotide-cycle kinetics.
2. DNA walkers: sequence-specific hybridization, foothold attachment/release, strand displacement, and externally or chemically controlled direction.

Shared terms such as walking, attachment, detachment, and direction do not establish mechanistic equivalence. ATP hydrolysis and DNA strand-displacement fuel reactions must not be pooled as one energy-coupling process.

## Primary-source records

The machine-readable registry contains six records with DOI, mechanism class, observable, reported abstract-level observations, condition metadata, completeness, and reuse restrictions:

- Visscher, Schnitzer & Block (1999), DOI 10.1038/22146: single-molecule force clamp; approximately 8-nm kinesin steps.
- Schnitzer & Block (1997), DOI 10.1038/41111: ATP coupling and processivity.
- Kojima et al. (1997), DOI 10.1016/S0006-3495(97)78231-6: optical-trapping nanometry; force-velocity, step-size, dwell-time observations; 10 µM and 1 mM ATP conditions in indexed abstract.
- Svoboda & Block (1994), DOI 10.1016/0092-8674(94)90060-4: force-velocity response with optical trapping and in-vitro motility assay.
- Jung, Allen & Ellington (2016), DOI 10.1038/nnano.2015.246: DNA:DNA hybridization walker on DNA-coated microparticle surfaces.
- Sherman & Seeman (2004), DOI 10.1021/nl049598i: DNA biped on a defined track; input DNA strands control forward/backward walking.

Unknown fields remain explicitly unknown. Abstract metadata is insufficient to reconstruct all constructs, buffers, temperatures, geometries, sample sizes, uncertainty, or raw trajectories.

## Comparison gate

The compatibility function rejects different mechanisms or observables. Within a mechanism class it requires exact agreement on construct, assay geometry, ATP concentration, temperature, and load metadata before declaring quantitative comparability. This is a conservative initial gate, not a substitute for a justified statistical model.

## DL1.32–DL1.33 boundary

The current stochastic motor is a minimal CTMC with simplified ATP saturation and symmetric load dependence. Its parameters are not calibrated by these records. DNA-walker evidence is descriptive and is not yet represented by a strand-displacement kinetic model. No model-versus-experiment score is reported because matched raw observations have not been extracted.

## Next evidence gate

1. Retrieve full text and supplementary data where accessible.
2. Extract construct/sequence, track architecture, buffer and ionic conditions, temperature, ATP/fuel conditions, force protocol, sample size, observable definitions, and uncertainty.
3. Preserve source page/figure/table provenance for every extracted value.
4. Fit only within one study/construct/condition group; reserve independent observations for holdout evaluation.
5. Build a separate DNA-walker reaction network (foothold-bound, toehold-bound, displacement intermediate, released, next-foothold-bound).
6. Publish discrepancies and failed predictions as first-class results.

## Claim boundary

This milestone establishes a curated literature map and conservative comparability gate. It does not claim a new biological discovery, completed meta-analysis, validated predictive model, or experimental confirmation.
