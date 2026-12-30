# M2C-CFG-001 — Configuration Baseline and Change-Control Register

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Originator / owner:** Jemeill Llamar Jones  
**Parent:** M2C-PROJECT-CLOSURE-REGISTER Rev 0.6; M2C-ASSY-001 Rev 0.2; M2C-ICD-001 Rev 0.1

## 1. Purpose
Establish the current documentary configuration baseline, identify unresolved configuration items and define change-impact rules. This is a document baseline, not an approved physical as-built baseline.

## 2. Program configuration statement
M2-C is the structural organization demonstrator for organizing and measuring declared pre-existing material. It does not claim matter creation or elemental transformation. M2-A and M2-B remain separate research goals.

The recorded 24 × 18 × 18 in envelope is provisional; external-versus-internal meaning and coordinate datums are not confirmed. ER-038 Rev 0.1 is referenced by M2C-ASSY-001 as the controlling source but is not present in the repository tree reviewed for this baseline. Original M2C-BOM-001 Rev 0.1 is also absent. M2C-BOM-001 Rev 0.2 is a reconstruction and must not be represented as a verified copy of Rev 0.1.

## 3. Configuration-item register

| CI | Configuration item | Baseline reference | Current documentary state | Freeze condition |
|---|---|---|---|---|
| CI-01 | Program source/identity | ER-038 Rev 0.1; closure register | SOURCE NOT PRESENT IN REPOSITORY | Recover, hash, authenticate revision/provenance and reconcile |
| CI-02 | Assembly architecture | ASSY-001 Rev 0.2; GA-001 Rev 0.1 | Preliminary / concept | Reconcile against CI-01 and approved source drawings |
| CI-03 | Interface definition | ICD-001 Rev 0.1; IFM-001 Rev 0.1 | Draft / open | Close all interfaces with controlled drawings and evidence |
| CI-04 | Requirements | REQ-001 Rev 0.1; VV-001 Rev 0.1 | Draft; numerical allocations open | Approve task, sample and numeric acceptance criteria |
| CI-05 | Assembly BOM | BOM-001 Rev 0.2 reconstruction | Planning reconstruction | Recover Rev 0.1; reconcile rows; complete sourced part-level breakdown |
| CI-06 | Structural frame | FRM-001 Rev 0.1 | Design basis only | Source envelope, verified loads/materials, analyses and drawings |
| CI-07 | Positioning | XY-001 Rev 0.1; Z-001 Rev 0.1 | Design basis only | Freeze travel/payload/performance and selected component interfaces |
| CI-08 | Sample/tool | SMP-001 Rev 0.1; TOOL-001 Rev 0.1 | Functional basis only | Approve sample/process and controlled carrier/tool definitions |
| CI-09 | Imaging/metrology | IMG-001 Rev 0.1; MET-001 Rev 0.1 | Design basis only | Approve measurands, feature size, optical budget, uncertainty and calibration |
| CI-10 | Control/data | CTRL-001 Rev 0.1; DATA-001 Rev 0.1 | Architecture basis only | Freeze hardware/software, protocols, timing, schema and verification |
| CI-11 | Safety | SAF-001 Rev 0.1 | Architecture basis only | Machine-specific risk assessment and qualified safety review |
| CI-12 | Conventional power | PWR-001 Rev 0.1; ELEC-001 Rev 0.1 | Design basis only | Verified loads, selected components, schematic and qualified review |
| CI-13 | Energy-harvesting alternate | HARV Rev 0.1 | Research basis only | Separate reviewed test boundary and calibrated energy balance |
| CI-14 | Verification/acceptance | TEST-001 Rev 0.1; VV-001 Rev 0.1 | Plans/matrix only | Approved procedures, criteria, executed evidence and signed disposition |
| CI-15 | Drawings/documentation | DOC-001 Rev 0.1 | Index only | Controlled source and detailed drawing package; independent review |

## 4. Configuration variants
- **Baseline operating architecture:** M2C-PWR-001 conventional power configuration, subject to future detailed design and qualified review.
- **Alternate research architecture:** M2C-HARV, separately identified and isolated at the power boundary. It is not presumed to replace, parallel with or contribute to the operating supply.
- **Tool baseline:** passive placement/handling interface M2C-TOOL-001. Any active process tool is a configuration change requiring new process definition, hazard review, interface/power design and approval.
- **Physical article:** NONE RECORDED as built or accepted in this documentary baseline.

## 5. Change-impact control
A proposed change shall be recorded before incorporation and assessed for effects on:
- source authority, subsystem identity and revision;
- requirements, acceptance criteria and verification method;
- BOM parent/child structure, quantity and manufacturer data;
- mechanical datums, loads, stiffness, travel and collision envelope;
- optical field of view, metrology reference and uncertainty;
- control states, timing, communications, data schema and cybersecurity;
- electrical load, isolation, protection, grounding and thermal effects;
- hazards, safety functions, guarding, service and restart behavior;
- test procedures, calibration, raw evidence and validation conclusions.

Every approved change requires an originator, rationale, affected configuration items, source references, impact assessment, reviewer/approver, revision disposition and verification/rollback plan. Unapproved changes remain proposals.

## 6. Baseline status
**DOCUMENTARY BASELINE — DRAFT / PENDING REVIEW.** No physical as-built configuration, selected component set, released fabrication drawings, commissioning record or validated machine is established by this document.

**Attribution:** Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
