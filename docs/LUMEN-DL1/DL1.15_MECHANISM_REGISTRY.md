# DL1.15 — Evidence-Grounded Molecular Locomotion Mechanism Registry

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / literature-grounded research catalog  
**Mission:** CREATE. DISCOVER. IMPROVE. CONTRIBUTE.

## Research question
What physical mechanism couples attachment, detachment, energy input, and directional stepping in systems described as molecular walkers?

## Mechanism families

| Family | Track | Attachment/step mechanism | Energy source | Directionality |
|---|---|---|---|---|
| Synthetic DNA strand-displacement walker | DNA footholds | Hybridization plus toehold-mediated strand displacement | Free-energy change from fuel-strand hybridization | Track asymmetry and ordered strand-displacement steps |
| Enzyme-fueled DNA walker | Sequence-defined DNA footholds | Foot release/reattachment coupled to fuel processing | Chemical free energy from fuel reaction/hydrolysis | Kinetic gating, track design, and irreversible fuel processing |
| Biological protein motor | Polar microtubule or actin filament | Regulated motor-domain binding/unbinding | ATP hydrolysis coupled to conformational transitions | Track polarity and coordinated mechanochemical cycles |
| DNA-programmed motor hybrid | Microtubule network | DNA strand displacement regulates motor-complex coupling | ATP hydrolysis by motor proteins | Motor polarity and DNA-programmed network connectivity |

These are qualitative mechanism classes, not interchangeable designs. DNA walkers commonly use a walker body and track with footholds; keeping at least one foot attached helps prevent loss from the track. Fuel strands and toehold-mediated strand displacement can drive stepwise movement. Biological kinesin-family motors instead couple ATP hydrolysis to motor-domain conformational changes and track interactions. DNA can also regulate the organization of protein-motor networks.

## Key distinctions for future modeling
1. **Attachment is a state with kinetics**, not simply an independent per-step coin flip. A useful model must distinguish bound-state lifetime, rebinding, and simultaneous contacts.
2. **Movement requires a source of free energy.** A model must identify the chemical or biochemical cycle that drives it rather than insert a direction bias without accounting for energy input.
3. **Directionality is mechanistic.** It can arise from track polarity, asymmetric footholds, kinetic gating, or coordinated motor domains.
4. **Detachment competes with processivity.** A walker can lose its track if all contacts are released; this must be represented separately from backward stepping.
5. **Autonomy has levels.** Some DNA walkers require externally supplied fuel strands; selected systems operate autonomously through internally coupled reaction cycles. These are not the same operating mode.

## DL1.15 implementation
- Added `tools/dl1_mechanism_registry.py`, a typed qualitative catalog of four published mechanism families.
- Added a comparison function that reports differences without ranking unlike systems.
- Added four tests for catalog uniqueness, evidence fields, comparison behavior, and invalid identifiers.
- This milestone does not simulate a molecular structure, predict a biological outcome, or provide a physical build protocol.

## Source literature
- Zhang, T. & Liu, H. (2024), “The motive forces in DNA-enabled nanomachinery,” *iScience* 27(4), 109453. DOI: [10.1016/j.isci.2024.109453](https://doi.org/10.1016/j.isci.2024.109453). Review of energy sources and mechanisms in DNA nanomachines.
- Yildiz, A. (2025), “Mechanism and regulation of kinesin motors,” *Nature Reviews Molecular Cell Biology* 26, 86–103. DOI: [10.1038/s41580-024-00780-6](https://doi.org/10.1038/s41580-024-00780-6). Review of kinesin motor domains, ATP-driven movement, and regulation.
- Pan, J. et al. (2015), “Recent progress on DNA based walkers,” *Current Opinion in Biotechnology*. DOI: [10.1016/j.copbio.2014.11.017](https://doi.org/10.1016/j.copbio.2014.11.017). Review of DNA walker mechanisms and single-molecule characterization.
- “Artificial Molecular Machines” (2016), *Chemical Reviews*. DOI: [10.1021/acs.chemrev.5b00146](https://doi.org/10.1021/acs.chemrev.5b00146). Review including DNA walker footholds, anchor strands, and strand displacement.
- Gennerich, A. (2014), “Molecular motors: DNA takes control,” *Nature*. [PMC article](https://pmc.ncbi.nlm.nih.gov/articles/PMC4465441/). Describes DNA-strand-displacement regulation of protein motor assemblies.

## Evidence and limitations
The sources above are reviews and examples of published mechanism families. The registry is a qualitative synthesis, not a new experimental discovery. It does not establish that the DL1 toy-model rules reproduce DNA walker or protein motor behavior. Before any quantitative physical model, each proposed mechanism needs traceable primary experimental data, explicit units, measured kinetic/thermodynamic parameters, and independent validation.
