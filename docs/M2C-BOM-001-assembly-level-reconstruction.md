# M2C-BOM-001 — Assembly-Level Bill of Materials (Reconstruction Draft)

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.2 — RECONSTRUCTION DRAFT / PENDING SOURCE RECONCILIATION  
**Originator / owner:** Jemeill Llamar Jones  
**Basis:** M2C-ASSY-001 Rev 0.2; M2C-ICD-001 Rev 0.1; M2C-GA-001 Rev 0.1  
**Supersession:** This reconstruction does not claim to reproduce or supersede the missing original M2C-BOM-001 Rev 0.1.

## 1. Purpose and limitations
This document consolidates the assembly-level inventory explicitly identified by the extant M2-C assembly and interface records. It is a controlled planning BOM, not a procurement BOM, manufacturing BOM, or fabrication release. No manufacturer, model, part number, material, quantity, rating, tolerance, or supplier is invented. Values not established by source evidence are marked TBD or NOT SELECTED.

The original BOM Rev 0.1 is referenced by M2C-ASSY-001 but is not present in the repository tree audited for this revision. Recover it and reconcile every row before declaring this reconstruction the authoritative successor.

## 2. Assembly-level inventory
| Item | Assembly ID | Description / function | Canonical identity / interface | Qty | Part selection / evidence state |
|---:|---|---|---|---|---|
| 1 | M2C-B01 | Structural frame; supports guarded work volume and mounting datums | M2C-FRM-001 | TBD | NOT SELECTED; source drawing and load requirements open |
| 2 | M2C-B02 | XY/Z positioning assembly | M2C-XY-001; M2C-Z-001 | TBD | NOT SELECTED; travel, payload and accuracy requirements open |
| 3 | M2C-B03 | Removable, keyed sample carrier with repeatable datum and retention | M2C-SMP-001 | TBD | Concept function defined; dimensions/material/retention not frozen |
| 4 | M2C-B04 | Optical imaging assembly, calibrated imaging path and controlled illumination | M2C-IMG-001 | TBD | NOT SELECTED; sensor, lens, illumination and field-of-view budget open |
| 5 | M2C-B05 | Independent dimensional/position metrology | M2C-MET-001 | TBD | NOT SELECTED; range, resolution and uncertainty budget open |
| 6 | M2C-B06 | Data acquisition and immutable raw-record preservation | M2C-DATA-001 | TBD | NOT SELECTED; interfaces, sampling and retention requirements open |
| 7 | M2C-B07 | Control assembly; sequencing, state management, limits and fault logging | M2C-CTRL-001 | TBD | NOT SELECTED; controller and I/O architecture open |
| 8 | M2C-B08 | Conventional power configuration | M2C-PWR-001 | 1 configuration | Baseline domain defined; source, load schedule and component ratings open |
| 9 | M2C-B09 | Separate energy-harvesting research configuration | M2C-HARV at M2C-PWR-001 boundary | 0 or 1 alternate configuration | Research-only; isolated measurement boundary; no bus integration approved |
| 10 | M2C-B10 | Safety and guarding subsystem | M2C-SAF-001 | TBD | NOT SELECTED; risk assessment and safety architecture open |
| 11 | M2C-B11 | Calibration references serving imaging and metrology | M2C-IMG-001 / M2C-MET-001 | TBD | Reference artifact types and traceability requirements open |
| 12 | M2C-B12 | Approved sample materials | Sample specification not frozen | TBD | No sample class approved; requirements baseline open |
| 13 | M2C-B13 | Mechanical, electrical and data interconnect kit | Interfaces ICD-01 through ICD-10 | TBD | NOT SELECTED; interface drawings and component compatibility open |
| 14 | M2C-B14 | Passive placement/handling tool interface | M2C-TOOL-001 | TBD | Distinct canonical subsystem; absent as a separate row in referenced BOM Rev 0.1; reconcile explicitly |

## 3. Configuration rules
1. M2C-B08 is the conventional baseline. M2C-B09 is a separate alternate research configuration and must not be counted as a parallel operating source.
2. M2C-TOOL-001 is a distinct canonical subsystem. Its inclusion here closes an assembly-level inventory omission; it does not approve a selected tool or energized process head.
3. M2C-B11 calibration references are not substitutes for independent metrology instrumentation.
4. Donor-machine or shared components remain candidates only until identity, revision, ratings, interfaces, condition, calibration and safety suitability are documented.
5. Quantities marked TBD must be resolved from the controlled design and assembly breakdown; do not interpret TBD as one.
6. No line in this planning BOM authorizes procurement, fabrication, wiring, energization or operation.

## 4. Part-level completion fields
For each assembly, the procurement/manufacturing BOM must add, where applicable: unique item number; parent assembly; manufacturer; exact manufacturer part number and revision; description; quantity and unit; material/finish; critical ratings; approved substitute status; datasheet/certificate reference; interface drawing; lifecycle/availability; supplier quote/reference; inspection requirements; and configuration applicability.

Every selected item must be traceable to a requirement and a controlled interface. Manufacturer data must be checked against actual operating conditions and applicable safety requirements. Any proposed substitute requires documented equivalence review and approval.

## 5. Reconciliation and release actions
| Action | Required evidence | Status |
|---|---|---|
| Recover original BOM Rev 0.1 | Original file, revision, provenance and hash | OPEN — SOURCE NOT IN REPOSITORY |
| Compare original rows against this reconstruction | Row-by-row disposition and retained history | OPEN |
| Reconcile M2C-TOOL-001 | Approved tool definition and BOM mapping | OPEN |
| Freeze requirements and interfaces | Approved requirements, drawings and ICD | OPEN |
| Select exact components | Manufacturer datasheets and compatibility review | OPEN |
| Resolve quantities and parent-child structure | Assembly breakdown and controlled quantities | OPEN |
| Complete procurement/manufacturing BOM | Reviewed part-level BOM with sourcing and inspection data | NOT RELEASED |
| Independent BOM review | Signed review record and disposition | OPEN |

## 6. Status and attribution
**RECONSTRUCTION DRAFT / PENDING REVIEW — NOT FOR PROCUREMENT OR FABRICATION.** This document makes the assembly inventory explicit using existing project records; it does not establish that a physical machine is complete or that exact parts have been selected.

Project originator and owner: **Jemeill Llamar Jones**. LUMEN is an initiative of **MANSA AURUM LUMEN VENTURES, INC.** Preserve source records and prior revisions. Changes to assembly identity, configuration, quantities or component selection require controlled revision and review.
