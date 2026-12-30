# M2C-ICD-001 — Interface Control Document
**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Parent records:** M2C-BOM-001 Rev 0.1; M2C-ASSY-001 Rev 0.2  
**Originator / owner:** Jemeill Llamar Jones  
**Enterprise:** MANSA AURUM LUMEN VENTURES, INC.

## 1. Purpose
This document establishes the interface-control register and the information that must be frozen before detailed drawings, procurement, or fabrication. It is not a released interface drawing or wiring schematic.

## 2. Identity control
Use the canonical subsystem identities already established for M2-C: M2C-FRM-001, M2C-XY-001, M2C-Z-001, M2C-SMP-001, M2C-TOOL-001, M2C-IMG-001, M2C-MET-001, M2C-CTRL-001, M2C-DATA-001, M2C-SAF-001 and M2C-PWR-001. Do not substitute provisional aliases introduced in earlier drafts. M2C-HARV is a separately controlled alternate research configuration at the power boundary, not an assumed replacement for M2C-PWR-001.

## 3. Interface control register
| Interface ID | Endpoints | Controlled characteristics | Required closure evidence |
|---|---|---|---|
| ICD-01 | FRM ↔ XY/Z | Mounting datums, load path, stiffness, vibration, alignment | Dimensioned interface drawing; structural review |
| ICD-02 | XY/Z ↔ SMP | Datum scheme, locating features, retention, repeatable removal | Dimensioned carrier drawing; repeatability test |
| ICD-03 | XY/Z ↔ TOOL | Tool datum, mounting, travel envelope, collision clearance, tool identity | Interface drawing; clearance review |
| ICD-04 | SMP/TOOL ↔ IMG | Field of view, working distance, focus, illumination, sample access | Optical layout and calibrated image test |
| ICD-05 | XY/Z ↔ MET | Measurement axes, range, resolution, uncertainty, independent reference | Metrology plan and calibration evidence |
| ICD-06 | IMG/MET ↔ DATA | Signal identity, units, sample rate, timestamp, calibration metadata, raw-data format | Data dictionary and acquisition test |
| ICD-07 | CTRL ↔ XY/Z/DATA | Commands, feedback, limits, state transitions, watchdog, faults, safe state | Interface definition and fault/state tests |
| ICD-08 | PWR ↔ loads | Voltage/current ratings, grounding, isolation, protection, disconnect, connectors | Approved electrical schematic and review |
| ICD-09 | SAF ↔ motion/power | Guarding, interlocks, emergency stop, independent limits, restart inhibition | Hazard review and functional test |
| ICD-10 | HARV ↔ power boundary | Source identity, conversion, storage, isolation, metering, safe disconnect | Separate energy-flow schematic and measured test |

## 4. Mechanical interface data
For each mechanical connection, freeze: datum reference frame; mating dimensions and tolerances; fastener specification and retention method; allowable load and moment; alignment requirement; access/maintenance envelope; materials and surface treatment; and inspection method. Numerical values are intentionally not invented where the controlling drawings and selected component specifications are not available.

## 5. Electrical and control interface data
For each powered or signal connection, freeze: source and destination; nominal and permitted voltage/current; peak/inrush behavior; connector and pin assignment; conductor/shield/ground treatment; isolation and protection; signal type and range; communications protocol and version; sampling/update rate; fault behavior; and safe-state behavior. No connection is approved by this document alone.

## 6. Imaging and metrology interface data
Freeze optical axis and datum relationship, field of view, working distance, resolution, illumination conditions, calibration artifact, measurement range, uncertainty budget, coordinate transform, timestamp synchronization and raw-data retention. Position command values must not be used as the sole evidence of achieved position.

## 7. Data contract
Each run record should identify machine configuration, subsystem revisions, sample/carrier ID, tool ID, recipe or procedure revision, calibration references, operator authorization, timestamps, raw image/measurement file identifiers, processing version, deviations and result status. Preserve raw records; derived results must remain linked to their source records.

## 8. Power configuration control
**Baseline:** conventional supply M2C-PWR-001 with separately specified and protected load domains. Ratings and wiring are pending component selection and qualified review.

**Alternate research configuration:** M2C-HARV, isolated and separately metered. Record harvested input, conversion/storage losses, auxiliary loads and net contribution over a defined interval. Do not claim self-sustaining operation or connect unverified output to the operating bus. Keep the two configurations' schematics and test records separate.

## 9. Interface verification
Each interface requires a unique drawing or controlled specification, inspection/test method, acceptance criteria, recorded result, reviewer and revision. Open interface deviations must be closed or formally dispositioned before design release.

## 10. Open inputs
- Authoritative M2 baseline drawing and confirmed meaning of the 24 × 18 × 18 in envelope.
- Frozen sample/process definition and target geometry.
- Selected positioning, imaging, metrology, controller and power components with manufacturer specifications.
- Mechanical datum scheme and tolerance budget.
- Electrical load schedule, protection and grounding design.
- Hazard analysis and independent safety review.
- Data dictionary, protocol choices and retention rules.

## 11. Status
**DRAFT / PENDING REVIEW — NOT A FABRICATION RELEASE.** No connector pinout, numerical tolerance, electrical rating, part number or compatibility approval is asserted without source evidence. This document does not authorize procurement, fabrication, energization or operation.

**Attribution:** LUMEN initiative, MANSA AURUM LUMEN VENTURES, INC.; originator and owner: Jemeill Llamar Jones.
