# LUMEN BTC-M1 — SHA-256 Hardware Research & Independent Validation Charter

Status: Research requirements only · Version 0.1 · 25 December 2026

## Purpose
Define a professional, vendor-neutral framework for evaluating specialized SHA-256 proof-of-work hardware and its supervisory software. This document is not a construction, purchasing, installation, wiring, cooling-loop, or operating guide. High-power hardware evaluation and all physical testing are reserved for qualified engineering organizations under appropriate adult and institutional oversight.

## 1. Functional boundary
Bitcoin mining software prepares work from block templates. Specialized ASIC hardware iterates candidate block-header values and returns results; Bitcoin full-node software independently validates submitted blocks. BTC-M1's supervisory layer must not be represented as changing Bitcoin consensus or making hashes easier.

## 2. Hardware evaluation dimensions
Record, with source and test-condition provenance:
- Sustained and time-windowed SHA-256 hashrate.
- Total equipment energy at a clearly stated measurement boundary.
- Energy efficiency in joules per terahash (J/TH).
- Stability and variance of reported hashrate.
- Thermal behavior as supplied by qualified test reports.
- Acoustic and environmental declarations where relevant.
- Firmware provenance, update policy, and security support lifecycle.
- Measurement uncertainty, calibration traceability, and independent replication.

Do not compare values measured at different boundaries or under undisclosed environmental conditions. Manufacturer typical values are not independent validation.

## 3. Professional validation workstreams
### A. Functional correctness
Independent verification that the compute subsystem processes the defined SHA-256d work format correctly and that accepted results are correctly checked by a separate verifier.

### B. Performance characterization
A qualified laboratory defines the protocol, calibrated instrumentation, observation windows, uncertainty budget, and repeatability analysis. Report sustained throughput, energy, J/TH, and confidence intervals without extrapolating beyond the measured conditions.

### C. Product safety
A qualified product-safety engineer determines the applicable edition and national deviations of IEC/UL/CSA 62368-1 and any additional requirements based on the final product classification, intended environment, and market. The standard is hazard-based and does not certify performance.

### D. Electromagnetic compatibility
A qualified EMC laboratory determines applicable emissions and immunity standards from the product category and intended markets. IEC's EMC framework includes emission limits, measurement methods, immunity methods, and test levels. No pass claim is made until formal reports exist.

### E. Thermal and environmental validation
Qualified specialists assess thermal safety, operating envelope, component limits, environmental conditions, and failure responses using approved laboratory procedures. This charter intentionally does not specify physical test setups or operating procedures.

### F. Firmware and cyber resilience
Use NIST SP 800-193's protection, detection, and recovery principles as the security design baseline:
- Authenticate firmware and configuration updates.
- Protect trust anchors and critical configuration.
- Detect unauthorized firmware or data changes.
- Recover to a known-good state with authorization and auditability.
- Verify rollback and recovery outcomes independently.

### G. DNA Walker-inspired security integration
Retain the five conceptual stages: attachment, foothold recognition, strand displacement, release, and reattachment. The software mapping is a defensive state machine, not biological DNA and not a cryptographic primitive. DNA reaction probabilities must never authorize a security decision. Deterministic cryptographic verification and explicit policy gates remain mandatory.

## 4. Required evidence package
No "validated", "certified", "safe", "more efficient", or "production-ready" claim may be made without:
- Controlled requirements and revision history.
- Test protocol approved by qualified personnel.
- Instrument calibration and measurement uncertainty.
- Raw, timestamped test records and analysis scripts.
- Independent functional and performance results.
- Applicable product-safety and EMC reports.
- Firmware threat model and security test report.
- Defect, corrective-action, and retest records.
- Signed final engineering review and explicit scope of certification.

## 5. Acceptance logic
A release candidate remains research-only until every applicable workstream has documented evidence and unresolved safety-critical findings are closed. Missing evidence is "not evaluated", not "passed". A software simulation cannot establish physical ASIC performance, electrical safety, thermal safety, or regulatory conformity.

## 6. Primary public references
- Bitcoin Developer Guide — Mining: https://developer.bitcoin.org/devguide/mining.html
- Bitcoin Developer Reference — Block Chain: https://developer.bitcoin.org/reference/block_chain.html
- NIST SP 800-193 — Platform Firmware Resiliency Guidelines: https://csrc.nist.gov/pubs/sp/800/193/final
- IEC — Electromagnetic Compatibility: https://www.iec.ch/emc
- UL Standards & Engagement — UL 62368-1: https://www.shopulstandards.com/ProductDetail.aspx?UniqueKey=48739
- UL Solutions — IEC 62368-1 testing and certification: https://www.ul.com/offerings/62368-1-hazard-based-safety-standard

## 7. Current conclusion
This charter establishes what evidence a professional program must collect. It does not assert that LUMEN has designed a new ASIC, demonstrated higher hashrate, improved J/TH, achieved self-sufficiency, or passed any physical safety or compliance test.
