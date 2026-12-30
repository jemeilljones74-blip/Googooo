# M2C-DOC-001 — Engineering Document and Drawing Index

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Originator / owner:** Jemeill Llamar Jones  
**Purpose:** Identify the engineering records and drawing classes needed to maintain a coherent M2-C baseline.

## 1. Status conventions
- **PRESENT — DRAFT:** repository record exists but is not approved for release.
- **PRESENT — CONCEPT:** functional arrangement only; not a dimensioned drawing.
- **RECONSTRUCTION:** recreated from currently available records; original source is missing and must be reconciled.
- **REQUIRED — NOT PRESENT:** a required source/drawing class is not represented by a released controlled record.
- **NOT RELEASED / NOT PERFORMED:** no fabrication release or physical verification is claimed.

## 2. Existing controlled-record index

| Record | Current repository path | Current state | Role |
|---|---|---|---|
| M2C-ASSY-001 Rev 0.2 | docs/M2C-ASSY-001-assembly-integration-specification.md | PRESENT — PRELIMINARY / PENDING REVIEW | Assembly relationships and canonical subsystem mapping |
| M2C-ICD-001 Rev 0.1 | docs/M2C-ICD-001-interface-control-document.md | PRESENT — DRAFT | Parent interface-control register |
| M2C-GA-001 Rev 0.1 | docs/M2C-GA-001-general-arrangement.md | PRESENT — CONCEPT | Functional block arrangement; not to scale |
| M2C-ELEC-001 Rev 0.1 | docs/M2C-ELEC-001-electrical-architecture.md | PRESENT — DRAFT | Electrical architecture basis |
| M2C-CALC-001 Rev 0.1 | docs/M2C-CALC-001-calculation-basis.md | PRESENT — FRAMEWORK | Calculation methods/inputs; not a completed numerical design |
| M2C-TEST-001 Rev 0.1 | docs/M2C-TEST-001-verification-and-acceptance-plan.md | PRESENT — PLAN ONLY | Planned verification and acceptance evidence |
| M2C-BOM-001 Rev 0.2 | docs/M2C-BOM-001-assembly-level-reconstruction.md | PRESENT — RECONSTRUCTION | Assembly-level planning BOM; original Rev 0.1 absent |
| M2C-REQ-001 Rev 0.1 | docs/M2C-REQ-001-functional-requirements.md | PRESENT — DRAFT | 18 functional requirements; numeric allocations open |
| M2C-FRM-001 Rev 0.1 | docs/M2C-FRM-001-structural-design-basis.md | PRESENT — DRAFT | Structural frame design basis |
| M2C-XY-001 Rev 0.1 | docs/M2C-XY-001-xy-positioning-design-basis.md | PRESENT — DRAFT | XY positioning design basis |
| M2C-Z-001 Rev 0.1 | docs/M2C-Z-001-z-positioning-design-basis.md | PRESENT — DRAFT | Z positioning design basis |
| M2C-SMP-001 Rev 0.1 | docs/M2C-SMP-001-sample-carrier-design-basis.md | PRESENT — DRAFT | Sample carrier design basis |
| M2C-TOOL-001 Rev 0.1 | docs/M2C-TOOL-001-tool-interface-definition.md | PRESENT — DRAFT | Passive tool interface definition |
| M2C-IMG-001 Rev 0.1 | docs/M2C-IMG-001-imaging-design-basis.md | PRESENT — DRAFT | Imaging design basis |
| M2C-MET-001 Rev 0.1 | docs/M2C-MET-001-metrology-design-basis.md | PRESENT — DRAFT | Metrology design basis |
| M2C-CTRL-001 Rev 0.1 | docs/M2C-CTRL-001-control-architecture.md | PRESENT — DRAFT | Control architecture basis |
| M2C-DATA-001 Rev 0.1 | docs/M2C-DATA-001-data-acquisition-design-basis.md | PRESENT — DRAFT | Data acquisition and provenance basis |
| M2C-SAF-001 Rev 0.1 | docs/M2C-SAF-001-safety-architecture-basis.md | PRESENT — DRAFT | Safety architecture basis; no machine-specific risk assessment |
| M2C-PWR-001 Rev 0.1 | docs/M2C-PWR-001-conventional-power-design-basis.md | PRESENT — DRAFT | Conventional power basis |
| M2C-HARV Rev 0.1 | docs/M2C-HARV-energy-harvesting-research-basis.md | PRESENT — RESEARCH BASIS | Separate energy-harvesting research configuration |
| M2C-IFM-001 Rev 0.1 | docs/M2C-IFM-001-integrated-interface-matrix.md | THIS REVISION | Integrated interface ownership and closure evidence |
| M2C-VV-001 Rev 0.1 | docs/M2C-VV-001-requirements-verification-matrix.md | THIS REVISION | Requirement-to-verification traceability |
| M2C-DOC-001 Rev 0.1 | docs/M2C-DOC-001-engineering-document-and-drawing-index.md | THIS REVISION | Document/drawing index |
| M2C-CFG-001 Rev 0.1 | docs/M2C-CFG-001-configuration-baseline.md | THIS REVISION | Configuration and change-control baseline |

## 3. Missing source records and drawing classes
The current repository closure register records these source gaps:
- ER-038 Rev 0.1, referenced as controlling engineering-definition source.
- Original M2C-BOM-001 Rev 0.1.
- Original concept/source drawings establishing the envelope, orientation and datum scheme.

The following detailed drawing classes are required before design release and are not represented as released drawings:
1. General arrangement with confirmed envelope, coordinate axes, datums, guarding and service access.
2. Frame fabrication and inspection drawing set, including material/process notes and mounting interfaces.
3. XY and Z assembly/detail/interface drawings and motion envelope.
4. Sample carrier and passive tool interface drawings.
5. Imaging and metrology mounting/reference drawings.
6. Guarding, access-panel and safety-interface drawings.
7. Electrical schematics, wiring/interconnect drawings, grounding/bonding and enclosure layouts.
8. Cable routing and service-access drawings.
9. Calibration artifact/reference definition and measurement setup drawing.
10. As-built drawing set after any authorized physical build.

No dimensions, hole patterns, tolerances, material callouts, wiring/pinouts or component part numbers are supplied by this index.

## 4. Minimum drawing metadata
Every released drawing shall carry a unique drawing number, title, revision, sheet count, units, projection convention, scale or NOT TO SCALE designation, coordinate/datum references, material/process where applicable, tolerance authority, source/derived status, author/checker/approver, release date and linked requirements/interfaces. Superseded revisions remain archived and identifiable.

## 5. Change control
A change to an envelope, datum, interface, subsystem identity, selected component, load, sample class, power boundary, safety function or acceptance criterion requires an impact assessment against M2C-REQ-001, M2C-ICD-001, M2C-BOM-001, M2C-CALC-001, M2C-TEST-001 and the affected subsystem records. Do not silently overwrite source evidence or treat a draft as a released drawing.

## 6. Status
**DRAFT / PENDING REVIEW.** This index records existing documentation and required drawing classes; it does not assert that the missing source drawings exist in the repository or that a fabrication package is complete.

**Attribution:** Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
