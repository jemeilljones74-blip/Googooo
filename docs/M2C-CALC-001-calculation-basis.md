# M2C-CALC-001 — Engineering Calculation Basis and Input Register

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING REVIEW  
**Owner / originator:** Jemeill Llamar Jones  
**Parent baseline:** ER-038 Rev 0.1; M2C-ASSY-001 Rev 0.2; M2C-ICD-001 Rev 0.1  
**Status:** Calculation framework only; no numerical design release

## 1. Purpose
Establish the calculation categories, governing relationships, required source inputs, and review evidence needed to progress M2-C detailed design. This register deliberately does not invent component data, material properties, tolerances, loads, duty cycles, electrical ratings, or performance requirements.

## 2. Configuration and units
The previously recorded 24 × 18 × 18 in envelope remains provisional; its external/internal interpretation and source drawing have not been reconciled in this record. The calculation owner must declare units and coordinate frames for every input and output. Convert units explicitly and preserve the original source units.

## 3. Calculation register
| Calc ID | Subject | Required inputs | Output / closure evidence |
|---|---|---|---|
| CAL-01 | Packaging and work envelope | Controlled source drawing, external/internal boundary, access and service clearances, datum scheme | Dimensioned envelope and interference review |
| CAL-02 | Frame and mounting | Component masses, centers of gravity, support geometry, material properties, load cases, joint definitions | Stress/deflection results, assumptions, margins, independent review |
| CAL-03 | XY/Z positioning | Travel, payload, acceleration, duty cycle, accuracy/repeatability requirements, stage data | Capacity and performance budget against verified component data |
| CAL-04 | Carrier/tool interface | Sample/tool mass and geometry, retention concept, datum and collision envelopes | Interface loads, clearance assessment, repeatability criteria |
| CAL-05 | Imaging and optics | Field of view, working distance, sensor data, lens data, illumination conditions, target feature size | Optical coverage and resolution budget |
| CAL-06 | Metrology and uncertainty | Reference artifacts, calibration data, instrument specifications, repeatability data, environmental conditions | Traceable uncertainty budget and acceptance guard band |
| CAL-07 | Control and data | Sampling rates, latency requirements, sensor interfaces, timebase and storage requirements | Timing, acquisition, synchronization and retention budgets |
| CAL-08 | Conventional power | Verified component ratings, duty cycle, simultaneous-load assumptions, source characteristics | Reviewed load schedule and power budget |
| CAL-09 | Thermal/environmental | Component losses, ambient range, enclosure, ventilation assumptions and manufacturer limits | Thermal/environmental assessment |
| CAL-10 | Energy-harvesting research | Defined boundary, calibrated input/output measurements, conversion/storage losses, auxiliary loads and interval | Net energy contribution and measurement uncertainty |

## 4. Governing relationships
These relationships define calculation structure only. They do not supply missing inputs or establish a design result.

### 4.1 Gravity load and moment
For a declared supported mass: F_g = m g  
For a force acting at a declared perpendicular offset: M = F e

The selected load cases, dynamic factors, support conditions, material allowables, and joint behavior must come from approved requirements and verified sources.

### 4.2 Electrical power and energy
For a DC load with measured or verified voltage and current: P = V I  
For a time-varying load over interval [t0,t1]: E = integral(P(t), t0, t1)

A system-level budget must state which loads can operate simultaneously and how transient/duty-cycle behavior is treated. Do not infer ratings from nominal labels or unrelated equipment.

### 4.3 Harvesting net contribution
For one consistently defined measurement interval:
E_net = E_gross_harvested - E_conversion_storage_losses - E_auxiliary

Record source/input energy separately. State the measurement boundary and include instrument uncertainty. A positive result for one interval is not, by itself, evidence of sustained self-sufficiency or a complete system energy balance.

### 4.4 Image scale calibration
For a reference span of known length L_ref spanning p_ref pixels:
s = L_ref / p_ref
For a target span p_target pixels:
L_target = p_target s

The method is valid only when the reference and target lie in a compatible calibrated plane and perspective/distortion effects are addressed. Use multiple independent reference spans where the imaging geometry requires it; preserve raw pixel measurements and calibration metadata.

### 4.5 Measurement uncertainty
For independent input quantities x_i with standard uncertainties u_i, first-order propagation is:
u_c = sqrt(sum((partial f / partial x_i)^2 u_i^2))
Expanded uncertainty is:
U = k u_c

The coverage factor, distributions, correlations, calibration traceability, and uncertainty components must be justified in the actual measurement plan. Do not assume independence when inputs share a calibration source.

### 4.6 Acceptance guard band
Where a bilateral tolerance T and expanded uncertainty U are approved, a conservative comparison may use:
absolute(measured - nominal) + U <= T

The project authority must approve the acceptance rule and the applicable tolerance before measurement. This expression does not create a tolerance.

## 5. Mandatory input provenance
Every calculation record must include:
- calculation ID, revision, author, reviewer, and date;
- requirement/source identifier and exact revision;
- input value, units, source, and verification status;
- assumptions and excluded effects;
- equations, method, software/tool version where applicable;
- intermediate and final results with units;
- sensitivity and uncertainty treatment where relevant;
- independent check and disposition of comments.

Use UNKNOWN / NOT PROVIDED for unavailable inputs. Do not replace unknowns with plausible guesses or values borrowed from another machine.

## 6. Calculation release rules
A calculation is not approved merely because the arithmetic is internally consistent. Release requires controlled requirements, verified inputs, justified assumptions, applicable acceptance criteria, independent checking, and signed engineering approval. Any change to loads, envelope, component identity, material, process, or operating mode requires impact review.

## 7. Current calculation state
No machine-specific numerical structural, motion, thermal, optical, electrical, or energy-harvesting calculation is released by this document. The 24 × 18 × 18 in envelope remains provisional. Exact component ratings, material properties, tolerances, load cases, and operating requirements remain to be established from controlled source records.

**DRAFT / PENDING REVIEW — NOT A DESIGN CERTIFICATION OR FABRICATION RELEASE.**

**Attribution:** Project originator and owner: Jemeill Llamar Jones. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
