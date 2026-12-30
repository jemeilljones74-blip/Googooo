# LUMEN ENGINEERING RECORD ER-038
## M2-C Structural Organization of Existing Matter — Engineering Definition Package
**Revision:** 0.1  
**Date:** 26 November 2026  
**Creator / project originator:** Jemeill Llamar Jones  
**Machine:** LUMEN-M2 — Energy & Matter Machine  
**Scope:** M2-C only. M2-A (energy-to-matter) and M2-B (material transformation) remain separate research goals and are not claimed solved by this package.

**Status: ENGINEERING DEFINITION — NOT A FABRICATION RELEASE.** No machine build, calibration, commissioning, or validation is claimed. The recovered register establishes M2-C as the most practical first demonstrator candidate, but does not provide an approved sample class, feature-size target, placement tolerance, process physics, or complete original drawings. Those values are deliberately not fabricated here.

## 1. Engineering objective and boundary
Develop a controlled benchtop instrument that positions and organizes *existing* material into a specified spatial arrangement, then measures whether the resulting structure matches the target. The first demonstrator shall be selected from a low-energy, non-reactive, non-biological, non-hazardous sample/process pair after its achievable feature size and metrology are established.

The baseline architecture is a precision positioning and sample-tooling platform with optical observation, controlled process head, environmental monitoring, synchronized control/data capture, and independent safety functions. No claim is made that the platform creates matter or changes elemental identity.

## 2. Functional decomposition
1. Register material lot, sample identity, composition/condition declaration, and target geometry.
2. Characterize starting material and substrate using calibrated imaging/metrology.
3. Install substrate/carrier against repeatable mechanical datums.
4. Verify coordinate frame, focus/height, tool condition, enclosure and interlocks.
5. Execute a version-controlled arrangement recipe using bounded motion and process energy.
6. Record commanded and measured position, process variables, images, alarms and deviations.
7. Re-measure the structure using an independent measurement path where practicable.
8. Calculate dimensional error, placement error, defect rate, repeatability and uncertainty; preserve raw data.

## 3. System architecture
- **M2C-FRM-001 frame:** rigid base, guarded work volume, service access and vibration isolation selected from measured structural response.
- **M2C-XY-001 positioning:** orthogonal XY motion with encoded position feedback; drive technology selected only after required travel, payload, speed, resolution and accuracy are frozen.
- **M2C-Z-001 vertical/focus axis:** controlled Z positioning with collision limit and independent travel protection.
- **M2C-SMP-001 sample carrier:** removable, keyed carrier with datum surfaces, retention and traceable identity.
- **M2C-TOOL-001 process/tool interface:** interchangeable passive placement/handling tool for the first demonstrator; any energized process head is separately risk-reviewed.
- **M2C-IMG-001 observation:** calibrated imaging path with scale artifact, distortion characterization, illumination control and image metadata.
- **M2C-MET-001 metrology:** traceable XY/Z reference artifacts and independent dimensional verification.
- **M2C-CTRL-001 control:** deterministic motion sequencing, limits, state machine, watchdog and fault logging.
- **M2C-DATA-001 records:** immutable raw measurements/images, recipe version, calibration IDs, tool/sample IDs, timestamps and analysis version.
- **M2C-SAF-001 safety:** guarded motion, accessible emergency stop, independent travel limits, drive disable and controlled restart.
- **M2C-PWR-001 power:** separately protected motor, control, illumination and any process-head supply domains.

## 4. Requirements baseline
Numeric performance values remain OPEN until the first sample/process pair is chosen. This is a controlled requirements gap, not permission to select arbitrary specifications.

