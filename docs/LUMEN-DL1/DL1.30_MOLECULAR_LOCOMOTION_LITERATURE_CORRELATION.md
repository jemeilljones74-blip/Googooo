# DL1.30 — Molecular Locomotion Literature Correlation

**Date:** 2026-12-25  
**Program:** LUMEN-DL1  
**Research owner:** Jemeill Llamar Jones  
**Status:** Literature synthesis; no biological validation

## Objective

Relate the existing DL1 synthetic graph experiments to experimentally studied molecular locomotion without treating an algorithmic analogy as a molecular mechanism. This milestone identifies comparable concepts, non-comparable observables, evidence gaps, and the next defensible research steps.

## Executive findings

1. **Attachment is a useful shared abstraction, not a shared molecular event.** DNA walkers bind through sequence-specific hybridization to track footholds; protein motors bind through motor-domain interactions with cytoskeletal filaments. The chemistry, geometry, and kinetics differ.
2. **Directionality is energy-coupled and mechanism-specific.** ATP hydrolysis can bias stochastic stepping in protein motors. DNA walkers may use fuel-strand hybridization, strand displacement, or enzyme-assisted fuel processing. A graph's preferred edge is only a prescribed software rule; it does not represent these chemical cycles.
3. **Thermal fluctuations matter at molecular scale.** Brownian motion is not equivalent to a software random-number draw. In molecular motors, chemical-state transitions and an energy source rectify stochastic motion away from equilibrium.
4. **Detachment and processivity are measurable biological properties.** DL1's attachment state and route completion can motivate future model variables, but graph ticks and completion rates are not physical run lengths, step rates, or processivity.
5. **Obstacle response is not yet a valid molecular comparison.** DL1.26–DL1.29 use supplied graph obstacles and route schedules. A molecular comparison would require a defined track geometry, experimentally characterized obstacles, and measured motor behavior under stated conditions.

## Mechanism comparison

| System | Moving object and track | Attachment / stepping basis | Energy and directionality | Evidence that can be compared cautiously |
|---|---|---|---|---|
| Synthetic DNA walker | DNA construct on a DNA foothold track | Complementary base pairing; toehold-mediated strand displacement can exchange footholds | Fuel strands and, in some designs, enzyme-assisted fuel processing; sequence/track design biases progression | Step count, step rate, track occupancy, yield, detachment, and cargo transport—only when the same design and conditions are specified |
| Kinesin family motor | Protein motor on microtubules | Motor domains bind and release from tubulin sites through a nucleotide-coupled cycle | ATP hydrolysis drives a nonequilibrium chemomechanical cycle; Brownian fluctuations contribute to stepping | Step size, velocity, run length, force/load response, ATP coupling, and detachment—keep each observable and assay distinct |
| Dynein family motor | Protein motor on microtubules | ATPase motor domain interacts with microtubule; mechanochemical cycle differs from kinesin | ATP-driven, structurally complex stepping and force generation | Motility, force, velocity, processivity, and load response under motor-specific assay conditions |
| Myosin family motor | Protein motor on actin filaments | Actin binding and release coupled to nucleotide state and conformational changes | ATP-driven cycle; power-stroke and Brownian-ratchet descriptions are useful limiting frameworks, not interchangeable universal explanations | Actin-based step/displacement, force, ATPase kinetics, and load response under defined conditions |
| DNA-programmed protein-motor hybrid | Protein motor on a DNA-organized or DNA-patterned substrate | DNA nanostructure defines geometry; protein motor performs its own biochemical cycle | Depends on the protein motor and assay; DNA architecture is not itself the motor's energy source | Geometry and placement can be studied separately from motor kinetics |

## Mapping to DL1 concepts

| DL1 concept | Literature analogue | Validity boundary |
|---|---|---|
| Attached / detached state | Track-bound and unbound molecular states | A binary state is a coarse abstraction; molecular binding has multiple chemical states and rates |
| Discrete graph step | A measured motor step or DNA-walker foothold transition | Only a conceptual analogy until spatial scale, chemistry, and measured transition rates are explicitly modeled |
| Randomized trials | Replicate experiments / stochastic trajectory ensembles | Reproducible software seeds are not thermal fluctuations or experimental replicates |
| Preferred route / directional bias | Chemically biased forward/backward transition probabilities | A software preference is not an energy-coupled chemical mechanism |
| Obstacle and rerouting | Motor-track obstacles, defects, roadblocks, or altered track geometry | Requires a defined molecular obstacle and empirical response data; current DL1 obstacle schedules are prescribed graph inputs |
| Congestion / cooperative walkers | Multiple motors or walkers sharing a substrate | Biological coordination requires interaction rules and measurements; node reservations are not molecular communication |
| Weighted movement cost | Candidate bookkeeping metric | Not ATP consumption, free energy, work, heat, efficiency, or thermodynamic cost |
| Adaptive replanning | State-dependent response to environmental change | Current algorithm uses known scheduled graph changes; it does not sense, predict, learn, or reproduce biological adaptation |

