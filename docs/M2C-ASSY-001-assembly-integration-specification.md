# M2C-ASSY-001 — Assembly Integration Specification
**Program:** LUMEN-M2-C — Structural Organization Demonstrator  
**Revision:** 0.2 — Preliminary / Pending Review  
**Originator and project owner:** Jemeill Llamar Jones  
**Parent:** M2C-BOM-001 Rev 0.1  
**Controlling engineering baseline:** LUMEN Engineering Record ER-038 Rev 0.1 (26 November 2026)

## 1. Purpose and configuration control
This specification defines preliminary assembly relationships for M2-C. ER-038 is the controlling engineering-definition source for functional decomposition and canonical subsystem identities. M2C-BOM-001 Rev 0.1 is the assembly-level planning BOM. This document does not create replacement identities, supersede ER-038, or authorize fabrication, procurement, commissioning, or operation.

M2-C organizes and measures pre-existing material. It does not claim matter creation or elemental transformation. M2-A and M2-B remain separate research goals.

## 2. Canonical subsystem identities and BOM mapping
| BOM ID | BOM assembly | Canonical ER-038 subsystem / relationship |
|---|---|---|
| M2C-B01 | Structural frame | M2C-FRM-001 |
| M2C-B02 | Positioning assembly | M2C-XY-001 and M2C-Z-001 |
| M2C-B03 | Sample carrier | M2C-SMP-001 |
| M2C-B04 | Optical assembly | M2C-IMG-001 |
| M2C-B05 | Metrology assembly | M2C-MET-001 |
| M2C-B06 | Data acquisition | M2C-DATA-001 |
| M2C-B07 | Control assembly | M2C-CTRL-001 |
| M2C-B08 | Conventional power variant | M2C-PWR-001 |
| M2C-B09 | Energy-harvesting alternate | M2C-PWR-001 boundary; separate M2C-HARV configuration record required before integration |
| M2C-B10 | Safety and guarding | M2C-SAF-001 |
| M2C-B11 | Calibration references | Traceable references serving M2C-IMG-001 and M2C-MET-001 |
| M2C-B12 | Sample materials | Approved sample specification; no sample class frozen |
| M2C-B13 | Interconnect kit | Approved mechanical/electrical/data interfaces across the assembly |

**M2C-TOOL-001** remains a distinct ER-038 process/tool interface. It is not separately enumerated in BOM Rev 0.1; reconcile it in a controlled BOM revision rather than silently treating it as an approved purchased assembly.

The earlier draft's provisional aliases M2C-POS-001, M2C-OPT-001, M2C-DAQ-001, M2C-SAFE-001 and M2C-ASM-001 are not adopted as replacements for ER-038 identities.

## 3. Preliminary arrangement
1. M2C-FRM-001 establishes the rigid base, guarded work volume, service access and vibration-isolation mounting references.
2. M2C-XY-001 and M2C-Z-001 mount to the frame and provide encoded positioning and focus/height control. Stage selection and performance remain open until target geometry, travel, payload and accuracy requirements are frozen.
3. M2C-SMP-001 is a removable, keyed carrier with repeatable datum surfaces, retention and traceable identity.
4. M2C-TOOL-001 interfaces with the positioning system and sample. The first demonstrator baseline in ER-038 is a passive placement/handling tool; any energized process head requires separate risk review.
5. M2C-IMG-001 observes the sample region using a calibrated imaging path, controlled illumination, scale artifact and image metadata.
6. M2C-MET-001 provides traceable XY/Z references and independent dimensional verification where practicable.
7. M2C-CTRL-001 coordinates deterministic sequencing, state transitions, limits, watchdog and fault logging.
8. M2C-DATA-001 preserves raw measurements/images, recipe version, calibration IDs, tool/sample IDs, timestamps and analysis version. Raw records are not overwritten.
9. M2C-SAF-001 provides guarded motion, accessible emergency stop, independent travel limits, drive disable and controlled restart.
10. M2C-PWR-001 supplies separately protected motor, control, illumination and any separately approved process-head domains.

The previously recorded 24 × 18 × 18 in envelope remains provisional. It is not a released external dimension or guaranteed internal work volume. Confirm against the original drawing before packaging or datum freeze.