| ID | Requirement | Closure evidence |
|---|---|---|
| M2C-REQ-001 | Define material, particle/component form, substrate, compatibility and handling limits. | Approved sample specification and safety screen. |
| M2C-REQ-002 | Define target structure, area, minimum feature, pitch, height and allowable defects. | Dimensioned target geometry and acceptance definition. |
| M2C-REQ-003 | Define travel, payload, velocity, acceleration, repeatability and absolute accuracy from target geometry. | Motion budget and measured stage characterization. |
| M2C-REQ-004 | Define placement/tool interaction force and allowable sample damage. | Tool/sample interface analysis and test. |
| M2C-REQ-005 | Define observation resolution, field of view, depth of field and uncertainty. | Optical budget and calibrated scale-artifact results. |
| M2C-REQ-006 | Establish coordinate registration and XY/Z calibration procedures. | Traceable calibration records and uncertainty budget. |
| M2C-REQ-007 | Record actual measured position and process conditions, not commands alone. | Data schema, timestamp test and audit trail. |
| M2C-REQ-008 | Prevent motion/process enable when guard, limit, sensor or self-test conditions are invalid. | Independent safety design and fault-injection test. |
| M2C-REQ-009 | On power loss, communication loss, controller fault or limit trip, enter defined safe state without automatic restart. | Fault analysis and verified tests. |
| M2C-REQ-010 | Demonstrate structure against predeclared geometric and repeatability criteria. | Blind/independent metrology report and repeated runs. |

## 5. Metrology and error budget
The smallest target feature determines the required measurement capability. Before selecting optics or stages, define minimum feature dimension `d_min` and allowable placement error `e_allow`. A proposed design allocation is to reserve no more than one-third of `e_allow` for the positioning subsystem and one-third for the measurement subsystem, leaving the remainder for tool interaction, substrate registration and environmental effects. This is a proposed allocation rule, not an achieved performance claim; revise it if the complete uncertainty budget shows a better allocation.

For independent uncertainty contributors, combine standard uncertainties by root-sum-square only where independence is justified:

`u_c = sqrt(u_stage^2 + u_optics^2 + u_registration^2 + u_tool^2 + u_thermal^2 + u_analysis^2)`

Report expanded uncertainty with stated coverage factor and assumptions. Do not equate encoder resolution, pixel size or commanded step size with system accuracy. Characterize backlash, straightness, orthogonality, Abbe offset, thermal drift, vibration, focus error, image distortion and sample movement.

## 6. Motion and mechanical design closure
The motion stage cannot be sized from enclosure dimensions alone. Calculate moving mass, payload, required acceleration, drive force/torque, bearing loads, critical speed, structural deflection and thermal dissipation from the selected sample/process envelope. Verify the assembled machine's positioning performance over its full travel, at representative payloads and operating temperatures. Define mechanical hard stops independently of software limits. Guard pinch/crush points and prevent tool collision with the substrate.

The previously recorded 24 × 18 × 18 in M2 envelope is provisional only. It is not a released external dimension or an internal work-volume guarantee. Freeze packaging only after stage travel, optics working distance, service access, guarding and cable routing are resolved.

## 7. Control and data requirements
Use a state machine: OFF → SELF-TEST → READY → REGISTER → RUN → VERIFY → COMPLETE; any detected fault → FAULT; service access → SERVICE. Require explicit operator start and deliberate reset after a fault. Maintain separate commanded and measured coordinates. Capture motion feedback, tool state, environmental conditions, images, sample identity, calibration status, software/recipe hashes, alarms and data-loss indicators. Never overwrite raw data; derived analysis is versioned and reproducible.

## 8. Preliminary bill-of-materials structure
No vendor part number is frozen in this revision.
- Rigid frame, guarded enclosure, base and vibration-control elements.
- XY stage, Z/focus stage, motors/drives, encoders and mechanical limits.
- Sample carrier, datum hardware and compatible retention fixtures.
- Passive placement/handling tool and tool changer/interface as justified.
- Microscope/objective or calibrated imaging assembly, camera, illumination and scale artifact.
- Motion controller, supervisory controller, isolated I/O and communications.
- Independent emergency-stop and limit circuit components.
- Protected power supplies, disconnect, overcurrent protection, earthing and wiring.
- Calibration artifacts, reference samples and inspection tools.
- Data computer/storage and backup capability.

Supplier selection must compare actual travel, load, accuracy, repeatability, straightness, orthogonality, encoder architecture, controller compatibility, environmental limits, lifecycle support and documentation. A marketing resolution figure is insufficient.

