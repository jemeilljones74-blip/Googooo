# LUMEN AQUA-X1 — AQUA-ICD-001
## System Interface Control Document
**Revision:** 0.1 | **Issue date:** 30 December 2026  
**Originator / inventor / project owner:** Jemeill Llamar Jones  
**Authority:** Owner-authorized AQUA-X1 Master Visual Rev 0.2 and recovered A-02, P-01, L-01 and S-01 source sheets.

### 1. Purpose
This document establishes a controlled interface register for the existing AQUA-X1 concept. It records what the source package identifies, what systems exchange information or services, and what evidence is needed before any detailed engineering issue. It does not redesign the master visual or assign missing equipment ratings, dimensions, part numbers or construction details.

### 2. Configuration rules
- The owner-authorized Master Visual Rev 0.2 controls the exterior appearance and visible equipment arrangement.
- A-02 controls the functional architecture allocation; P-01 controls the propulsion concept register; L-01 controls laboratory workcell identities; S-01 controls shared-system identities.
- Conventional electric propulsion remains the operational reference concept.
- MHD-01, MHD-02, MHD-03 and MHD-04 remain four separate experimental concepts. None is promoted to operational status by this document.
- LUMEN-MJ1 and EP-001 remain separate programs and are not silently merged into AQUA-X1.
- M1 remains completed and is not reopened.
- Unknown values remain TBD; no inferred value becomes a design requirement.

### 3. System interface register
| Interface | Source systems | Information / service exchanged | Required interface evidence |
|---|---|---|---|
| ICD-001 | Command/navigation ↔ propulsion control | Maneuver request, operating mode, health and status feedback | Approved control-interface specification and simulated fault-response review |
| ICD-002 | Propulsion ↔ propulsion power domain | Demand, availability, isolation and fault status | Controlled electrical architecture and independent protection review |
| ICD-003 | Propulsion ↔ thermal management | Equipment heat rejection demand, temperatures and cooling health | Equipment heat-load schedule and reviewed thermal balance |
| ICD-004 | Propulsion ↔ vehicle structure | Mounting envelope, mass properties, vibration and external hydrodynamic interaction | Controlled geometry, structural interface definition and independent engineering review |
| ICD-005 | MHD research article ↔ experimental power | Isolated research supply, measurement data, interlocks and shutdown status | Separate research test plan, electrical isolation evidence and calibrated measurement record |
| ICD-006 | SAFE-001 ↔ critical services | Independent inhibit, alarm, protective action and emergency status | Safety requirements, independence analysis and witnessed verification plan |
| ICD-007 | Navigation ↔ sonar / INS / DVL / acoustic positioning | Time-referenced measurements, quality flags and sensor health | Sensor interface control, timing budget and disagreement handling review |
| ICD-008 | Robotics ↔ command / navigation | Operator request, instrument state, camera data, health and recovery status | Interface specification, operating-envelope review and fail-safe assessment |
| ICD-009 | Laboratories ↔ sample handling | Sample identity, custody state, containment state and experiment metadata | Sample traceability procedure and end-to-end data audit |
| ICD-010 | Instruments ↔ DATA-001 / ATLAS-001 | Raw measurements, configuration, calibration, timestamps and provenance | Data dictionary, immutable raw-data retention and provenance verification |
| ICD-011 | MET-001 / CTRL-001 ↔ instruments | Calibration status, synchronization, sensor health and measurement uncertainty | Calibration register and common-timebase verification |
| ICD-012 | Life support / emergency reserve ↔ SAFE-001 | Critical status, reserve availability, alarm and recovery state | Safety requirements, load-priority definition and independent review |

### 4. Propulsion configuration boundary
| ID | Source identity | Configuration status | Required evidence before any operational claim |
|---|---|---|---|
| PROP-01 | Conventional independently controlled electric underwater propulsors | Operational reference concept; detailed performance not established | Validated equipment data, hydrodynamic analysis, control verification and independent review |
| MHD-01 | Straight-duct conduction | Experimental research concept | Reproducible, calibrated test evidence and independent review |
| MHD-02 | Helical / spiral duct | Experimental research concept | Reproducible, calibrated test evidence and independent review |
| MHD-03 | Frequency-modulated MHD | Experimental research concept | Reproducible, calibrated test evidence and independent review |
| MHD-04 | Induction-based MHD | Experimental research concept | Reproducible, calibrated test evidence and independent review |
| PROP-06 | Distributed electric architecture | System-level concept retained in source integration basis | Configuration decision, system architecture and independent review |

