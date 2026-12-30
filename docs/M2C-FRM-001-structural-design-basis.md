# M2C-FRM-001 — Structural Frame Design Basis

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Originator / owner:** Jemeill Llamar Jones  
**Parent records:** M2C-ASSY-001 Rev 0.2; M2C-ICD-001 Rev 0.1; M2C-GA-001 Rev 0.1; M2C-REQ-001 Rev 0.1  
**Status:** Design-basis document only; not a dimensioned frame drawing or fabrication release

## 1. Function
M2C-FRM-001 is the primary structural boundary for the M2-C guarded work volume. It supports the positioning assembly, sample carrier interface, imaging/metrology references, control/power enclosures and guarding. It must provide stable, inspectable datums and access for service and calibration.

## 2. Design constraints
The previously recorded 24 × 18 × 18 in envelope is provisional. It is not yet established whether this is external size, internal working volume or another reference. No frame dimensions, section sizes, material, wall thickness, hole pattern, fastener, weld, tolerance or mass are released in this basis.

The frame design must be derived from:
- controlled envelope and coordinate datum definition;
- verified masses, centers of gravity and mounting interfaces of selected components;
- static, dynamic, handling, transport and fault load cases;
- required stiffness and alignment stability for the declared imaging/metrology performance;
- vibration sources and isolation requirements;
- guarding, operator access, service access and maintenance envelope;
- material properties and manufacturing process data supported by traceable sources;
- environmental and corrosion conditions.

## 3. Functional architecture
The frame shall provide distinct, traceable mounting interfaces for:
1. XY/Z positioning and its load path;
2. sample-carrier and passive tool interface;
3. imaging and metrology reference structures;
4. electrical/control/data enclosures;
5. safety guarding and access panels;
6. service and calibration access.

Imaging and metrology reference stability must be assessed against motion-stage and frame deformation. Do not assume that mounting all components to one structure automatically provides a sufficiently stable measurement reference.

## 4. Required analyses
| Analysis ID | Subject | Required input | Closure evidence |
|---|---|---|---|
| FR-A01 | Static strength | Verified component masses, support geometry, material allowables | Reviewed stress analysis |
| FR-A02 | Deflection/stiffness | Positioning and metrology alignment budgets, load cases | Deflection analysis against approved limits |
| FR-A03 | Dynamic response | Motion profiles, moving masses, excitation sources | Modal/vibration assessment |
| FR-A04 | Mounting/joints | Interface drawings, fastener/joint data, load transfer | Joint and retention assessment |
| FR-A05 | Stability | Foot/support arrangement, center of gravity, environment | Stability assessment |
| FR-A06 | Guarding/access | Risk assessment, access and service needs | Layout and safety review |
| FR-A07 | Manufacturing/inspection | Selected material/process and datum scheme | Controlled drawing and inspection plan |

## 5. Datum and tolerance strategy
Establish a primary frame datum, secondary orientation datum and tertiary locating datum only after the original layout and interface drawings are reconciled. Allocate tolerances from the system-level accuracy and uncertainty budget; do not assign arbitrary machining tolerances. Define how datum features are inspected and how measurement uncertainty affects acceptance.

## 6. Verification
Before release, provide a controlled dimensioned drawing; material and process specification; verified load cases; structural and dynamic analyses; interface and tolerance stack-up; guarding/access review; manufacturing inspection plan; and independent engineering review.

## 7. Status
**DRAFT / PENDING REVIEW — NOT FOR FABRICATION.** This document does not establish a selected frame architecture, dimensions, materials, structural capacity or compliance. All numerical design values remain open until supported by controlled requirements and verified inputs.

**Attribution:** Project originator and owner: Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
