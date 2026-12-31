# LUMEN AQUA-X1 — AQUA-INT-002
## Propulsion, Power, Safety and Vehicle Integration Control Package

**Revision:** 0.1 — CONSOLIDATED SYSTEMS INTEGRATION BASELINE  
**Date:** 30 December 2026  
**Originator, inventor and project owner:** Jemeill Llamar Jones  
**Controlling references:** Master Image-Locked Blueprint Package Rev 0.2; Integrated Engineering Basis SYS-ARCH-002 Rev 0.6; Hydrostatics and Load Basis HYD-001 Rev 0.5; Power & Propulsion Engineering Addendum Rev 0.1; Architecture Integration FMEA Rev 0.1; Technology Integration Addendum Rev 0.3; AQUA-SRC-001.

## 1. Purpose and configuration authority

This package integrates the recovered owner-originated propulsion, power, vehicle, laboratory, robotics and safety architectures into one configuration-controlled system view. It does not replace the original drawings, calculation packages or specialist engineering bases.

The owner-supplied master image and Rev 0.2 image-lock control the exterior. Existing A-02, P-01, L-01 and S-01 sheets remain the source integration sheets. No generic submarine substitution or external silhouette redesign is introduced.

## 2. Vehicle functional zoning

The current controlled SYS-ARCH-002 Rev 0.6 functional arrangement is used:

| Zone | Function | Main systems |
|---|---|---|
| A | Command and navigation | Command stations, navigation, sonar, communications, mission control |
| B | Science operations | Laboratories, sample handling, observation, geology/oceanography payloads |
| C | Habitation and life support | Accommodation, atmosphere, water, food, sanitation, medical and human factors |
| D | Protected services and refuge | Independent emergency control, protected reserve power, emergency atmosphere and refuge |
| E | Machinery and power | Segregated propulsion drives, electrical conversion, cooling, distribution and maintenance |
| F | External robotics | Manipulator, sampling end-effectors, inspection cameras, sonar and deployable instruments |

This functional zoning is the vehicle systems baseline; detailed pressure boundaries and physical compartment geometry remain subject to qualified design.

## 3. Propulsion configuration register

The controlled engineering basis calls for six distinct development tracks. The following identities and boundaries are retained:

| ID | Configuration | Role | Integration disposition |
|---|---|---|---|
| PROP-01 | Conventional independently controlled electric underwater propulsors | Operational reference and maneuvering baseline | Retain in existing aft housings and approved underside/wing equipment zones |
| MHD-01 | Straight-duct conduction | Experimental MHD research | Separate, removable research configuration; not primary propulsion |
| MHD-02 | Helical/spiral duct | Experimental MHD research | Separate, removable research configuration; not primary propulsion |
| MHD-03 | Frequency-modulated MHD | Experimental MHD research | Separate, removable research configuration; not primary propulsion |
| MHD-04 | Induction-based MHD | Experimental MHD research | Separate, removable research configuration; not primary propulsion |
| PROP-06 | Hybrid distributed electric architecture | Independent propulsion grouping with fault isolation and graceful degradation | Retained as the sixth system-level concept in SYS-ARCH-002; detailed topology and relationship to PROP-01 require owner-controlled configuration decision |

LUMEN-MJ1 remains a separate research program. EP-001 remains a separate underwater electric propulsion program. Neither is silently merged into the six AQUA-X1 tracks or assumed installed.

No experimental MHD concept is represented as a proven drive. Each remains a separate research configuration and must be compared against the conventional electric reference under matched conditions.

## 4. Power-domain and safety architecture

The existing owner engineering basis requires segregated power domains for:
- propulsion;
- life-support and hotel/crew-critical loads;
- laboratory and research payloads;
- protected emergency and reserve loads.

The control architecture retains an independent safety controller and independent protective path. Research computers, autonomy software and experimental propulsion controllers cannot override SAFE-001, life support, emergency power, emergency maneuvering or safe-recovery authority.

MHD test configurations are assigned a dedicated isolated experimental power domain. The interface shall prevent back-feed into critical power domains and retain independent isolation, instrumentation, fault indication and shutdown.

## 5. System interface control matrix

| Interface ID | Connected systems | Controlled exchange | Required closure evidence |
|---|---|---|---|
| INT-01 | Propulsion ↔ power | Operating state, demand, protection, isolation and fault status | Approved load schedule and protection coordination study |
| INT-02 | Propulsion ↔ control/navigation | Commands, feedback, health, degraded mode and inhibit | Reviewed control/interface specification and fault-response verification |
| INT-03 | Propulsion ↔ thermal management | Heat load, temperature, cooling state and leak indication | Measured loss basis and thermal balance |
| INT-04 | Propulsion ↔ structure/hydrodynamics | Mounting envelope, loads, resistance, maneuvering and vibration | Controlled geometry, hydrodynamic analysis and structural review |
| INT-05 | MHD test module ↔ experimental power | Isolated input, measured electrical quantities, interlocks and shutdown | Isolation verification and calibrated measurement record |
| INT-06 | Emergency power ↔ critical systems | Protected supply, reserve state, load shedding and black-start status | Critical-load and autonomy verification |
| INT-07 | Navigation ↔ sonar/DVL/INS/acoustic positioning | Time-stamped measurements, quality flags and sensor health | Common-timebase and disagreement/degraded-mode tests |
| INT-08 | Robotics ↔ command/navigation | Position, force/torque, camera, tool state, inhibit and emergency retract | Local-limit and fail-safe review |
| INT-09 | Laboratories ↔ sample system | Sample ID, custody, containment state and environmental context | End-to-end sample traceability test |
| INT-10 | Research data ↔ instruments | Commands, telemetry, metadata and experiment records | Provenance, audit and native-data integrity verification |

