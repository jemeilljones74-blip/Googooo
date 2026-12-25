# DL1.16 — Evidence Framework and Claim Ledger

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / research evidence framework  
**Mission:** CREATE. DISCOVER. IMPROVE. CONTRIBUTE.

## Purpose

DL1.16 creates a traceable boundary between what a source reports, what a model computes, what a theory proposes, and what a review summarizes. It prevents a simulated output, qualitative analogy, or unverified interpretation from being represented as a measured molecular result.

## Evidence classes

| Class | Meaning | Permitted interpretation |
|---|---|---|
| `experimental_observation` | A result reported from an experiment with a described observable and method. | Source-reported observation; independent reproduction must be separately recorded. |
| `computational_result` | Output from a specified computational model or analysis. | Result of that model and its stated assumptions, not a physical observation. |
| `theoretical_claim` | A proposed or derived explanation, mechanism, or prediction. | Theory requiring comparison with evidence. |
| `review_summary` | A synthesis of prior publications. | Secondary-source summary, not a new experiment. |

## Required record fields

Each ledger entry records:
- Stable record ID and concise claim.
- Evidence class and source identifier (DOI, PMID, repository/version, or equivalent).
- Observable: the quantity or event actually reported (for example, track position, attachment occupancy, stepping rate, or detachment event).
- Conditions: source-reported system, environment, and relevant experimental or computational settings.
- Units: explicit physical units for physical measurements; use `dimensionless` only for explicitly dimensionless model quantities.
- Method and uncertainty: source-reported measurement/analysis method and uncertainty, or an explicit statement that the information was not extracted/reported.
- Limitations and validation status.

A numeric measurement cannot be entered as experimental evidence without a source identifier, observable, conditions, units, and method. Unknown information remains unknown; do not fill gaps with estimates. A structurally valid record is not a scientific truth check.

## DL1 measurement vocabulary

| Topic | Observable to record | Do not conflate with |
|---|---|---|
| Attachment | Bound fraction, contact occupancy, residence time, or source-defined attachment event | Directional movement |
| Detachment | Detachment event rate/probability or residence-time distribution | A pause or a backward step |
| Locomotion | Position change in a named coordinate frame; step size/rate where reported | Movement of a different object in the same assembly |
| DNA translocation | DNA contour-coordinate or polymer position change | A surface walker moving along a track |
| Energy | Identified input (e.g. ATP turnover or fuel-strand reaction) and separately measured output/work | A generic simulator “energy unit” |
| Barrier/pathway navigation | Explicitly defined barrier observable and measurement/model method | Quantum tunneling unless quantum tunneling is specifically established |

For every movement claim, identify the moving object (DNA polymer, protein motor, DNA walker, or assembled complex) and the coordinate frame. For every energy claim, separate input, coupling mechanism, and mechanical output. For every adaptation claim, state whether the response is a fixed rule, feedback control, biochemical regulation, or demonstrated learning.

## Validation states

- `reported`: source contains the described claim; no independent reproduction implied.
- `independently_reproduced`: a separately documented replication supports the same observable under comparable conditions.
- `unverified`: source or method is incomplete, or the claim has not been checked.

These are evidence states, not approval grades. Use source-specific wording and retain contradictory results rather than averaging incompatible systems.

## Literature anchors for the registry

1. Zhang & Liu (2024), “The motive forces in DNA-enabled nanomachinery,” *iScience* 27(4), 109453. DOI: [10.1016/j.isci.2024.109453](https://doi.org/10.1016/j.isci.2024.109453). Review-level synthesis of force/energy mechanisms in DNA nanomachinery.
2. Yildiz (2025), “Mechanism and regulation of kinesin motors,” *Nature Reviews Molecular Cell Biology* 26, 86–103. DOI: [10.1038/s41580-024-00780-6](https://doi.org/10.1038/s41580-024-00780-6). Review of kinesin mechanochemistry and regulation.
3. Pan et al. (2015), “Recent progress on DNA based walkers,” *Current Opinion in Biotechnology*. DOI: [10.1016/j.copbio.2014.11.017](https://doi.org/10.1016/j.copbio.2014.11.017). Review of DNA walker design and characterization.
4. “Artificial Molecular Machines” (2016), *Chemical Reviews*. DOI: [10.1021/acs.chemrev.5b00146](https://doi.org/10.1021/acs.chemrev.5b00146). Review of artificial molecular-machine mechanisms.

These are literature anchors for classification, not a DL1-specific measured dataset. Individual primary experimental papers must be attached to any quantitative ledger entry.

## Software implementation

- `tools/dl1_evidence_registry.py` validates required provenance fields, evidence class, validation status, and numeric-measurement requirements.
- `tests/test_dl1_evidence_registry.py` covers complete records, missing experimental provenance, numeric measurement gates, computational limitations, duplicate IDs, defensive copying, and invalid classes.
- No numeric biological measurements are populated by this milestone. No wet-lab protocol, molecular design sequence, calibrated prediction, or physical validation is claimed.

## Acceptance criteria

1. Every entry has a stable ID, source, evidence class, observable, method, conditions, uncertainty, and limitations.
2. Experimental numeric entries require explicit units and source provenance.
3. Model outputs remain labeled computational and dimensionless unless calibrated to physical units with traceable evidence.
4. Movement records name the moving object and coordinate frame.
5. Energy records distinguish input from mechanical output.
6. Independent reproduction is never inferred from publication alone.
7. Conflicting or non-comparable mechanisms remain separate rather than being forced into one ranking.