No thrust, speed, efficiency, endurance, power rating or production capability is asserted by this register.

### 5. Laboratory and research interfaces
| Workcell identity | Interface owner | Controlled interface records |
|---|---|---|
| M1 — Frequency & Vibration | Research instrumentation | Calibration, excitation settings, raw response data, uncertainty and experiment ID |
| M2 research paths | Research instrumentation / sample system | Sample identity, experiment configuration, environmental conditions and raw data |
| M3 modules | Research instrumentation / protected services | Module identity, enable state, environmental conditions and safety status |
| SH-001 / microscopy | Precision imaging | Image metadata, calibration and sample reference |
| BIO-001 / CELL-004 / RHY-001 | Biological measurement systems | Sample provenance, instrument calibration and data-quality flags |
| HYD-002 / DT-003 | Environmental sensing / data platform | Sensor identity, calibration, environmental context and model version |
| BOT platform | Botanical research | Specimen identity, controlled environmental inputs and observation history |
| MAT-001 / SAMPLE-001 / EXP-001 | Materials and sample management | Chain of custody, containment, contamination controls and experiment provenance |

### 6. Power-domain separation
S-01 identifies distinct functional domains for propulsion, research/laboratory services, occupied-environment critical services and protected emergency functions. The final topology, voltage levels, ratings, distribution hardware, protection settings and cable schedule are not defined by the source material and are deliberately not invented here.

Research equipment and experimental propulsion are not authorized to override independent safety functions or emergency services. Any detailed architecture requires a qualified electrical and systems-safety review.

### 7. Source-backed engineering control values
HYD-001 Rev 0.5 records a preliminary concept envelope of 240 m length, 160 m maximum beam and 48 m overall height. These are concept assumptions, not calibrated dimensions or fabrication geometry. The 500 m-class depth and thousands-scale occupancy are targets requiring independent feasibility and qualification; they are not certified capabilities.

The governing hydrostatic relationships recorded in the source basis are:
- Displacement: Δ = ρ × Vdisp
- Buoyancy: B = ρ × g × Vdisp
- Weight: W = mtotal × g
- Static equilibrium: B = W
- Centre of gravity: CG = Σ(mi ri) / Σ(mi)

No displacement, stability margin, mass, centre of gravity, pressure-boundary rating, payload, speed or endurance is declared verified by this document.

### 8. Engineering evidence register
| Evidence ID | Required record | Current disposition |
|---|---|---|
| EVD-001 | Controlled master image and image-to-drawing overlay | Master visual is authority; calibrated tracing not yet verified |
| EVD-002 | Dimensioned external geometry and coordinate datums | Open |
| EVD-003 | Actual mass and centre-of-gravity ledger | Open / source ledger incomplete |
| EVD-004 | Hydrostatic and stability analysis based on controlled geometry | Open |
| EVD-005 | Pressure-boundary and viewport qualification | Open; specialist review required |
| EVD-006 | Propulsion performance and hydrodynamic evidence | Open |
| EVD-007 | Power load schedule and distribution/protection review | Open |
| EVD-008 | Whole-system thermal balance | Open |
| EVD-009 | Life-support, egress, rescue and emergency-case substantiation | Open |
| EVD-010 | Laboratory equipment and service schedule | Workcell identities exist; detailed equipment schedule open |
| EVD-011 | Safety analysis and independent protective-system verification | Open |
| EVD-012 | Procurement-grade BOM with traceable part data and quantities | Not established; no quantities invented |

### 9. External design-review basis
The 2025 ABS Rules for Building and Classing Underwater Vehicles, Systems and Hyperbaric Facilities identify formal requirements for hull construction, emergency egress, windows, external structures and approved plans. They also require detailed weight/displacement and stability evidence appropriate to the vehicle category. These rules are a review reference, not a claim of compliance or class approval. See the official ABS rules: https://ww2.eagle.org/content/dam/eagle/rules-and-guides/current/special_service/7-rules-for-building-and-classing-underwater-vehicles%2C-systems-and-hyperbaric-facilities-2025/7-uwvs-rules-jan25.pdf

### 10. Issue status
**AQUA-ICD-001 Rev 0.1 — issued as a source-traceable concept interface-control document.** It is suitable for configuration coordination and engineering review. It is not a construction drawing, procurement release, operational authorization, class certificate or fabrication package.

**Attribution:** Jemeill Llamar Jones — originator, inventor and project owner.
