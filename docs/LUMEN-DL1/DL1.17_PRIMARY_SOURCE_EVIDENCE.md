# DL1.17 — Primary-Source Quantitative Evidence Ledger

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / source-indexed evidence collection

## Objective
Begin replacing broad mechanism descriptions with traceable observations from primary experimental papers. Every record identifies its moving system, observable, units, conditions, method, source, and limitations.

## Pilot records
The machine-readable ledger is `data/dl1_primary_evidence.json`. It currently indexes:
- Conventional kinesin step amplitude and ATP coupling from Coy, Wagenbach & Howard (1999).
- Kinesin step size and ATP coupling from Schnitzer & Block (1997).
- DNA acrobat walker stepping rate and long-range displacement from Li et al. (2018).
- DNA biped walking-dynamics study by Khara et al. (2018), with no numeric values entered yet.
- Kinesin processivity observations from Hancock & Howard (1999).

## First cross-mechanism distinction
The cited kinesin studies report approximately 8 nm stepping coupled to ATP hydrolysis. The DNA acrobat study reports a toehold-exchange stepping rate approaching 1 s^-1 and travel over hundreds of nanometres within 10 minutes. These are different systems, observables, and experimental conditions. They must not be collapsed into one “DNA walking speed” or ranked as if measured under a common protocol.

## Data integrity rules
1. Approximate phrases (“approaching,” “hundreds,” “several”) remain approximate; no fabricated exact values.
2. Missing numeric data remain null or absent until extracted from the primary paper.
3. Reported uncertainty is retained with its original definition; an unknown uncertainty is explicitly null.
4. Each measurement is bound to its construct, assay, concentration, load, track, and measurement method where reported.
5. Cross-study comparisons require unit harmonization and a comparability review.
6. Review articles may guide discovery but are not substituted for primary experimental sources.
7. No model-derived value is relabeled as an experiment.

## Sources
- Coy DL, Wagenbach M, Howard J. (1999). “Kinesin Takes One 8-nm Step for Each ATP That It Hydrolyzes.” *J Biol Chem* 274(6):3667–3671. DOI: [10.1074/jbc.274.6.3667](https://doi.org/10.1074/jbc.274.6.3667).
- Schnitzer MJ, Block SM. (1997). “Kinesin hydrolyses one ATP per 8-nm step.” *Nature* 388:386–390. DOI: [10.1038/41111](https://doi.org/10.1038/41111).
- Li J et al. (2018). “Exploring the speed limit of toehold exchange with a cartwheeling DNA acrobat.” *Nature Nanotechnology* 13:723–729. DOI: [10.1038/s41565-018-0130-2](https://doi.org/10.1038/s41565-018-0130-2).
- Khara DC et al. (2018). “DNA bipedal motor walking dynamics: an experimental and theoretical study of the dependency on step size.” *Nucleic Acids Research* 46(3):1553–1561. DOI: [10.1093/nar/gkx1282](https://doi.org/10.1093/nar/gkx1282).
- Hancock WO, Howard J. (1999). “Kinesin’s processivity results from mechanical and chemical coordination between the ATP hydrolysis cycles of the two motor domains.” *PNAS* 96(23):13147–13152. DOI: [10.1073/pnas.96.23.13147](https://doi.org/10.1073/pnas.96.23.13147).

## Next extraction pass
Read the full text and supporting information for each source, capture exact experimental conditions, replicate counts, distributions, uncertainty definitions, and figure/table locations. Do not add a value to a cross-study comparison until the source and units are verified.