## 9. Drawing and controlled-record register
- M2C-DWG-001 General arrangement and guarded work volume.
- M2C-DWG-002 Frame, base and mounting datum drawing.
- M2C-DWG-003 XY stage assembly and interface drawing.
- M2C-DWG-004 Z/focus stage and collision-clearance drawing.
- M2C-DWG-005 Sample carrier and substrate datum drawing.
- M2C-DWG-006 Tool/process-head interface drawing.
- M2C-DWG-007 Optical path, camera and calibration artifact layout.
- M2C-ELE-001 Power distribution, grounding and wiring schematic.
- M2C-ELE-002 Motion/control and independent safety schematic.
- M2C-ICD-001 Interfaces to DATA-001, MET-001, CTRL-001, SAFE-001, SH-POWER-001 and SAMPLE-001.
- M2C-SW-001 Control state machine and software requirements.
- M2C-CAL-001 XY/Z calibration and uncertainty procedure.
- M2C-RSK-001 Machine-specific hazard analysis.
- M2C-BOM-001 Verified controlled bill of materials.
- M2C-TST-001 Inspection, acceptance and validation plan.

## 10. Verification plan
| Test | Verification | Pass basis |
|---|---|---|
| M2C-T01 | Frame, guarding, datum and assembly inspection | Released drawings and inspection characteristics. |
| M2C-T02 | XY/Z travel and limit verification | Full travel and independent limit behavior meet frozen requirements. |
| M2C-T03 | Positioning accuracy/repeatability map | Traceable artifact, declared locations, payload and uncertainty. |
| M2C-T04 | Orthogonality, straightness and backlash | Predeclared geometric tolerances and measured results. |
| M2C-T05 | Optical scale/distortion/focus calibration | Traceable calibration and uncertainty budget. |
| M2C-T06 | Coordinate registration repeatability | Repeated carrier removal/reinstallation results. |
| M2C-T07 | Safety fault injection | E-stop, guard, limit, drive fault and power loss reach safe state. |
| M2C-T08 | Data integrity and timing | Complete raw records, synchronized timestamps and recoverable backups. |
| M2C-T09 | Dummy placement trial | No hazardous motion; measured placement error within approved limits. |
| M2C-T10 | Demonstrator acceptance | Independent metrology confirms target geometry and repeatability. |

## 11. Risk controls
Primary hazards are pinch/crush, unexpected motion, tool collision, electrical fault, optical exposure if an energized optical head is later approved, sample contamination and false acceptance caused by inadequate metrology. Baseline uses a passive placement/handling head. Any laser, high-energy optical, thermal, chemical, vacuum, pressurized or biological process is excluded until a separate documented hazard and process review is approved. Emergency stop and hard limits must not depend solely on application software.

## 12. Release-gate disposition
- G0 — source and requirements freeze: **OPEN**; recover original M2 drawings and choose sample/target geometry.
- G1 — architecture and hazard review: **PARTIAL**; architecture defined, machine-specific risk assessment open.
- G2 — detailed design: **OPEN**; drawings, calculations, electrical schematics, controller I/O, software and verified BOM not complete.
- G3 — independent design review: **OPEN**.
- G4 — fabrication package approval: **NOT RELEASED**.
- G5 — build, commissioning, calibration and safety tests: **NOT PERFORMED**.
- G6 — validation and independent replication: **NOT PERFORMED**.

## 13. Required next engineering decisions
1. Recover and reconcile the original M2 concept drawings and source notes; retain original geometry and intent as a separately traceable baseline.
2. Select the first non-hazardous sample class and target geometry based on what the original M2-C concept intended, not on an invented substitute.
3. Derive feature size, travel, placement tolerance and metrology requirements from that target.
4. Size and select stage, optics, controller and tooling against the resulting budgets.
5. Complete machine-specific risk analysis, drawings, schematics, BOM and independent review.

**Engineering disposition:** ER-038 advances M2-C from architecture-only to a structured engineering definition. It is not a detailed-design or fabrication release. M2-A and M2-B remain independent research goals; no mechanism or successful material transformation is asserted.