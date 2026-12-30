# M2C-SAF-001 — Safety Architecture and Risk-Control Basis

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Owner / originator:** Jemeill Llamar Jones  
**Parent:** M2C-REQ-001 Rev 0.1; M2C-ELEC-001 Rev 0.1; M2C-CTRL-001 Rev 0.1

## 1. Purpose
Define the safety architecture scope and evidence needed for a machine-specific risk assessment. This document is not a risk assessment, safety certification, wiring design or authorization to build, energize or operate.

## 2. Safety objectives
The detailed design must identify and control hazards associated with unexpected motion, gravity-driven movement, pinch/crush zones, electrical energy, stored energy, sample/tool interaction, access during operation, maintenance and foreseeable misuse.

Required objectives:
- prevent hazardous activity when required guards or interlocks are not satisfied;
- provide an accessible emergency-stop function appropriate to the final layout;
- prevent unexpected restart after power loss, communication failure or fault;
- define safe behavior for travel limits, watchdog timeout and subsystem faults;
- provide safe isolation and verification provisions for maintenance;
- ensure faults are detected, latched, indicated and recorded as required;
- verify that safety functions are independent of non-safety application logic to the extent required by the risk assessment.

## 3. Hazard-analysis register
| Hazard family | Design questions | Required closure evidence |
|---|---|---|
| Motion and pinch/crush | Access, reach, moving mass, stopping behavior, trapping points | Machine-specific risk assessment and guarding design |
| Vertical axis | Gravity load, loss of power, retention and maintenance support | Reviewed load/fault analysis and safe-state verification |
| Electrical | Supply, isolation, bonding, enclosure and fault protection | Qualified electrical design review |
| Tool/sample interaction | Contact, ejection, contamination and incompatible sample conditions | Approved sample/tool use definition |
| Optical/illumination | Exposure and access risks for selected optical equipment | Selected-device hazard review |
| Maintenance | Residual energy, access and unexpected activation | Approved isolation and maintenance procedure |
| Software/control | Incorrect command, stale communication, reset and configuration error | Controls risk analysis and fault testing |

## 4. Safety function allocation
The final risk assessment shall allocate each required safety function to appropriate hardware, architecture and diagnostic measures. Required performance levels or integrity targets must be determined by qualified assessment; none are assumed in this document. Ordinary application software, a user-interface indicator or a network command alone shall not be treated as a safety-rated protective function.

## 5. Required review and verification
Before physical testing or operation, require a documented machine-specific risk assessment; controlled layout and guarding drawings; safety-function requirements and allocation; selected component evidence; electrical review; stop/restart behavior analysis; inspection and test procedures; qualified verification; and signed acceptance by authorized reviewers.

## 6. Status
**DRAFT / PENDING REVIEW — NOT A SAFETY CERTIFICATION OR OPERATING AUTHORIZATION.** No hazard is declared closed and no safety performance is claimed.

**Attribution:** Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
