# DL1.31 — Kinesin-1 Mechanism Parameter Study

**Research owner:** Jemeill Llamar Jones  
**Date:** 2026-12-25  
**Status:** Literature-derived parameter framework; no new molecular simulation or biological validation.

## Objective

Define a reproducible, mechanism-specific evidence framework for a future kinesin-1 stochastic model. The purpose of this milestone is to identify candidate observables, report literature values with their assay context, and prevent unlike measurements from being combined as if they were universal constants.

## Scope lock

This milestone concerns conventional kinesin-1 moving on microtubules. It does not pool other kinesin families, dynein, myosin, DNA walkers, or hybrid DNA/protein systems. It does not claim that DL1 graph walkers reproduce kinesin.

## Literature-grounded reference observations

| Observable | Literature-reported reference | Context and caution |
|---|---:|---|
| Kinesin-1 center-of-mass step | Approximately 8 nm | Repeatedly reported for conventional kinesin-1; assay and construct still matter. |
| ATP coupling | Approximately one ATP hydrolyzed per 8-nm advance under commonly studied conditions | Not a universal statement for all loads, nucleotide states, constructs, or all kinesin family members. |
| Zero-load velocity | Approximately 1 µm/s in a commonly cited in-vitro reference condition | Depends on ATP concentration, construct, temperature, buffer, and assay. |
| Stall force | Commonly reported around 5–7 pN; some experiments report values outside this range | Depends on ATP concentration, geometry, loading direction, and measurement protocol. |
| Run length | Often around 0.9–1 µm in selected conventional kinesin-1 assays | Processivity is load-dependent; literature values differ with construct, assay, and analysis. |

These are orientation values, not a merged calibration dataset. Do not use them as a single internally consistent parameter set. For a quantitative model, each value must be traced to a primary study and matched to its conditions.

## Evidence notes

### Classic force-clamp study

Visscher, Schnitzer & Block (1999), *Nature* 400, 184–189, DOI: 10.1038/22146. The study used a molecular force clamp to examine single kinesin molecules under controlled loads and ATP concentrations. It reported approximately 8-nm steps and tight coupling to ATP hydrolysis over a broad force range, while also showing that stall force and kinetic behavior depend on ATP concentration and load.

### Mechanochemical cycle and regulation

Yildiz (2025), *Nature Reviews Molecular Cell Biology* 26, 86–103, DOI: 10.1038/s41580-024-00780-6. This review synthesizes structural and functional evidence on ATP-driven kinesin motility, regulation, microtubule interactions, and cargo-related factors. It is a mechanism overview, not a substitute for extracting primary-study numbers.

### Head coordination

“Kinetic regulation of kinesin’s two motor domains coordinates its stepping along microtubules” (2025), available at https://pmc.ncbi.nlm.nih.gov/articles/PMC12005725/. This study emphasizes distinct kinetic regulation of the leading and trailing heads. A future model should not assume the two heads have identical transition rates in every nucleotide and binding state.

### Load and nucleotide effects

Karnawat et al. (2026), “ATPγS substantially defeats the biasing mechanism for kinesin steps,” *Nature Communications* 17, 2891, DOI: 10.1038/s41467-026-69573-z. The study reports that nucleotide analogue concentration changes directional bias and proposes an Await-Isomerisation state. This reinforces that nucleotide identity and concentration must be represented explicitly when interpreting stepping behavior; ATPγS results must not be substituted for ATP conditions.

### Load-dependent processivity

The review “On the use of thermal forces to probe kinesin’s response to force” (2023), available at https://pmc.ncbi.nlm.nih.gov/articles/PMC10644364/, summarizes kinesin-1 single-molecule measurements, including load-dependent velocity and run length. It notes that detachment probability varies with force direction and magnitude. Values summarized in reviews should be traced back to their cited primary studies before calibration.

## Parameter ledger schema

Every future extracted datum must have one row with these fields:

- `parameter_id`: stable identifier.
- `observable`: e.g. step_size, velocity, stall_force, run_length, detachment_rate, ATP_turnover.
- `value`, `unit`, and `uncertainty`: never omit units; use null if not reported.
- `motor_construct`: exact species, isoform, sequence/construct, dimer or monomer state where available.
- `track`: microtubule preparation and relevant geometry or polarity.
- `assay`: optical trap, force clamp, fluorescence tracking, biochemical assay, etc.
- `conditions`: ATP/nucleotide concentration, temperature, buffer, load magnitude/direction, and other reported conditions.
- `sample_size` and `analysis_method`: use null if not reported.
- `source_doi_or_url`, `source_section_or_figure`, and `primary_or_review`.
- `extraction_status`: unverified, extracted, independently checked.
- `notes`: limitations and any discrepancy with other studies.

Missing values must remain unknown; do not infer them from graphs or abstracts without a documented extraction method. Do not average results across different constructs or assays without a justified harmonization protocol.

## Proposed model boundary

A later model may use a continuous-time or discrete-state stochastic process with explicitly defined chemical/mechanical states, for example:
- two motor heads, each with its own microtubule-bound/unbound and nucleotide-state labels;
- ATP binding, hydrolysis, product release, and neck-linker-associated transitions only when supported by a chosen mechanochemical scheme;
- forward/backward stepping and detachment transitions;
- external load and ATP concentration as controlled conditions.

The state diagram and rate constants must be selected from one specified primary-study mechanism or a clearly identified synthesis. Do not invent rate constants or fit to one dataset and call the same dataset independent validation.

## Validation plan

1. Choose one exact kinesin-1 construct and one compatible microtubule assay.
2. Extract step size, dwell-time distribution, velocity, run length, detachment behavior, force response, and ATP conditions from primary studies.
3. Record uncertainty, sample size, assay conditions, and source locations.
4. Implement a stochastic model only after the state scheme and parameters are documented.
5. Fit or calibrate using a declared training subset; reserve independent conditions or studies for validation.
6. Compare predictions and measurements with uncertainty intervals and report failed predictions as well as successful ones.

## Explicit non-claims

This milestone is a literature-based parameter plan. It does not establish a new biological discovery, does not measure actual energy efficiency, does not prove a specific Brownian-ratchet or power-stroke interpretation, and does not provide manufacturing-ready molecular engineering instructions. DL1.29's graph cost proxy remains dimensionless and is not ATP consumption or free energy.

## Conclusion

Kinesin-1 offers a well-studied starting point because its stepping, ATP coupling, force response, and processivity have been measured with single-molecule methods. The next defensible advance is a traceable, condition-specific parameter ledger followed by a separately validated stochastic model—not direct insertion of headline values into the existing graph walker.
