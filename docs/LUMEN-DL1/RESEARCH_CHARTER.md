# LUMEN-DL1 — DNA Locomotion & Adaptive Molecular Systems

**Program owner and originator:** Jemeill Llamar Jones  
**Mission:** CREATE. DISCOVER. IMPROVE. CONTRIBUTE.  
**Program status:** DRAFT / proposed research architecture

## 1. Purpose

Investigate four meanings of “DNA walking” without conflating DNA motion with movement of proteins or engineered DNA-based devices:

1. **DNA self-motion / translocation:** movement of DNA as a polymer, including externally driven translocation, conformationally coupled displacement, and movement relative to a surrounding structure. Distinguish whole-molecule translation from local propagation of a conformational change.
2. **Surface or track walking:** engineered DNA walkers that bind, release, and rebind to designated footholds on DNA-origami or other molecular tracks. The walker is a constructed molecular assembly; the track and walker may both contain DNA.
3. **Protein-assisted movement:** motor proteins and DNA-processing complexes that translocate along DNA, move DNA through a complex, or reorganize DNA. Record explicitly which object moves relative to which reference frame.
4. **Shape-driven movement:** motion associated with DNA bending, twisting, folding, looping, compaction, and shape transitions. Separate shape change from net translation and measure any coupling between them.

The program investigates whether an adaptive architecture can coordinate these mechanisms. “ATA-DNA” is a LUMEN engineering concept label, not a naturally occurring biological subsystem.

## 2. Scientific baseline and terminology

- DNA is a polymer; it does not possess legs, metabolism, or autonomous locomotion in the organism-like sense.
- DNA-based molecular walkers are engineered systems whose motion is produced by molecular interactions, strand displacement, enzymes, or other energy inputs.
- Protein motors can move along DNA or move/reorganize DNA. Avoid saying “DNA walks” when the motor protein is the moving object.
- DNA shape changes are real, but bending or looping alone does not establish net locomotion.
- Every claim must identify the moving object, reference frame, energy source, track or medium, and measured output.

## 3. ATA-DNA functional architecture

- **Attachment:** reversible binding, recognition, occupancy, detachment rate, and track affinity.
- **Tunneling / pathway navigation:** movement through a defined track, pore, channel, or crowded/structured environment. “Tunneling” is a pathway-engineering label, not quantum tunneling unless quantum transport is specifically measured.
- **Locomotion:** displacement, step length, directionality, velocity, run length, pause frequency, and processivity.
- **Shape control:** conformation, curvature, torsion, loop size, and transition rates.
- **Adaptation:** state selection based on measured environmental inputs, with stability and energy constraints.

## 4. Comparative model

For each mechanism, record the moving entity and reference frame; energy source and coupling mechanism; track, substrate, or medium; step-size distribution and forward/backward probabilities; attachment and detachment kinetics; velocity, run length, pause and stall behavior; environmental dependencies; reversibility, error rate, and reproducibility.

A minimal directional stepping model is:

v = l × r × (p_forward − p_backward)

where l is mean step length, r is attempted step rate, and p_forward and p_backward are directional step probabilities. This is a simplified model, not a universal molecular law.

A simple energy-accounting constraint is:

available free-energy input ≥ useful mechanical work + dissipated energy

The free-energy source must be specified for each real system. Do not assume all walkers use ATP; DNA strand displacement and other reaction networks can supply chemical free energy.

## 5. Research hypotheses — not findings

- H1: A multi-state attachment controller may improve track retention while permitting forward progress.
- H2: Shape state may alter step directionality or pathway access.
- H3: A controller that switches movement modes based on measured conditions may outperform a fixed-mode controller in a defined simulated environment.
- H4: Combining attachment, pathway navigation, and conformational control may improve a chosen metric, but may also increase energy cost and failure modes.

Each hypothesis requires a falsifiable prediction, baseline comparator, parameter range, and predeclared metric.

## 6. Simulation plan

Phase 1 uses an abstract stochastic simulator, not molecular dynamics:
- self-translocation as biased polymer displacement;
- surface walker as alternating two-foot attachment;
- protein-assisted movement as energy-coupled stepping;
- shape-driven movement as conformational cycles coupled to displacement;
- adaptive mode as a controller choosing among mechanisms from environmental state.

Outputs: net displacement, velocity, directionality, run length, detachment frequency, energy proxy, and mode-switch count.

The first software model is exploratory only. Its parameters are dimensionless or illustrative until calibrated against published experimental measurements. It must not be presented as a prediction of actual molecular behavior.

## 7. Validation gates

1. Terminology review: identify moving object and reference frame for every mechanism.
2. Literature evidence table: primary paper, organism/system, method, direct observation, limitations.
3. Model verification: unit tests for boundaries, probabilities, deterministic seed reproducibility, and conservation/accounting checks.
4. Sensitivity analysis: vary step length, rates, attachment lifetime, bias, and shape-coupling parameters.
5. Calibration: use published quantitative measurements only where methods and units are compatible.
6. Independent reproduction: rerun the model and compare results.
7. Experimental proposal: only after literature and computational review; any wet-lab work requires qualified institutional supervision and appropriate biosafety review.

## 8. Evidence status and provenance

- Established mechanism: supported by primary literature.
- LUMEN proposed architecture: design concept only.
- Simulated result: output of an explicitly stated abstract model.
- Validated discovery: reserved for independently reproducible evidence.

No novelty, biological proof, manufacturing readiness, or experimental validation is claimed by this charter.

## 9. Deliverables

- DL1.01–DL1.04: four mechanism evidence reviews.
- DL1.05: integrated ATA-DNA architecture specification.
- DL1.06: abstract simulator and tests.
- DL1.07: parameter sensitivity and comparison report.
- DL1.08: technical contribution package with references, model limits, and reproducibility record.