## Key mechanistic distinctions

### DNA walkers

DNA walkers are engineered nucleic-acid machines, not naturally occurring protein motors. Their movement can be programmed through complementary sequence recognition and strand-displacement reactions. Some designs use external fuel strands; others use enzyme-assisted cycles. Track architecture, foothold sequence, fuel design, and walker configuration strongly affect the mechanism. A graph path can represent the order of available footholds, but not hybridization free energies, reaction kinetics, or strand-exchange chemistry.

### Protein motors

Kinesin, dynein, and myosin are distinct motor-protein families with different tracks and mechanochemical cycles. Kinesin and dynein generally move on microtubules; myosins move on actin. ATP hydrolysis powers nonequilibrium cycles. Brownian motion contributes to molecular-scale movement, while chemical transitions bias the probability of productive steps. Brownian-ratchet and power-stroke descriptions are mechanistic frameworks; neither should be assigned indiscriminately to every motor or every step.

### Brownian motion and energy

A software random draw is an abstract stochastic input. It does not reproduce thermal forces, solvent interactions, molecular conformational dynamics, or chemical-state kinetics. Likewise, DL1.29's weighted cost proxy is a dimensionless algorithmic score and must not be interpreted as molecular energy or efficiency.

## Evidence and interpretation controls

- Keep DNA walkers, kinesin, dynein, myosin, and hybrid systems as separate mechanism classes.
- Do not combine step size, step rate, velocity, run length, force, ATP turnover, and transport yield into one score.
- Any quantitative comparison must identify the primary study, exact construct/motor, track, assay, conditions, observable, units, sample size, uncertainty, and source location.
- Review articles are suitable for mechanism orientation; quantitative entries require traceable primary studies and extraction of the actual reported values.
- A simulation result is computational evidence about the implementation only. It does not validate a biological hypothesis.
- The term “tunneling” in earlier DL1 documentation is a phenomenological software label and must not be equated with quantum tunneling or a molecular transport mechanism.

## Research gaps and next steps

1. Audit the existing primary-source evidence ledger against the original papers and supporting information; preserve missing values as unknown.
2. Select one narrowly defined mechanism for any future quantitative model—for example, a specific kinesin construct on microtubules or a specified DNA walker/track/fuel design.
3. Build a separate stochastic state model with chemically meaningful states and transition rates only after primary-source parameters and conditions are extracted.
4. Validate predictions against independent measurements not used to set parameters.
5. Add explicit thermodynamic accounting only when energy input, chemical products, work, and units are supported by the source data.

## Selected literature

1. Yildiz, A. “Mechanism and regulation of kinesin motors.” *Nature Reviews Molecular Cell Biology* 26, 86–103 (2025). Published online 2024. https://doi.org/10.1038/s41580-024-00780-6
2. “The motive forces in DNA-enabled nanomachinery.” Review of DNA nanomachine actuation and walker mechanisms. https://pmc.ncbi.nlm.nih.gov/articles/PMC10973203/
3. “An introduction to ratchets in chemistry and biology.” *Materials Horizons* (2017). https://doi.org/10.1039/C7MH00062F
4. Nishiyama, M. et al. “Single molecule processes on the stepwise movement of ATP-driven molecular motors.” *BioSystems* 71 (2003), 145–156. https://doi.org/10.1016/S0303-2647(03)00122-9
5. “Molecular Ratchets and Kinetic Asymmetry: Giving Chemistry Direction.” *Angewandte Chemie International Edition* (2024). https://doi.org/10.1002/anie.202400495
6. “Stochastic mechano-chemical kinetics of molecular motors: A multidisciplinary enterprise from a physicist’s perspective.” *Physics Reports* 529 (2013), 1–197. https://doi.org/10.1016/j.physrep.2013.03.005

## Conclusion

DL1's graph-navigation, attachment-state, repeated-trial, topology, and cost-proxy work provides a useful computational scaffold for asking disciplined questions about movement. The literature shows that real molecular locomotion depends on molecular structure, chemical-state transitions, energy coupling, thermal fluctuations, and assay conditions absent from the current graph model. The next scientific advance is therefore not to claim biological equivalence, but to choose one experimentally characterized mechanism and build a separately validated, parameterized model.
