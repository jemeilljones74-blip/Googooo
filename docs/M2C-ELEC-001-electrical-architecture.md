# M2C-ELEC-001 — Electrical Architecture and Power-Boundary Definition

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Owner / originator:** Jemeill Llamar Jones  
**Parent baseline:** ER-038 Rev 0.1; M2C-ASSY-001 Rev 0.2; M2C-ICD-001 Rev 0.1  
**Release status:** NOT APPROVED FOR WIRING, ENERGIZATION, PROCUREMENT, OR FABRICATION

## 1. Purpose
Define the functional electrical domains and the evidence required before detailed electrical design. This document is an architecture boundary definition, not a wiring diagram, schematic, installation procedure, or electrical safety certification.

## 2. Canonical identity and configuration control
- **M2C-PWR-001** is the conventional power subsystem and the baseline supply boundary.
- **M2C-CTRL-001** owns control sequencing, interlocks, state management, watchdog behavior, and fault recording.
- **M2C-DATA-001** preserves raw acquisition records, configuration identifiers, timestamps, and analysis provenance.
- **M2C-SAF-001** is the safety and guarding subsystem. Safety functions must not depend solely on ordinary application software.
- **M2C-HARV** is a separately controlled energy-harvesting research configuration at the power boundary. It is not an assumed substitute for M2C-PWR-001 and is not approved for connection to an operating supply bus.
- Motion, imaging, metrology, and tool identities remain those defined by ER-038. This document creates no replacement subsystem IDs.

## 3. Functional power domains
| Domain | Loads / function | Required design evidence |
|---|---|---|
| Conventional input and isolation | Primary supply boundary, disconnect, protective provisions | Verified source characteristics, electrical risk review, approved protection and isolation design |
| Motion | XY/Z motion equipment and associated drive functions | Exact component identity, manufacturer ratings, load analysis, protection coordination, safe-stop behavior |
| Control | Control hardware and safety-related interfaces | Verified supply requirements, fault response, watchdog and reset behavior |
| Data acquisition | Sensors, measurement interfaces, data storage | Verified supply and signal-interface requirements, grounding/isolation review, timestamp integrity |
| Imaging and illumination | Cameras, optics auxiliaries, controlled illumination | Verified device ratings, thermal review, electromagnetic compatibility assessment |
| Tool/process interface | Passive placement baseline; any energized tool is a separately reviewed option | Defined tool function, hazard analysis, isolation and interlock requirements before activation |
| Energy-harvesting research | Independent source/output measurement and optional storage evaluation | Separate test boundary, instrumentation calibration, energy accounting, isolation review; no assumed bus tie |

No voltage, current, conductor size, fuse rating, connector pinout, protective-device selection, or supply capacity is established by this architecture document.

## 4. Functional separation and fault containment
1. Loads must be grouped by verified function and manufacturer requirements.
2. Motion, control/data, imaging, and any separately approved tool domain must have reviewed supply boundaries and fault-containment behavior.
3. Protective earth, bonding, shielding, signal reference, and isolation decisions require a machine-specific electrical design and qualified review.
4. A single fault in a non-safety application process must not defeat the defined safety stop or permit uncontrolled motion.
5. Loss and restoration of supply must not cause automatic hazardous restart. Recovery requires a deliberate reset and a verified safe-state transition.
6. The final design must define how emergency stop, guard opening, travel-limit activation, watchdog timeout, communication loss, and power loss affect each domain.
7. Safety-related functions and performance requirements must be derived from a documented risk assessment and independently reviewed.

## 5. Operating-state requirements
| State / event | Required functional outcome |
|---|---|
| Normal operation | Operation permitted only while all required safety conditions and configuration checks are valid |
| Controlled stop | Motion and any approved process activity enter the reviewed stop condition |
| Emergency stop | Hazardous motion/tool energy is brought to the risk-assessed safe condition through the approved safety path |
| Guard/interlock fault | Hazardous activity is inhibited; fault is latched and recorded |
| Limit or watchdog fault | Motion is inhibited or stopped as defined by the risk assessment; no automatic continuation |
| Supply interruption | System enters a defined safe condition; restart is not automatic |
| Maintenance | Energy isolation and verification are governed by the approved site procedure; this document is not that procedure |

## 6. M2C-HARV energy-accounting boundary
The harvesting configuration must be evaluated independently from the conventional supply. For each test interval, record:
- source/input energy;
- gross harvested electrical energy;
- conversion and storage losses;
- auxiliary energy consumed by sensing, control, conditioning, and storage;
- net contribution after the above terms;
- instrument identities, calibration status, uncertainty, time interval, and operating conditions.

Use a consistent measurement interval and an explicitly documented system boundary. Do not describe the configuration as self-sustaining, energy-positive, or capable of operating M2-C unless repeatable measured evidence supports the specific claim. Do not parallel sources or connect an unreviewed harvesting output to the conventional bus.

## 7. Required detailed-design package
Before electrical procurement, wiring, or energization, close all of the following:
- verified source and load schedule with exact manufacturer/model/revision data;
- machine-specific electrical schematics and interface drawings;
- documented voltage/current/power requirements and worst-case operating conditions;
- protection, disconnect, grounding/bonding, isolation, and enclosure design;
- thermal and electromagnetic compatibility review;
- safety-function architecture and risk-assessment traceability;
- component certificates/data sheets and environmental limits;
- inspection, test, commissioning, and fault-injection procedures;
- independent electrical design review and signed release decision.

## 8. Status
**DRAFT / PENDING REVIEW.** No wiring design, component ratings, protection values, electrical installation, energization, or safety certification is established by this document. It does not authorize construction or operation.

**Attribution:** Project originator and owner: Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
