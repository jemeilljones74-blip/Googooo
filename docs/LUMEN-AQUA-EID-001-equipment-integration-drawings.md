# LUMEN AQUA-X1 — EID-001
## Equipment Integration Drawings and Subsystem Register

**Revision:** 0.1  
**Issue date:** 30 December 2026  
**Originator / inventor / project owner:** Jemeill Llamar Jones  
**Authority:** Authorized Master Visual Rev 0.2; A-02, P-01, L-01, S-01; AQUA-ICD-001 Rev 0.1.

## Drawing EID-001-A — Vehicle-level equipment integration

The diagram below records functional interfaces only. It is not a cable, piping, pressure-boundary or construction drawing.

```mermaid
flowchart TB
  CMD["Command / Navigation"]
  SAFE["SAFE-001 Independent Safety"]
  DATA["DATA-001 / ATLAS-001"]
  MET["MET-001 / CTRL-001"]
  PWRP["Propulsion Power Domain"]
  PWRE["Laboratory / Research Power Domain"]
  PWRL["Life-Support Critical Domain"]
  PWRS["Protected Emergency Reserve"]
  PROP["PROP-01 Electric Propulsion Reference"]
  MHD["MHD-01 / 02 / 03 / 04 Separate Research Articles"]
  LAB["L-01 Research Workcells"]
  SAMPLE["SAMPLE-001 / EXP-001"]
  NAV["Navigation Sensors / Sonar / INS / DVL"]
  ROB["External Robotics / Sampling Interface"]
  THERM["Thermal Management Interfaces"]
  CMD --> PROP
  CMD --> NAV
  CMD --> ROB
  PWRP --> PROP
  PWRE --> MHD
  PWRE --> LAB
  PWRL --> SAFE
  PWRS --> SAFE
  PROP --> THERM
  LAB --> THERM
  MHD --> THERM
  LAB --> SAMPLE
  SAMPLE --> DATA
  NAV --> DATA
  PROP --> DATA
  MHD --> DATA
  LAB --> DATA
  MET --> DATA
  SAFE -. protective authority .-> PROP
  SAFE -. protective authority .-> MHD
  SAFE -. protective authority .-> LAB
  SAFE -. critical-service monitoring .-> PWRL
```

## Drawing EID-001-B — Propulsion subsystem boundary

The source-defined operational reference remains independently controlled electric underwater propulsion. The four MHD concepts are segregated research articles and are not represented as proven operational propulsion.

```mermaid
flowchart LR
  PC["Maneuver Command"]
  PWR["Dedicated Propulsion Power"]
  DRIVE["Drive / Control / Protection"]
  MOT["Electric Propulsor Assembly"]
  FEED["Vehicle / Hydrodynamic Response"]
  FB["Health / Status / Feedback"]
  SAFE["SAFE-001"]
  PC --> DRIVE
  PWR --> DRIVE
  DRIVE --> MOT
  MOT --> FEED
  FEED --> FB
  FB --> PC
  SAFE -. independent inhibit .-> DRIVE
```

**Equipment records required:** selected propulsor manufacturer/model; verified motor and drive ratings; mounting envelope; mass; cooling demand; cable and connector data; control protocol; environmental qualification; measured thrust/power data; maintenance requirements. No values are assigned until source evidence is available.

## Drawing EID-001-C — Experimental MHD segregation

```mermaid
flowchart TB
  RCTRL["Research Control / Test Authorization"]
  RPOWER["Isolated Experimental Supply"]
  SAFE["Independent Safety Interlocks"]
  MEAS["Calibrated Measurement / Data Acquisition"]
  M1["MHD-01 Straight-Duct Conduction"]
  M2["MHD-02 Helical / Spiral Channel"]
  M3["MHD-03 Time-Varying Excitation"]
  M4["MHD-04 Induction-Based"]
  RCTRL --> RPOWER
  RCTRL --> MEAS
  RPOWER --> M1
  RPOWER --> M2
  RPOWER --> M3
  RPOWER --> M4
  M1 --> MEAS
  M2 --> MEAS
  M3 --> MEAS
  M4 --> MEAS
  SAFE -. independent inhibit .-> RPOWER
  SAFE -. independent inhibit .-> RCTRL
```

Each research article requires its own configuration record, isolation boundary, test authorization, calibrated instrumentation, raw-data retention and hazard review. Shared supply or measurement infrastructure does not merge the four designs.

## Drawing EID-001-D — Laboratory equipment integration

