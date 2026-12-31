# LUMEN AQUA-X1 — TMI-001
## Thermal Management and Environmental Control Integration Register

**Revision:** 0.1  
**Issue date:** 30 December 2026  
**Originator / inventor / project owner:** Jemeill Llamar Jones  
**Authority:** Owner-authorized Master Visual Rev 0.2; A-02, P-01, L-01, S-01; AQUA-ICD-001 Rev 0.1; EID-001 Rev 0.1; PDI-001 Rev 0.1.

## 1. Purpose

TMI-001 establishes the functional thermal-management and occupied-environment interfaces for the existing AQUA-X1 concept. It preserves the source architecture and identifies equipment data and evidence needed for a later qualified design. It does not select or size heat exchangers, pumps, compressors, ducts, valves, pressure boundaries, atmosphere equipment or other hardware.

## 2. Functional thermal architecture

```mermaid
flowchart TB
  P["PROP-01 Electric Propulsion"]
  R["MHD-01 / 02 / 03 / 04 Research Articles"]
  L["L-01 Laboratory Workcells"]
  C["Computing / Data / Metrology"]
  H["Thermal Management Functional Layer"]
  MON["Temperature / Flow / Equipment Health Monitoring"]
  ENV["Occupied-Environment Control"]
  SAFE["SAFE-001 Independent Safety"]
  DATA["DATA-001 / ATLAS-001"]
  P --> H
  R --> H
  L --> H
  C --> H
  H --> MON
  H --> ENV
  MON --> DATA
  ENV --> DATA
  SAFE -. independent protective authority .-> H
  SAFE -. critical environment monitoring .-> ENV
```

The diagram records functional relationships only. It does not establish a common coolant loop, seawater interface, pressure boundary, fluid, operating temperature, flow rate, redundancy arrangement or equipment capacity.

## 3. Heat-source and thermal-interface register

| Interface ID | Source system | Thermal concern to be characterized | Required source evidence |
|---|---|---|---|
| TH-001 | PROP-01 electric propulsion | Motor, drive and associated equipment heat rejection across defined operating states | Selected equipment datasheets, verified losses, duty profile and qualified thermal analysis |
| TH-002 | MHD-01 | Experimental article and supply heat during authorized research | Configuration-specific measured input/output, thermal measurements and test records |
| TH-003 | MHD-02 | Experimental article and supply heat during authorized research | Configuration-specific measured input/output, thermal measurements and test records |
| TH-004 | MHD-03 | Time-varying research equipment thermal response | Configuration-specific measured input/output, thermal measurements and test records |
| TH-005 | MHD-04 | Induction research article thermal response | Configuration-specific measured input/output, thermal measurements and test records |
| TH-006 | M1 / M2 / M3 workcells | Instrument and experiment thermal loads | Exact equipment identities, manufacturer data and operating profiles |
| TH-007 | BIO / BOT / MAT / microscopy workcells | Environmental stability and instrument heat rejection | Equipment specifications and research environmental requirements |
| TH-008 | DATA / computing / metrology | Continuous and peak computing/instrument heat loads | Selected hardware, certified power data and use profile |
| TH-009 | Occupied spaces and critical services | Occupant heat, humidity and environmental control loads | Independently reviewed occupancy and environmental design basis |
| TH-010 | External environment interfaces | Heat transfer and environmental boundary conditions | Qualified vehicle environmental model and reviewed interface definition |

## 4. Environmental-control functional register

| Function ID | Functional scope | Source-defined relationship | Evidence required |
|---|---|---|---|
| ENV-001 | Occupied-environment monitoring | S-01 critical services and SAFE-001 | Defined environmental limits, selected sensors, calibration and alarm verification |
| ENV-002 | Atmosphere management | Life-support functional domain | Qualified life-support design basis, contaminant control, monitoring and emergency-case analysis |
| ENV-003 | Temperature and humidity management | Thermal management and occupied-environment control | Occupancy basis, environmental setpoints, heat/moisture loads and validated system analysis |
| ENV-004 | Fire and smoke detection interfaces | Critical services and independent safety | Hazard analysis, detection coverage, alarm logic and independent verification |
| ENV-005 | Research-space environmental control | L-01 workcells | Workcell-specific conditions, cross-contamination controls and instrument requirements |
| ENV-006 | Emergency environmental continuity | Protected emergency reserve / SAFE-001 | Defined emergency scenarios, duration basis, qualified equipment and verification evidence |
| ENV-007 | Monitoring and event provenance | MET-001 / CTRL-001 / DATA-001 | Calibration, time synchronization, alarms, trends and retained event records |

