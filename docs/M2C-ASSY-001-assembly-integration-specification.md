# M2C-ASSY-001 — Assembly Integration Specification
**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — Preliminary / Pending Review  
**Originator and project owner:** Jemeill Llamar Jones  
**Parent record:** M2C-BOM-001 — Preliminary Consolidated Bill of Materials, Rev 0.1

## 1. Purpose and boundary
This specification defines the preliminary physical and functional integration of the M2-C demonstrator using the subsystem identities established in the M2-C architecture and BOM. It is an integration baseline, not a released manufacturing package. It does not authorize fabrication, procurement, or operation until dimensions, interfaces, hazards, and acceptance criteria have been reviewed.

The demonstrator organizes and observes characterized, pre-existing inert sample objects. It does not assert creation of matter or establish the M2-A hypothesis.

## 2. Assembly hierarchy
- **M2C-ASM-001 — Main demonstrator assembly**
  - M2C-FRM-001 — Frame and mounting datum structure
  - M2C-POS-001 — Positioning assembly
  - M2C-SMP-001 — Removable sample carrier
  - M2C-OPT-001 — Optical observation assembly
  - M2C-MET-001 — Independent metrology assembly
  - M2C-DAQ-001 — Data acquisition
  - M2C-CTRL-001 — Control and process coordination
  - M2C-PWR-001 — Conventional power configuration
  - M2C-HARV-001 — Optional energy-harvesting research configuration
  - M2C-SAFE-001 — Guarding, interlocks, and safe-state provisions

## 3. Preliminary arrangement
1. M2C-FRM-001 establishes the common structural datum and supports the other assemblies.
2. M2C-POS-001 mounts to the frame and provides controlled sample-carrier positioning.
3. M2C-SMP-001 interfaces mechanically with the positioning assembly through a repeatable, removable mounting interface.
4. M2C-OPT-001 observes the sample region without obstructing sample loading or the metrology reference path.
5. M2C-MET-001 measures position independently of the positioning command signal. Its reference must be traceable to a documented calibration artifact.
6. M2C-DAQ-001 records sensor outputs, command state, timestamps, configuration identifiers, and test-run identifiers.
7. M2C-CTRL-001 coordinates operating states and records faults; it must not be the sole source used to validate its own positioning accuracy.
8. M2C-SAFE-001 encloses or guards moving components and provides an accessible stop/isolation method appropriate to the selected drive and power configuration.

The arrangement is functional, not a dimensioned layout. Exact geometry remains subject to confirmation against the original M2 baseline drawing and the verified 24 × 18 × 18 in envelope. The baseline envelope is not assumed to define internal clearances or mounting coordinates.

## 4. Interface register
| Interface | Connecting assemblies | Preliminary requirement | Verification evidence |
|---|---|---|---|
| IF-01 | FRM ↔ POS | Stable mounting; no unintended movement under declared operating loads | Drawing review and static inspection |
| IF-02 | POS ↔ SMP | Repeatable locating and retention; sample carrier removable without disturbing datum | Repeatability test |
| IF-03 | SMP ↔ OPT | Clear observation access to the defined sample region | Optical field-of-view check |
| IF-04 | POS ↔ MET | Metrology observes actual position independently of command feedback | Independent comparison test |
| IF-05 | OPT/MET ↔ DAQ | Identified signal, units, sampling rate, timestamp and calibration metadata | Signal/interface test |
| IF-06 | CTRL ↔ POS/DAQ | Defined command, status, fault and safe-state behavior | State-transition test |
| IF-07 | PWR ↔ loads | Electrical ratings, grounding, isolation and protection documented before connection | Electrical review and inspection |
| IF-08 | HARV ↔ PWR boundary | Harvesting path is separately measurable and cannot silently replace required conventional supply | Energy-flow measurement |
| IF-09 | SAFE ↔ moving/power systems | Guarding, stop, isolation and restart controls verified | Safety review and functional test |

## 5. Power configuration control
**Configuration A — Conventional power:** M2C-PWR-001 is the baseline operating configuration. The power source, voltage/current limits, protection, grounding, isolation, connectors, and load budget must be selected from verified component data before integration.

**Configuration B — Energy-harvesting research:** M2C-HARV-001 is an optional, separately identified research configuration. It must not be represented as self-sustaining. Measure gross harvested energy, conversion/storage losses, auxiliary consumption, and net contribution over the same test interval. Retain a safe conventional supply or safe shutdown path unless a separately reviewed system design establishes otherwise.

The two configurations must have separate wiring/interface records and test results. Do not parallel sources or connect an unverified harvesting output to the conventional bus.

## 6. Shared-component reuse
Reuse from other LUMEN or MAL research systems is permitted only after the candidate component's identity, revision, ratings, mounting, electrical/mechanical interfaces, environmental limits, calibration status, and service history are checked against this assembly. Candidate areas include instrumentation, optics, metrology, computing, and power research. No candidate is approved as compatible by this document alone. Preserve the source machine's original identity and configuration record; do not create duplicate identities for reused hardware.

## 7. Assembly sequence and access
1. Inspect and identify the frame and mounting datums.
2. Install and inspect the positioning assembly.
3. Fit the removable sample carrier and confirm retention.
4. Install optical and independent metrology assemblies, preserving adjustment and service access.
5. Install DAQ and control hardware in protected, serviceable locations.
6. Complete power configuration A wiring and inspection before energization.
7. Fit guarding and verify stop/isolation behavior before motion testing.
8. If configuration B is studied, add its separately documented interface only after configuration A baseline checks; measure its contribution independently.
9. Record installed component identifiers, revisions, calibration references, wiring/interface revisions, and deviations.

This sequence is an integration order, not detailed construction instructions.

## 8. Acceptance gates
- **AG-01 Identity:** every installed assembly has a unique subsystem ID and revision.
- **AG-02 Envelope:** overall dimensions and datum locations are checked against the authoritative baseline drawing.
- **AG-03 Mechanical:** mounting, retention, alignment, and service access are inspected.
- **AG-04 Positioning:** repeatability is measured independently over a documented test set.
- **AG-05 Observation:** optical coverage and image/sensor metadata are recorded.
- **AG-06 Metrology:** calibration status and uncertainty are documented.
- **AG-07 Data:** signals, units, timestamps, configuration and run IDs are traceable.
- **AG-08 Power:** electrical ratings and protection are reviewed before energization.
- **AG-09 Harvesting:** energy input/output and net contribution are measured without assuming self-sufficiency.
- **AG-10 Safety:** guarding, isolation, stop, fault and restart behavior are reviewed and tested.
- **AG-11 Records:** as-integrated configuration, deviations, test evidence and approvals are archived.

## 9. Open verification items
- Confirm whether the 24 × 18 × 18 in envelope describes external or internal dimensions.
- Retrieve the controlling M2-C architecture drawing and identify its datum scheme.
- Select actual components only after ratings and interface evidence are available.
- Establish the sample object specification and handling limits.
- Establish measurement range, resolution, uncertainty and repeatability targets.
- Complete electrical and safety review for the selected drive and power components.

## 10. Status and change control
**Status:** DRAFT / PENDING REVIEW. No subsystem in this document is marked approved for fabrication. Changes to envelope, subsystem identity, interface, power architecture, or acceptance criteria require a revision entry and traceable review. Preserve prior revisions; do not silently overwrite source design decisions.

**Attribution:** This M2-C work product is part of the LUMEN initiative under MANSA AURUM LUMEN VENTURES, INC.; project originator and owner: Jemeill Llamar Jones.
