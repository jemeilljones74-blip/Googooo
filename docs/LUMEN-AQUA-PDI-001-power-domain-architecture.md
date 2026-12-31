# LUMEN AQUA-X1 — PDI-001
## Power-Domain Architecture and Electrical Interface Register

**Revision:** 0.1  
**Issue date:** 30 December 2026  
**Originator / inventor / project owner:** Jemeill Llamar Jones  
**Authority:** Authorized Master Visual Rev 0.2; A-02, P-01, L-01, S-01; AQUA-ICD-001 Rev 0.1; EID-001 Rev 0.1.

## 1. Purpose and configuration boundary

PDI-001 records the source-defined power domains and their system interfaces for AQUA-X1. It is a functional electrical architecture document, not a detailed electrical one-line, wiring diagram, switchboard design, battery design, cable schedule or construction instruction.

The document preserves the existing concept and does not select or invent power-generation equipment, storage chemistry, voltage levels, distribution ratings, protection settings, conductor sizes or equipment quantities.

## 2. Functional power-domain architecture

```mermaid
flowchart TB
  SRC["Power sources / storage
selection not established"]
  MGMT["Power management and monitoring
functional role only"]
  PP["PD-01
Propulsion power domain"]
  PR["PD-02
Laboratory and research domain"]
  PC["PD-03
Critical occupied-environment services"]
  PE["PD-04
Protected emergency reserve"]
  SAFE["SAFE-001
Independent safety authority"]
  DATA["DATA-001 / ATLAS-001
Energy and event records"]
  THERM["Thermal management interfaces"]
  SRC --> MGMT
  MGMT --> PP
  MGMT --> PR
  MGMT --> PC
  MGMT --> PE
  PP --> DATA
  PR --> DATA
  PC --> DATA
  PE --> DATA
  PP --> THERM
  PR --> THERM
  PC --> THERM
  PE --> THERM
  SAFE -. independent protective authority .-> MGMT
  SAFE -. protective interface .-> PP
  SAFE -. protective interface .-> PR
  SAFE -. critical-service monitoring .-> PC
  SAFE -. reserve monitoring .-> PE
```

**Interpretation:** Four functional domains are retained from S-01. The diagram does not assert that they are galvanically isolated, establish a common or separate bus topology, or define source redundancy. Those are unresolved engineering decisions requiring qualified design and safety review.

## 3. Domain interface register

| Domain ID | Functional allocation | Source-defined consumers | Required design evidence |
|---|---|---|---|
| PD-01 | Propulsion | PROP-01 electric propulsion reference | Verified propulsion equipment data, demand profile, protection coordination, fault isolation, thermal and operational analysis |
| PD-02 | Laboratory and research | M1, M2 paths, M3 modules, BIO-001, CELL-004, RHY-001, BOT platform, MAT-001, SH-001 and related instrumentation | Equipment-level service schedule, operating modes, simultaneous-use assumptions, isolation and safety review |
| PD-03 | Critical occupied-environment services | Life-support and essential vessel services | Qualified critical-load list, continuity requirements, failure analysis and emergency operating cases |
| PD-04 | Protected emergency reserve | Emergency and recovery functions identified by S-01 | Independently reviewed reserve philosophy, emergency demand basis, monitoring and verification evidence |

## 4. Power consumers and interface ownership

| Consumer group | Interface owner | Inputs to be controlled | Output / evidence |
|---|---|---|---|
| Propulsion drives and propulsors | P-01 / PROP-01 | Approved equipment demand and operating state | Energy use, health, protective events and availability |
| MHD research articles | P-01 / MHD-01…04 | Separately authorized research configuration and isolated test service | Experiment energy record, interlock state, measured response and shutdown status |
| Laboratory workcells | L-01 | Instrument identity, operating mode and approved service profile | Per-experiment energy and thermal record |
| Navigation and sensors | S-01 | Qualified equipment service needs and uptime classification | Sensor health, continuity and fault status |
| External robotics | EID-001 | Approved operating mode and equipment service profile | State, health and energy record |
| Data and metrology | S-01 / DATA-001 / MET-001 | Equipment service needs, time reference and backup expectations | Data availability, calibration/provenance and event records |
| Critical vessel services | S-01 / SAFE-001 | Defined critical-service requirements | Alarm, reserve status and verified continuity evidence |
| Thermal management | Cross-domain | Equipment heat-rejection requirements and operating states | Temperatures, cooling availability and thermal event records |