## 5. Thermal load schedule — source-controlled template

Numerical values are not assigned because the recovered source package does not provide a verified equipment-level heat-load schedule.

| Load ID | Equipment group | Quantity | Verified heat rejection | Duty / operating case | Status |
|---|---|---:|---:|---|---|
| TL-001 | Propulsion motors and drives | TBD | TBD | Mission operating cases required | Open |
| TL-002 | MHD-01 research article | TBD | TBD | Separate experiment profile required | Open |
| TL-003 | MHD-02 research article | TBD | TBD | Separate experiment profile required | Open |
| TL-004 | MHD-03 research article | TBD | TBD | Separate experiment profile required | Open |
| TL-005 | MHD-04 research article | TBD | TBD | Separate experiment profile required | Open |
| TL-006 | Laboratory instrumentation | TBD | TBD | Equipment-level profiles required | Open |
| TL-007 | Computing and data systems | TBD | TBD | Continuous/peak use profile required | Open |
| TL-008 | Occupied spaces and critical services | TBD | TBD | Occupancy and environmental basis required | Open |
| TL-009 | Auxiliary equipment | TBD | TBD | Verified inventory required | Open |

## 6. Monitoring, controls and safety interfaces

The subsequent detailed design should provide:
- Traceable sensor identity, location, calibration state and measurement uncertainty.
- Defined alarm and abnormal-condition handling for each monitored critical function.
- Independent safety authority that cannot be overridden by research or general-purpose control software.
- Recorded operating configuration, time, environmental state, faults and maintenance events.
- Reviewed common-cause and loss-of-service assessments for shared thermal and environmental functions.
- Verified emergency continuity requirements for critical occupied-environment services.
- Controlled environmental boundaries between research workcells where contamination or cross-interference is relevant.

No alarm setpoints, control sequences, protective settings or environmental limits are created by this concept-level register.

## 7. Required engineering source records

| Evidence ID | Required record | Completion criterion |
|---|---|---|
| TH-EVD-001 | Equipment thermal data | Exact manufacturer/model and traceable loss/heat-rejection data for every installed item |
| TH-EVD-002 | Operating and mission profiles | Approved operating cases, duty cycles and simultaneity assumptions |
| TH-EVD-003 | System thermal balance | Reconciled equipment loads, environmental loads, losses and defined boundary conditions |
| TH-EVD-004 | Thermal architecture | Reviewed system topology, interfaces, failure states and maintainability |
| TH-EVD-005 | Environmental design basis | Defined occupied and research environmental requirements with supporting analysis |
| TH-EVD-006 | Life-support and emergency analysis | Qualified critical-service basis and independently reviewed emergency cases |
| TH-EVD-007 | Controls and instrumentation | Selected equipment, calibration plan, alarms, data provenance and verification records |
| TH-EVD-008 | Safety and hazard review | Independent review of thermal, environmental and critical-service hazards |

## 8. Configuration and release status

**TMI-001 Rev 0.1 — issued as a functional thermal-management and environmental-control integration register.**

Source-defined system relationships are recorded. Numerical thermal loads, environmental setpoints, equipment selections, detailed fluid or ventilation topology, piping/ducting, control settings, construction details and procurement quantities remain unissued until supported by controlled engineering inputs and qualified review.

This document is not a life-support design, pressure-system design, construction drawing, procurement release, operational authorization or fabrication approval.

**Attribution:** Jemeill Llamar Jones — originator, inventor and project owner.
