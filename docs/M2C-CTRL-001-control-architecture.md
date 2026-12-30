# M2C-CTRL-001 — Control Architecture Design Basis

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Owner / originator:** Jemeill Llamar Jones  
**Parent:** M2C-REQ-001 Rev 0.1; M2C-ICD-001 Rev 0.1; M2C-ELEC-001 Rev 0.1

## 1. Function and scope
M2C-CTRL-001 coordinates declared machine operating states, motion requests, acquisition triggers, configuration checks, fault recording and operator indications. Safety-related functions remain implemented through the separately reviewed M2C-SAF-001 architecture and must not rely solely on ordinary application software.

## 2. Required functional behavior
- Enforce a documented state model: OFF, INITIALIZING, READY, RUNNING, CONTROLLED_STOP, FAULT_LATCHED and MAINTENANCE.
- Permit RUNNING only when configuration, calibration validity, guarding and required subsystem readiness checks are satisfied.
- Reject commands that violate declared travel, configuration or operating-state constraints.
- Record command, acknowledgement, state transition, fault and recovery events with synchronized timestamps.
- Detect stale or missing subsystem communications and transition to the defined safe state.
- Prevent automatic hazardous restart after power restoration, watchdog timeout or safety fault.
- Keep safety input status and application status distinguishable in records.
- Support controlled software/configuration revision identification and rollback.

## 3. Architecture boundary
The detailed design shall identify controller hardware, I/O, communication links, timebase, watchdog strategy, command authority, diagnostic coverage, data interfaces and power requirements. Exact products, pinouts, voltages, timing limits and safety integrity claims are not selected here.

## 4. State and event definition
| State/event | Required behavior | Evidence |
|---|---|---|
| Initialization | Check configuration and subsystem availability; remain inhibited until checks pass | Startup-state test |
| Ready | Accept only valid, bounded commands | Command validation test |
| Running | Monitor subsystem health and active limits continuously | State and event logs |
| Controlled stop | End commanded activity and enter defined stopped state | Stop-response record |
| Fault latched | Inhibit hazardous activity and preserve fault context | Fault-injection test under approved plan |
| Maintenance | Require approved maintenance state and access conditions | Access/state review |
| Power restoration | Remain inhibited pending deliberate reset and readiness checks | Recovery test |

## 5. Interfaces
Commands/status to M2C-XY-001 and M2C-Z-001; acquisition coordination with M2C-IMG-001 and M2C-DATA-001; configuration identity from M2C-SMP-001 and M2C-TOOL-001; measurement association with M2C-MET-001; safety interface with M2C-SAF-001; supply boundary at M2C-PWR-001.

## 6. Verification
Required evidence includes state-transition specification, interface-control mapping, timing/latency analysis, watchdog and communication-loss analysis, configuration/audit logging tests, raw-event preservation tests, cybersecurity/access review, and independent controls review.

## 7. Status
**DRAFT / PENDING REVIEW — NOT FOR CONTROLLED OPERATION.** No controller, software implementation, safety rating, timing performance or physical test result is claimed.

**Attribution:** Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