```mermaid
flowchart TB
  LPOWER["Laboratory Power Domain"]
  SAFE["SAFE-001"]
  CTRL["MET-001 / CTRL-001"]
  DATA["DATA-001 / ATLAS-001"]
  SAMPLE["SAMPLE-001 / EXP-001"]
  M1["M1 Frequency & Vibration"]
  M2["M2 Research Paths"]
  M3["M3 Research Modules"]
  BIO["BIO-001 / CELL-004 / RHY-001"]
  BOT["BOT Platform"]
  MAT["MAT-001 / Microscopy / SH-001"]
  HYD["HYD-002 / DT-003"]
  LPOWER --> M1
  LPOWER --> M2
  LPOWER --> M3
  LPOWER --> BIO
  LPOWER --> BOT
  LPOWER --> MAT
  LPOWER --> HYD
  CTRL --> M1
  CTRL --> M2
  CTRL --> M3
  CTRL --> BIO
  CTRL --> BOT
  CTRL --> MAT
  CTRL --> HYD
  M1 --> DATA
  M2 --> DATA
  M3 --> DATA
  BIO --> DATA
  BOT --> DATA
  MAT --> DATA
  HYD --> DATA
  SAMPLE --> DATA
  SAFE -. interlock .-> LPOWER
```

## Equipment integration register

| Equipment group | Existing source identity | Integration boundary | Equipment/BOM evidence still required |
|---|---|---|---|
| Electric propulsion | PROP-01 / P-01 | Dedicated propulsion power, drive/control, propulsor, vehicle feedback, thermal and safety interfaces | Selected equipment, count, ratings, mounting, cooling, cable schedule, verified vendor data |
| MHD research | MHD-01 to MHD-04 | Four independent research articles under isolated experimental power and independent safety | Separate part-level BOM, geometry, electrical details, test evidence and qualification |
| Navigation | Navigation / sonar / INS / DVL / acoustic positioning | Time-synchronized sensor inputs to command and data systems | Selected models, mounting, environmental qualification, timing and interface protocols |
| External robotics | Robotics / sampling interface | Command, telemetry, imaging, sample handling and recovery | Manipulator model, degrees of freedom, reach, payload, mounting and recovery evidence |
| Laboratory instrumentation | M1, M2, M3, SH-001, microscopy, BIO-001, CELL-004, RHY-001, HYD-002, DT-003, BOT platform, MAT-001 | Research power, control, thermal, sample and data services | Exact equipment identities, quantities, footprints, mass, power, heat and service needs |
| Data and metrology | DATA-001, ATLAS-001, MET-001, CTRL-001 | Raw-data, provenance, calibration, timing and configuration | Hardware/software bill, network topology, storage sizing, cybersecurity and retention controls |
| Critical vessel services | Life support, emergency reserve, navigation and safety | Segregated critical service and independent protection | Qualified equipment selection, capacity analysis, emergency duration and certification evidence |

## Equipment master register — procurement control

No procurement line is marked released until it has a traceable source, exact manufacturer and model, quantity, configuration, verified specification, approved interface and authorized procurement status.

| Line | Equipment family | Quantity | Manufacturer / model | Procurement status |
|---|---|---:|---|---|
| EQ-001 | Electric propulsion assemblies | TBD | TBD | Not released |
| EQ-002 | Propulsion drives and protective equipment | TBD | TBD | Not released |
| EQ-003 | MHD-01 research article components | TBD | TBD | Research configuration only |
| EQ-004 | MHD-02 research article components | TBD | TBD | Research configuration only |
| EQ-005 | MHD-03 research article components | TBD | TBD | Research configuration only |
| EQ-006 | MHD-04 research article components | TBD | TBD | Research configuration only |
| EQ-007 | Navigation and acoustic sensor suite | TBD | TBD | Not released |
| EQ-008 | External robotics and sampling equipment | TBD | TBD | Not released |
| EQ-009 | Laboratory instrumentation | TBD | TBD | Not released |
| EQ-010 | Data, metrology and control equipment | TBD | TBD | Not released |
| EQ-011 | Thermal-management equipment | TBD | TBD | Not released |
| EQ-012 | Life-support and emergency equipment | TBD | TBD | Not released |

## Drawing and evidence status

| Record | Status |
|---|---|
| Vehicle-level functional integration | Issued at concept interface level |
| Propulsion subsystem boundary | Issued at concept interface level |
| Four separate MHD research boundaries | Issued at concept interface level |
| Laboratory equipment integration | Issued at concept interface level |
| Part-numbered procurement BOM | Not established |
| Equipment ratings and quantities | Not established |
| Dimensioned installation / mounting drawings | Not established |
| Cable, piping and connector schedules | Not established |
| Pressure-boundary penetrations and structural details | Not established |
| Fabrication / installation release | Not issued |

**Release note:** EID-001 is a controlled system-integration drawing set for engineering coordination. The diagrams are functional block schematics, not wiring diagrams or fabrication drawings. No hidden geometry, equipment ratings, quantities or manufacturing details have been inferred from the master visual.

**Attribution:** Jemeill Llamar Jones — originator, inventor and project owner.
