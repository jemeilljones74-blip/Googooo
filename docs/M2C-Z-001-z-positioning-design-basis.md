# M2C-Z-001 — Z Positioning Design Basis

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Originator / owner:** Jemeill Llamar Jones  
**Parent:** M2C-REQ-001 Rev 0.1; M2C-ICD-001 Rev 0.1; M2C-FRM-001 Rev 0.1; M2C-XY-001 Rev 0.1

## 1. Function and boundary
M2C-Z-001 provides controlled vertical positioning for the declared passive tool/sample interface. It includes the vertical carriage, support/load path, position feedback where selected, retention provisions, travel-limit interfaces and control/safety interfaces.

## 2. Design requirements
- The vertical axis shall support the complete moving assembly under declared static, dynamic and fault load cases.
- The design shall address gravity, loss of drive power, retention and prevention of unintended descent.
- Any counterbalance or holding mechanism must be justified by verified component data and a machine-specific risk assessment.
- Travel, velocity, acceleration and duty cycle shall be derived from the approved task definition.
- Position feedback and independent limit detection shall be defined separately.
- Cable routing, guarding and maintenance access shall remain valid throughout travel.
- A loss of power or control fault shall lead to the risk-assessed safe state without automatic restart.

## 3. Required sizing inputs
Moving mass, payload, center of gravity, travel, speed, acceleration, duty cycle, allowable drift, positioning accuracy, repeatability, holding requirement, support geometry, shock/fault cases and environment are **TBD**. No drive, brake, counterbalance, screw, belt, guide or retention component is selected.

## 4. Required analyses
| ID | Analysis | Closure evidence |
|---|---|---|
| Z-A01 | Vertical load path | Verified mass properties and reviewed structural calculation |
| Z-A02 | Drive/holding capacity | Manufacturer data and load-case analysis |
| Z-A03 | Loss-of-power behavior | Risk assessment and approved safe-state design |
| Z-A04 | Deflection and alignment | Calculation against approved positioning/metrology budget |
| Z-A05 | Travel and collision envelope | Controlled drawing and clearance analysis |
| Z-A06 | Dynamic behavior | Motion and vibration assessment |
| Z-A07 | Safety and service | Guarding, limits, maintenance and qualified verification plan |

## 5. Interfaces
Mounts to M2C-XY-001 and M2C-FRM-001; carries M2C-TOOL-001 and/or the declared sample interface; relates to M2C-MET-001 and M2C-IMG-001; receives control from M2C-CTRL-001 and safety functions from M2C-SAF-001.

## 6. Verification
Require approved load cases, controlled drawings, selected-component ratings, independent structural review, loss-of-power safety analysis, full-travel clearance inspection and qualified functional verification.

## 7. Status
**DRAFT / PENDING REVIEW — NOT FOR PROCUREMENT, FABRICATION OR OPERATION.** No numerical capacity, dimensions, component selection or safety performance is established.

**Attribution:** Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