## 4. Interface register
| Interface | Connecting subsystems | Preliminary requirement | Closure evidence |
|---|---|---|---|
| IF-01 | FRM ↔ XY/Z | Structural stiffness, mounting datums and vibration response suitable for declared payload | Released drawing and structural inspection/characterization |
| IF-02 | XY/Z ↔ SMP | Repeatable carrier location and retention; maintain coordinate registration | Carrier removal/reinstallation repeatability test |
| IF-03 | XY/Z ↔ TOOL | Defined mechanical datum, travel envelope, tool identity and collision clearance | Interface drawing and collision review |
| IF-04 | SMP/TOOL ↔ IMG | Field of view, working distance, focus and illumination cover target region | Optical budget and calibrated imaging test |
| IF-05 | XY/Z ↔ MET | Independent measurement of actual position, not command feedback alone | Traceable stage characterization |
| IF-06 | IMG/MET ↔ DATA | Signal identity, units, calibration metadata, timestamps and raw-data preservation | Data schema and acquisition test |
| IF-07 | CTRL ↔ XY/Z/DATA | Defined commands, measured feedback, limits, watchdog, faults and state machine | State-transition and fault-injection tests |
| IF-08 | PWR ↔ loads | Separate protected supply domains, grounding, isolation and ratings verified before connection | Electrical review and inspection |
| IF-09 | SAF ↔ motion/power | Independent stop, travel protection, guard monitoring and no automatic restart after fault | Safety review and functional tests |
| IF-10 | HARV research ↔ power boundary | Harvested output measured separately; no assumed self-sufficiency or unverified bus connection | Energy-flow and net-contribution record |

## 5. Power configuration boundaries
**M2C-BASELINE — conventional supply:** M2C-PWR-001 is the baseline. Motor, control, illumination and any process-head supply domains are separately protected. Voltage/current limits, disconnect, overcurrent protection, earthing, wiring and load schedule must be established from verified component data.

**M2C-HARV — alternate research configuration:** retain as a separately identified research variant. Measure source input, gross harvested energy, conversion/storage losses, auxiliary consumption and net contribution over the same interval. Do not claim self-sustaining operation or net energy gain. Do not parallel sources or connect unverified harvesting output to an operating bus. Maintain a reviewed conventional supply or safe-shutdown path.

## 6. Shared-component reuse
M1 instrumentation, M3 materials knowledge, shared optics, shared metrology, shared computing and energy-harvesting research are candidates only. For each candidate, confirm source identity/revision, ratings, mechanical and electrical interfaces, software compatibility, environmental limits, calibration status and service history. Preserve donor-machine identity and records. No compatibility is approved by this specification alone.

## 7. Assembly integration sequence
1. Reconcile the controlling M2 drawings, datum scheme and envelope.
2. Identify and inspect frame datums and guarded work volume.
3. Integrate XY/Z positioning assemblies and verify mechanical travel/limits before process tooling.
4. Fit the keyed sample carrier and verify registration repeatability.
5. Fit the passive tool interface and confirm clearance.
6. Integrate calibrated imaging and independent metrology with adjustment/service access.
7. Integrate control and data systems; verify state machine and raw-data traceability.
8. Complete conventional power design review and inspection before energization.
9. Complete guarding, emergency-stop, independent-limit and controlled-restart checks before motion tests.
10. Evaluate the harvesting variant only as a separately documented and measured configuration.
11. Record installed identities, revisions, calibration references, interface revisions, deviations and test evidence.

This is an integration sequence, not a detailed construction or fabrication instruction.

## 8. Verification and release gates
- **AG-01 Source control:** ER-038 and BOM revisions reconciled; no duplicate subsystem identities.
- **AG-02 Requirements:** sample class, target geometry, feature size, travel, payload, tolerance and metrology capability defined.
- **AG-03 Mechanical:** frame, guarding, datums, XY/Z travel, carrier registration and tool clearance inspected.
- **AG-04 Metrology:** calibrated imaging and traceable independent XY/Z measurements; uncertainty budget documented.
- **AG-05 Control/data:** state machine, commanded-versus-measured coordinates, synchronized timestamps, immutable raw records and fault logs verified.
- **AG-06 Safety:** E-stop, guard, independent limits, drive disable, power-loss response and deliberate reset verified.
- **AG-07 Power:** conventional distribution ratings/protection reviewed; harvesting measured independently.
- **AG-08 Acceptance:** target structure verified against predeclared geometry and repeatability criteria using independent metrology.

ER-038 release gates remain controlling: G0 source/requirements freeze OPEN; G1 architecture/hazard review PARTIAL; G2 detailed design OPEN; G3 independent design review OPEN; G4 fabrication package NOT RELEASED; G5 build/commissioning/calibration/safety tests NOT PERFORMED; G6 validation/independent replication NOT PERFORMED.

## 9. Open closure items
- Recover and reconcile original M2 concept drawings and source notes.
- Confirm external versus internal meaning of 24 × 18 × 18 in.
- Select the first non-hazardous sample/process pair based on the original M2-C intent.
- Define target geometry and derive stage, tool, optics and metrology requirements.
- Reconcile M2C-TOOL-001 into a later BOM revision.
- Complete machine-specific risk assessment, drawings, electrical schematics, calculations, verified BOM and independent design review.

## 10. Status, attribution and change control
**Status:** DRAFT / PENDING REVIEW — NOT A FABRICATION RELEASE. No physical build, calibration, commissioning or validation is claimed. Preserve prior revisions and original research. Changes to subsystem identity, envelope, interface, power architecture or acceptance criteria require a traceable revision and review.

**Attribution:** LUMEN initiative under MANSA AURUM LUMEN VENTURES, INC. Project originator and owner: Jemeill Llamar Jones.
