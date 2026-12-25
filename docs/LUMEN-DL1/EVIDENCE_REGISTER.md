# LUMEN-DL1 Evidence Register

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** Literature-grounded research register; evidence is not a claim of LUMEN novelty.

## Evidence interpretation rules

For every study, identify (1) the object that physically moves, (2) the reference frame, (3) the energy source, (4) the pathway or track, and (5) what was directly measured. A protein walking on DNA is not the same phenomenon as a DNA polymer translocating through a pore. A shape transition is not automatically net locomotion.

## DL1.01 — DNA polymer translocation / DNA itself moves

**Established finding:** DNA molecules can be driven through nanopores by electric fields. This is externally driven polymer translocation, not autonomous DNA locomotion. Confinement, polymer tension propagation, pore geometry, and DNA conformation influence the motion.

- Meller & Branton (2002), “Single molecule measurements of DNA transport through a nanopore,” *Electrophoresis*. DOI: https://doi.org/10.1002/1522-2683(200208)23:16%3C2583::AID-ELPS2583%3E3.0.CO;2-H
- “Dynamics of driven polymer transport through a nanopore,” *Nature Physics* (2021). DOI: https://doi.org/10.1038/s41567-021-01268-2
- Bell et al. (2017), “Asymmetric dynamics of DNA entering and exiting a strongly confining nanopore,” *Nature Communications*. DOI: https://doi.org/10.1038/s41467-017-00423-9

**LUMEN research gap:** Model DNA polymer displacement with an explicit external drive and polymer-conformation state. Compare linear versus folded entry, and distinguish DNA translation from local shape propagation.

## DL1.02 — DNA-based surface / track walkers

**Established finding:** Engineered DNA walkers bind to designed footholds and move by cycles of hybridization, strand displacement, enzymatic processing, or other controlled chemical inputs. These are constructed molecular devices, not naturally walking DNA chromosomes.

- “Recent progress on DNA based walkers,” *Current Opinion in Biotechnology* (2015). DOI: https://doi.org/10.1016/j.copbio.2014.11.017
- “The motive forces in DNA-enabled nanomachinery,” review (2024), open access: https://pmc.ncbi.nlm.nih.gov/articles/PMC10973203/
- “Clocked stepping of an artificial protein walker along a DNA track,” *Nature Nanotechnology* (published 6 July 2026). DOI: https://doi.org/10.1038/s41565-026-02211-3

**LUMEN research gap:** Compare attachment occupancy, forward/backward step probabilities, detachment, processivity, and externally clocked versus chemically autonomous operation. The 2026 Tumbleweed result is an artificial protein walker on DNA, not a DNA molecule walking.

## DL1.03 — Protein-assisted DNA movement and DNA reorganization

**Established finding:** Helicases and polymerases translocate along nucleic acids; SMC-family complexes can translocate along DNA and extrude DNA loops. In these cases, the protein complex is the motor, and DNA may be the track, transported polymer, or reorganized substrate depending on the mechanism.

- “The Smc5/6 complex is a DNA loop-extruding motor,” *Nature* (2023): https://www.nature.com/articles/s41586-023-05963-3
- Marko (2019), “DNA-segment-capture model for loop extrusion by structural maintenance of chromosome (SMC) protein complexes,” *Nucleic Acids Research*. DOI: https://doi.org/10.1093/nar/gkz497

**LUMEN research gap:** Use two coordinate systems in the model: motor position along DNA and DNA contour displacement through or around the motor. Measure motor velocity separately from loop-growth rate.

## DL1.04 — Shape-driven movement and conformational coupling

**Established finding:** DNA is a semiflexible polymer that bends, twists, folds, loops, and changes conformation. Confinement and applied forces can change its shape; conformational changes may influence translocation. Shape change alone does not prove net translation.

- Frykholm et al. (2022), “DNA in nanochannels: theory and applications,” *Quarterly Reviews of Biophysics*. https://doi.org/10.1017/S0033583522000044
- “Conformational Analysis of Single DNA Molecules Undergoing Entropically Induced Motion in Nanochannels,” open access: https://pmc.ncbi.nlm.nih.gov/articles/PMC1471858/
- Storm et al. (2005), “Translocation of double-strand DNA through a silicon oxide nanopore,” *Physical Review E*. https://doi.org/10.1103/PhysRevE.71.051903

**LUMEN research gap:** Separate conformational state transitions from center-of-mass displacement. Test whether a defined shape cycle produces a measurable directional displacement under a specified asymmetric constraint or external drive.

## Cross-branch synthesis

A scientifically meaningful integrated ATA-DNA model should not assume that one molecule performs every role. Treat attachment, pathway navigation, motor activity, polymer conformation, and adaptation as modular functions. Test whether their coordination improves a preselected metric over simpler baselines.

## Evidence status

- **Established:** supported by the cited literature in the specific systems described.
- **LUMEN proposal:** architecture or hypothesis requiring testing.
- **Simulation:** output from a stated abstract model; not biological evidence.
- **Validated discovery:** reserved for independently reproducible experimental or computational findings.


## 5. 2026 artificial protein walker — Tumbleweed

- Nilsson et al. (2026), “Clocked stepping of an artificial protein walker along a DNA track,” *Nature Nanotechnology* 21, 987–995. Published 6 July 2026. https://doi.org/10.1038/s41565-026-02211-3
- The reported Tumbleweed system is an engineered three-legged **protein** walker whose ligand-gated DNA-binding domains interact with ordered sites on a designed DNA track. The study reports externally controlled directional 16 nm steps and up to 11 steps in the demonstrated conditions.
- Classification: protein-assisted movement along DNA / engineered protein walker. The DNA is the track; this is not evidence that an unmodified DNA polymer autonomously walks.
- Relevance to LUMEN-DL1: use as a literature comparator for attachment sequencing, track-site order, ligand-controlled binding/release, stepping direction, processivity, and timing. Do not treat its measured performance as a parameter set for the current toy simulator without matching definitions and calibration.
- Evidence status: published experimental result in the specific engineered system; not validation of ATA-DNA.