## 5. Electrical load schedule — controlled template

The source records do not establish verified manufacturer/model identities, ratings or equipment counts for the listed consumers. Accordingly, this is a load-schedule register, not a numerical load calculation.

| Load ID | Load group | Quantity | Rated input | Duty / simultaneity | Source status |
|---|---|---:|---:|---|---|
| LD-001 | Propulsion drive assemblies | TBD | TBD | To be supported by selected equipment and mission profile | Open |
| LD-002 | Navigation and acoustic sensors | TBD | TBD | To be supported by selected equipment | Open |
| LD-003 | External robotics and sampling | TBD | TBD | To be supported by approved operating cases | Open |
| LD-004 | MHD-01 research article | TBD | TBD | Separate experiment profile required | Open |
| LD-005 | MHD-02 research article | TBD | TBD | Separate experiment profile required | Open |
| LD-006 | MHD-03 research article | TBD | TBD | Separate experiment profile required | Open |
| LD-007 | MHD-04 research article | TBD | TBD | Separate experiment profile required | Open |
| LD-008 | Laboratory instruments and workcells | TBD | TBD | Instrument-specific and simultaneous-use basis required | Open |
| LD-009 | Data, computing and metrology | TBD | TBD | Availability and redundancy basis required | Open |
| LD-010 | Thermal management | TBD | TBD | Equipment heat balance required | Open |
| LD-011 | Critical occupied-environment services | TBD | TBD | Critical-service and emergency case basis required | Open |
| LD-012 | Emergency and recovery services | TBD | TBD | Independently reviewed emergency demand basis required | Open |

No connected load, demand factor, reserve margin, energy capacity or endurance figure is calculated without verified equipment inputs and a controlled operating profile.

## 6. Protection, monitoring and control requirements

The following are design requirements for subsequent specialist review, not implemented protection settings:

- Safety-critical services must have a documented priority and continuity basis.
- Research experiments must not override independent safety functions.
- Each consumer group must have a defined normal, standby, fault and maintenance state.
- Abnormal conditions must be detectable, annunciated, recorded and reviewed.
- Protection coordination and fault isolation must be demonstrated for the final selected architecture.
- Monitoring must preserve time, configuration, calibration and event provenance.
- Any shared services must be assessed for common-cause failure and loss of essential functions.
- Emergency reserve claims must be supported by a verified demand profile and demonstrated test evidence.

## 7. Energy and thermal accounting

For every equipment item, the controlled equipment record should retain manufacturer/model, operating mode, measured or certified input demand, duty profile, thermal rejection, service dependencies and source evidence.

At system level, the design review must reconcile:
- Installed equipment input demand.
- Simultaneous and mission-specific operating demand.
- Conversion and distribution losses.
- Thermal rejection under defined operating cases.
- Critical-service continuity and emergency demand.
- Energy reserve and endurance under a substantiated mission profile.

No system-level energy balance is asserted in this revision.

## 8. Required source records for numerical completion

| Record ID | Required source | Completion criterion |
|---|---|---|
| PWR-SRC-001 | Selected power source and storage equipment documentation | Exact model, certified ratings, limits and environmental qualification |
| PWR-LOAD-001 | Equipment-level load data | Traceable load for every installed consumer |
| PWR-MODE-001 | Approved mission and operating-mode definitions | Supported duty and simultaneity assumptions |
| PWR-ONE-001 | Qualified electrical one-line and protection architecture | Reviewed topology, protection and isolation design |
| PWR-CAB-001 | Controlled cable and connector schedule | Selected equipment interfaces and qualified installation design |
| PWR-THERM-001 | Thermal balance | Supported heat rejection and cooling demand |
| PWR-SAFE-001 | Electrical hazard and safety review | Independent review and verification evidence |
| PWR-TEST-001 | Verification plan and results | Traceable acceptance criteria and witnessed results |

## 9. Issue status

**PDI-001 Rev 0.1 — issued as a functional power-domain architecture and interface register.**

The four functional domains and their relationships are documented. Numerical load calculations, detailed electrical one-line, equipment selection, wiring, cable schedules, protection settings and procurement release remain unissued because the controlling source package does not provide the required verified equipment data.

This document is not a construction drawing, procurement release, energized-system procedure, operational authorization or fabrication approval.

**Attribution:** Jemeill Llamar Jones — originator, inventor and project owner.
