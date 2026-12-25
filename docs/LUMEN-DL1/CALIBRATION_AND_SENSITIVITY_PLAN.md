# LUMEN-DL1 Calibration and Parameter-Sensitivity Plan

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** Research protocol; no parameter set is yet calibrated.

## 1. Correction to study terminology

The current `dl1_sensitivity_study.py` performs Monte Carlo replication across random seeds while holding transition probabilities fixed. It estimates run-to-run variability under one illustrative parameterization. It does **not** perform parameter sensitivity analysis. The filename is retained for compatibility, but future reports must call it a Monte Carlo replicate study until parameter sweeps are implemented.

## 2. Calibration principle

Do not copy a numeric value from a paper into the simulator unless the observable, system, conditions, and units match. Each candidate parameter needs:
- primary source and exact figure/table/page;
- biological or engineered system and molecular construct;
- assay method and reference frame;
- environmental conditions (temperature, buffer, ionic strength, applied force/voltage, geometry);
- reported estimate and uncertainty;
- operational definition and units;
- transformation into model parameter, including assumptions;
- compatibility decision: direct, proxy-only, or not transferable.

A published result for one nanopore, protein, track, or buffer is not a universal molecular constant.

## 3. Evidence-to-parameter map

| Model family | Candidate measured observables | Required condition metadata | Model treatment |
|---|---|---|---|
| DNA polymer translocation | dwell-time distribution, contour-length-normalized velocity, capture probability, force/voltage dependence | pore size/shape, DNA length/topology, voltage, electrolyte, temperature | calibrate only a driven-translocation submodel; separate capture, entry, and passage |
| DNA-track walker | step-size distribution, forward/backward probability, dwell times, detachment, run length, processivity | track geometry, foothold spacing, walker construction, fuel/ligand/enzyme conditions | only use data from a matching walker architecture |
| Protein motor on DNA | motor velocity, step size, pause/backstep distributions, ATP/fuel dependence, stall behavior | protein identity, DNA substrate, nucleotide conditions, load, temperature | keep motor displacement and DNA contour/loop growth as separate observables |
| DNA conformational mechanics | persistence length, force-extension curve, bending/twist/loop distributions, relaxation times | sequence, salt, topology, temperature, tethering and imaging method | calibrate polymer mechanics separately; shape change is not net translation |

## 4. Source anchors for the first calibration review

- DNA translocation through nanopores depends on voltage, pore diameter, ionic conditions, and conformation. A 2024 study examines λ-DNA through 5.7 and 16 nm pores and reports voltage- and pore-dependent capture/translocation behavior: https://pubmed.ncbi.nlm.nih.gov/38501264/
- A 2026 study measures how effective DNA charge density and translocation dwell times vary with nanopipette conditions, including pore size, voltage, salt concentration, and cation identity: https://doi.org/10.1021/acs.nanolett.5c05739
- A 2026 single-stranded DNA nanopore study reports dependence on electrolyte, applied voltage, and DNA concentration: https://doi.org/10.1021/acsomega.6c03954
- A patterned-DNA nanopore study measures intra-event velocity profiles and reports variation during passage: https://arxiv.org/abs/2411.04261

These sources support a condition-aware calibration plan. They do not supply transferable parameters for all four mechanism families.

## 5. Parameter sensitivity analysis — planned, not yet run

For each mechanism:
1. Create an explicit parameter table with baseline, lower bound, upper bound, distribution, units, source, and rationale.
2. Vary one parameter at a time for initial screening.
3. Follow with a factorial or Latin-hypercube design to detect interactions.
4. Run multiple random seeds at each parameter combination.
5. Report output distributions and uncertainty intervals, not only means.
6. Identify whether rankings or conclusions change across plausible parameter ranges.
7. Separate numerical sensitivity from empirical uncertainty and model-structure uncertainty.

Until ranges are evidence-backed, use clearly labeled synthetic ranges only to debug the sweep code; do not call them biological ranges.

## 6. Current model limitations to resolve

- The polymer-translocation model currently uses a fixed forward/backward probability and omits pore geometry, electrophoretic force, electro-osmotic flow, polymer tension, and conformation.
- The surface-walker model uses simplified attachment and reattachment probabilities, not measured binding kinetics.
- The protein-motor model does not represent ATP binding/hydrolysis or load dependence.
- The shape-coupled model assumes a transition-to-displacement coupling rather than deriving it from polymer mechanics.
- The adaptive controller switches on a prescribed schedule; it does not sense or learn an environment.
- The arbitrary energy proxy cannot be interpreted as thermodynamic efficiency.

## 7. Release gate

No calibration claim until the parameter ledger is source-traceable, units and conditions are compatible, model tests pass, and independent measurements are used for validation. The current simulator remains an exploratory software abstraction.
