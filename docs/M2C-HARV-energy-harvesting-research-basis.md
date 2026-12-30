# M2C-HARV — Energy-Harvesting Research Configuration Basis

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Owner / originator:** Jemeill Llamar Jones  
**Parent:** M2C-ELEC-001 Rev 0.1; M2C-CALC-001 Rev 0.1; M2C-PWR-001 Rev 0.1

## 1. Research boundary
M2C-HARV is a separately controlled research configuration for evaluating an identified energy-harvesting source and its net measured contribution. It is not the conventional supply, not an approved operating source for M2-C, and not authorized for connection to the conventional bus.

The source technology and transduction mechanism must be explicitly identified in a future approved experiment definition. This basis does not assume that vibration, optical, thermal, electromagnetic or other ambient energy is available at a useful level.

## 2. Measurement boundary
For each test interval, separately record:
- the defined source/input condition and, where measurable, input energy;
- gross harvested electrical energy at a declared output boundary;
- conditioning and conversion losses;
- storage charge/discharge losses;
- sensing, control and auxiliary consumption;
- net delivered energy after losses and auxiliary loads;
- instrument identity, calibration status, uncertainty, duration and environmental conditions.

Use synchronized measurements and a consistent boundary. Report both energy and power-versus-time; do not compare measurements taken over different intervals as if equivalent.

## 3. Evaluation method
A research evaluation must predeclare the source condition, measurement boundary, test duration, instrument range, sampling approach, uncertainty method and pass/fail criteria. Repeat measurements under documented conditions and preserve raw records through M2C-DATA-001.

The net energy balance is evaluated as:

E_net = E_gross_harvested - E_conversion_and_storage_losses - E_auxiliary

A positive measured net contribution in a defined interval does not establish continuous self-sufficiency, positive lifetime energy, or ability to operate M2-C. Those claims require a broader, independently reviewed system boundary and repeatable evidence.

## 4. Isolation and configuration controls
- Maintain separation from M2C-PWR-001 unless a future engineering change explicitly authorizes a reviewed interface.
- Do not parallel sources or backfeed the conventional supply.
- Any storage element, power converter or interface requires its own verified component data and safety review.
- Mark test configuration and wiring state in the run record.
- Stop research activity if measurement boundaries, isolation or protective conditions are uncertain.

## 5. Verification evidence
Required evidence includes an approved experiment definition; identified source mechanism; controlled schematic and boundary diagram; calibrated instrumentation; component data; energy balance with uncertainty; repeated raw datasets; isolation/safety review; and independent disposition.

## 6. Status
**RESEARCH BASIS ONLY — NOT FOR POWER-BUS INTEGRATION OR OPERATION.** No energy output, efficiency, net gain, self-sufficiency or physical test result is claimed.

**Attribution:** Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