## 6. Energy and thermal accounting framework

The source power addendum establishes:
- usable stored energy is determined from average load and required duration;
- installed energy must account for allowable depth of discharge, discharge-path efficiency and retained end-of-life capacity;
- heat rejection must include conversion losses and all auxiliary loads;
- no battery capacity, propulsion rating or cooling capacity is approved until the controlled load schedule and equipment data exist.

The consolidated load register shall distinguish normal, peak, transient, emergency and black-start cases. It shall separately identify propulsion, laboratory, life-support, navigation, robotics, hotel loads and reserve loads. Energy-harvesting research is assigned zero mission-power credit until net usable output is independently demonstrated after all input and auxiliary losses.

## 7. Hydrodynamic and mass-property integration

The HYD-001 Rev 0.5 source identifies a preliminary concept envelope of 240 m length, 160 m maximum beam and 48 m overall height. These are concept assumptions, not scaled measurements or certified dimensions. The current Rev 0.2 master package also identifies a 500 m-class target and thousands-scale occupancy requirement as requirements to assess, not demonstrated capability.

The controlled hydrostatic relationships remain:
- Displacement: Δ = ρ × Vdisp.
- Buoyancy: B = ρ × g × Vdisp.
- Weight: W = mtotal × g.
- Static equilibrium: B = W at the selected equilibrium condition.
- Centre of gravity: CG = Σ(mi ri) / Σ(mi).
- Trim and heel require moment balance with CB/CG and tank/free-surface states.

The mass and CG ledger is presently unpopulated for primary structure, pressure compartments, propulsion, energy storage, power conversion, life support, laboratories, robotics, occupants, consumables, ballast and reserves. No displacement, payload, stability margin, range, speed or endurance claim is inferred.

## 8. Experimental propulsion evidence framework

Each MHD configuration retains its own specialist engineering basis, test record, revision history and validation status. Evidence must include calibrated electrical input, measured output, flow/thrust where applicable, thermal response, material/electrochemical effects, uncertainty, repeatability and independent review. Comparisons must use matched boundary conditions and account for all auxiliaries and losses.

The located specialist packages mark their verification items OPEN and explicitly block fabrication release pending completed requirements, selected topology, reviewed coupled analyses, dimensioned drawings, verified BOM, protection/FMEA, approved test arrangements and independent review. This integration package does not change those statuses.

## 9. Mission, occupancy and pressure-depth requirements

The current owner addendum updates the earlier 5–8-person baseline to a thousands-scale occupancy ambition and identifies a 500 m-class target. Neither is a verified capacity or certified operating depth. Feasibility must be evaluated against actual pressure-rated volume, structural qualification, life support, egress, rescue, emergency refuge, mass properties and mission duration.

The older conversational 30–35 m × 16–20 m × 7–9 m envelope is superseded for current requirements tracking by the source HYD-001 Rev 0.5 240 m × 160 m × 48 m concept assumptions. Neither envelope is a fabrication drawing. Resolve the owner-approved configuration and its relationship to the locked image before dimensional general arrangement release.

## 10. Integrated verification and design closure register

| Work package | Existing source | Required closure |
|---|---|---|
| Exterior/configuration | Master Image-Locked Blueprint Rev 0.2 | Controlled 3D geometry and configuration revision |
| General arrangement | A-02 / SYS-ARCH-002 | Coordinate-controlled zone layout, access and service envelopes |
| Propulsion | P-01 / four MHD specialist bases / SYS-ARCH-002 | Reconciled propulsion grouping, hydrodynamic basis, interface definitions and independent review |
| Power | Power & Propulsion Addendum / S-01 | Complete load schedule, energy reserve, one-line architecture and protection study |
| Hydrostatics/mass | HYD-001 / MASS-001 | Actual external CAD, mass/CG ledger, tank states, displacement and stability analyses |
| Pressure structure | SYS-ARCH-002 / SAFETY-QUAL-001 | Qualified pressure-boundary architecture and independent structural qualification |
| Thermal | Power Addendum / FMEA | Whole-vessel heat balance and cooling/fault case analysis |
| Safety | SAFE-001 / FMEA / SAFETY-QUAL-001 | Hazard analysis, independent protective paths and rescue/emergency case closure |
| Laboratories | L-01 / LAB-ARCH-001 | Equipment/service allocation and sample workflow integration |
| Robotics | F-01 / robotics interfaces | Manipulator envelope, loads, isolation, control and recovery verification |
| Data/metrology | DATA-001 / ATLAS-001 / MET-001 / CTRL-001 | Time synchronization, calibration, traceability and data-integrity validation |

## 11. Configuration corrections and source precedence

1. The master image Rev 0.2 controls the exterior.
2. SYS-ARCH-002 Rev 0.6 controls the retrieved functional vehicle zones and six propulsion concept tracks.
3. HYD-001 Rev 0.5 supplies the current located 240 × 160 × 48 m preliminary envelope assumption.
4. The current 500 m-class and thousands-scale occupancy requirements remain unvalidated targets.
5. The four MHD concepts remain separate experiments.
6. Conventional electric propulsion remains the operational reference baseline.
7. LUMEN-MJ1 and EP-001 remain separate programs.
8. M1 remains completed; it is retained as an instrument capability and is not reopened.
9. No source is overwritten; all original owner files and revisions remain authoritative.

## 12. Status

**CONSOLIDATED SYSTEMS INTEGRATION BASELINE — REV 0.1.** This package is a source-linked conceptual integration and requirements-control deliverable. It is not a pressure-vessel design, detailed construction drawing, operational approval, verified performance report, procurement BOM or fabrication release. High-consequence pressure, life-support, electrical and propulsion systems require qualified specialist engineering and independent safety review.

**Attribution:** Jemeill Llamar Jones — originator, inventor and project owner.
