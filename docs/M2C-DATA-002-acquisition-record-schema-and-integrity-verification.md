# M2C-DATA-002 — Acquisition Record Schema and Integrity Verification Specification

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING ENGINEERING REVIEW  
**Originator, inventor and project owner:** Jemeill Llamar Jones  
**Parent:** M2C-DATA-001 Rev 0.1; M2C-MET-002 Rev 0.1; M2C-CFG-001 Rev 0.1; M2C-VV-001 Rev 0.1  
**Date:** 30 December 2026

## 1. Purpose

Define a technology-neutral acquisition record structure, immutable evidence manifest, and integrity-verification workflow for M2-C. The schema is intended to make each run traceable from approved configuration and procedure through raw observations, derived results, uncertainty evaluation and review disposition.

## 2. Record hierarchy

Each acquisition shall use the following logical hierarchy:

- **Project:** LUMEN M2-C program identity and governing baseline.
- **Configuration:** machine, subsystem, hardware, firmware, software and fixture revisions.
- **Procedure:** approved test/measurement procedure and acceptance-rule revisions.
- **Run:** unique execution event with operator, timestamps and environment.
- **Article:** sample, substrate, carrier, target and reference artifact identities.
- **Instrument:** instrument/channel identity and calibration record.
- **Evidence object:** raw image, sensor output, event log, environmental record or derived file.
- **Analysis:** processing tool/version, parameters, input evidence references and output evidence.
- **Review:** deviations, independent reviewer, disposition and approval record.

Identifiers shall be unique within the project namespace and shall never be recycled.

## 3. Canonical run manifest

Every run shall have a machine-readable manifest containing at least:

| Field | Type / rule | Required |
|---|---|---|
| schema_version | Versioned schema identifier | Yes |
| project_id | Controlled project identifier | Yes |
| run_id | Unique immutable run identifier | Yes |
| configuration_id | Approved configuration revision | Yes |
| procedure_id / revision | Approved procedure and revision | Yes |
| requirements_baseline | Applicable requirements revision | Yes |
| started_at / ended_at | ISO 8601 timestamps with UTC offset | Yes |
| timebase_id | Synchronized clock/timebase reference | Yes |
| operator_id | Authorized operator identity | Yes |
| article_ids | Sample, substrate, carrier, target and reference IDs | Yes |
| instrument_ids | Instrument/channel references | Yes |
| calibration_refs | Applicable calibration records and validity | Yes |
| environment_ref | Environmental record or explicit not-applicable rationale | Yes |
| evidence_objects | List of evidence metadata records | Yes |
| analysis_refs | Processing runs and output references | When derived results exist |
| deviation_refs | Linked deviations; empty list if none | Yes |
| disposition | Pending, accepted, rejected, invalidated or indeterminate | Yes |
| reviewer_ref | Independent reviewer and review record | Before acceptance |

## 4. Evidence object metadata

Each evidence object shall include:
- evidence_id and parent_run_id;
- evidence_type and description;
- original filename and media type;
- byte size and cryptographic digest algorithm/value;
- capture timestamp and source instrument/channel;
- units, coordinate frame and calibration reference when applicable;
- raw/derived classification;
- parent evidence IDs for derived artifacts;
- storage URI and access classification;
- ingestion status and integrity-check result.

A derived artifact must identify every source evidence object and the exact processing version and parameter set used. Native raw data must not be edited in place.

## 5. Acquisition and integrity workflow

1. Allocate the run identifier and validate the approved configuration/procedure references.
2. Confirm required articles, instruments and calibration records are present and valid.
3. Start synchronized acquisition and record the timebase identity and clock-health status.
4. Capture native outputs and create evidence metadata at ingestion.
5. Compute cryptographic digests and verify file size/readability.
6. Validate mandatory metadata, units, timestamps, identifiers and sequence ordering.
7. Detect missing channels, duplicate IDs, gaps, out-of-order events and incomplete writes.
8. Seal the raw evidence set as read-only and preserve an auditable manifest revision.
9. Run controlled analysis only against identified raw evidence and versioned processing settings.
10. Generate derived outputs with parent links, digest records and processing provenance.
11. Execute backup and restoration verification under the approved recovery procedure.
12. Route the package for independent review; only the authorized reviewer may change the final disposition.

## 6. Integrity and exception handling

- Hash verification establishes file integrity relative to the recorded digest; it does not establish measurement accuracy or source authenticity.
- A failed digest, unreadable file, missing required channel or broken lineage places the affected run in **INVALIDATED / INVESTIGATION** pending disposition.
- Missing optional metadata requires a documented not-applicable reason; missing required metadata blocks acceptance.
- Clock drift beyond an approved limit invalidates timing-dependent results until resolved.
- Corrections create a new manifest revision referencing the prior revision and explaining the change.
- No raw evidence, failed run or excluded observation may be silently deleted.
- Backup success is not established until a restoration test verifies content, metadata and hashes.

## 7. Verification matrix

| ID | Verification | Acceptance evidence |
|---|---|---|
| DATA-002-V01 | Schema validation | Valid and intentionally invalid fixtures produce expected results |
| DATA-002-V02 | Unique identity enforcement | Duplicate run/evidence IDs are rejected |
| DATA-002-V03 | Required metadata enforcement | Missing required fields block run acceptance |
| DATA-002-V04 | Digest generation and verification | Known test files verify; altered files are detected |
| DATA-002-V05 | Parent-child lineage | Every derivative resolves to source evidence and processing revision |
| DATA-002-V06 | Time ordering and synchronization | Injected ordering/drift faults are detected against approved limits |
| DATA-002-V07 | Immutable raw evidence | Correction workflow preserves original bytes and history |
| DATA-002-V08 | Failure recovery | Interrupted writes are detected and incomplete runs quarantined |
| DATA-002-V09 | Backup/restore | Restored evidence and manifests pass digest and completeness checks |
| DATA-002-V10 | Export reproducibility | A second authorized environment reproduces declared derived outputs within approved numerical tolerances |

## 8. Inputs intentionally left for controlled allocation

The following must be allocated from the approved use case and selected implementation, not guessed in this document: sampling rates, channel counts, maximum data volume, retention period, timestamp precision and drift limit, network/protocol selection, file formats, cryptographic algorithm policy, access roles, backup objectives, recovery time/point objectives and cybersecurity controls.

## 9. Interfaces

This specification interfaces with M2C-MET-002 for measurement metadata and uncertainty; M2C-IMG-001 for native image capture; M2C-CTRL-001 for event/state records; M2C-CFG-001 for configuration identity; M2C-SAF-001 for safety-event context; M2C-VV-001 for verification traceability; and the project archive for controlled retention.

## 10. Status

**DRAFT / PENDING ENGINEERING REVIEW.** This specification defines records and verification logic. It does not claim an implemented acquisition system, selected hardware/software, passed integrity tests, verified storage capacity, or cybersecurity certification.

## 11. Revision history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 30 Dec 2026 | Initial acquisition schema and integrity verification specification derived from M2C-DATA-001. |

**Attribution:** Jemeill Llamar Jones — originator, inventor and project owner. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
