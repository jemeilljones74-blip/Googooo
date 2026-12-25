# DL1.31 — Kinesin-1 Mechanism Parameter Study

**Date:** 2026-12-25  
**Research owner:** Jemeill Llamar Jones  
**Status:** Evidence registry and parameter-provenance audit; no fitted or validated molecular simulation.

## Objective

Choose one motor family—conventional kinesin-1—and establish a traceable, study-specific parameter register before building any stochastic mechanochemical model. The central control is to avoid combining values measured with different constructs, assays, ATP concentrations, loads, or buffers as though they described one universal motor.

## Primary-study observations captured

| Study | Assay and observation | Interpretation limit |
|---|---|---|
| Visscher, Schnitzer & Block (1999), DOI 10.1038/22146 | Single-molecule optical-trap force clamp; approximately 8 nm steps and close coupling to ATP hydrolysis, with load and ATP-dependent changes in kinetic behavior | Velocity and stall behavior depend on ATP and load; do not extrapolate one condition to all motors |
| Schnitzer & Block (1997), DOI 10.1038/41111 | Approximately 8 nm steps; study reports roughly one ATP hydrolyzed per step and about 100 steps before release under its in-vitro conditions | The reported run behavior is assay- and condition-specific, not a universal processivity constant |
| Kojima et al. (1997), DOI 10.1016/S0006-3495(97)78231-6 | Optical-trapping nanometry; approximately 8 nm steps and a maximum force around 7 pN in that study | Force estimate is not interchangeable with values from other constructs and force protocols |

The executable registry stores these observations separately, along with the assay, construct description, DOI, and missing conditions that must be recovered from each full paper before quantitative reuse.

## Parameter categories

1. **Geometry:** step displacement along the microtubule lattice.
2. **Chemomechanical coupling:** ATP hydrolysis per mechanical step.
3. **Kinetics:** velocity and dwell-time distributions as functions of ATP concentration and load.
4. **Processivity:** run-length distribution and detachment probability.
5. **Force response:** force-velocity relationship, stall behavior, and directional load dependence.

Only values explicitly supported by the cited study are entered. Unknown or unextracted fields remain unknown; no cross-study averaging or invented parameter completion is allowed.

## Modeling plan

A later model may represent kinesin as a continuous-time stochastic state process with chemically meaningful states (for example, nucleotide-bound and nucleotide-release states) and transitions linked to measured conditions. Before fitting rates, extract full numerical tables/figures and uncertainty from primary papers. Define the motor construct, microtubule polarity, ATP concentration, temperature, buffer, load direction/magnitude, and assay method.

A suitable validation split must reserve independent measurements or a separate condition range. Compare predicted and measured step dwell distributions, velocity-versus-ATP curves, force-velocity response, and run-length/detachment statistics separately. Do not tune and validate against the same measurements.

## DL1 mapping boundaries

- Graph edges may represent lattice sites only after a spatial mapping is explicitly defined.
- A graph hop is not automatically an 8 nm kinesin step.
- Attachment/detachment must become measured state transitions, not a binary route-completion flag.
- DL1.29's weighted cost proxy is not ATP free energy, chemical work, heat, or motor efficiency.
- Random seeds reproduce a computational sample; they do not reproduce molecular thermal noise or biochemical reaction kinetics.

## Reproducibility and quality controls

The parameter registry checks that each study has a unique identifier, DOI, construct, assay, and a list of conditions required before reuse. It explicitly records that no pooled parameters, kinetic fit, or independent validation have been performed.

## Sources

1. Visscher, K., Schnitzer, M. J., & Block, S. M. (1999). “Single kinesin molecules studied with a molecular force clamp.” *Nature* 400, 184–189. https://doi.org/10.1038/22146
2. Schnitzer, M. J., & Block, S. M. (1997). “Kinesin hydrolyses one ATP per 8-nm step.” *Nature* 388, 386–390. https://doi.org/10.1038/41111
3. Kojima, H. et al. (1997). “Mechanics of single kinesin molecules measured by optical trapping nanometry.” *Biophysical Journal* 73, 2012–2022. https://doi.org/10.1016/S0006-3495(97)78231-6
4. Carter, N. J., & Cross, R. A. (2005). “Mechanics of the kinesin step.” *Nature* 435, 308–312. https://doi.org/10.1038/nature03528

## Conclusion

The selected literature supports a useful starting scale—an approximately 8 nm kinesin-1 step coupled to ATP turnover—but also shows that kinetics and force response depend on experimental conditions. DL1.31 establishes the evidence ledger needed to build a mechanism-specific model responsibly. It does not claim a new biological discovery or a validated molecular simulation.
