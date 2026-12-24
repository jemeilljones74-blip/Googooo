# LUMEN CAD — Manufacturing qualification evidence dossier

**Purpose:** Screen a part-specific evidence folder for completeness before an independent release-authority review.

This is an evidence-completeness screen. It is not a certification, engineering approval, regulatory approval, or authorization to manufacture. The generated report always sets `manufacturing_release_authorized` to `false`.

## Dossier layout

Keep the manifest and its evidence files together in one controlled folder. Evidence references must be relative paths that resolve inside that folder. Absolute paths and path traversal outside the dossier are rejected.

```text
part-dossier/
  qualification.json
  geometry.stl
  calibration.json
  dimensional-inspection.pdf
  material-certificate.pdf
  process-qualification.pdf
  structural-analysis.pdf
```

## Required manifest structure

The following is a field guide; replace every placeholder with actual part- and revision-specific information and real SHA-256 digests.

```json
{
  "part_number": "PART-001",
  "revision": "A",
  "coordinate_units": "mm",
  "geometry_model": {
    "path": "geometry.stl",
    "sha256": "<64-character SHA-256 of geometry.stl>"
  },
  "calibration": {
    "evidence_file": "calibration.json",
    "sha256": "<64-character SHA-256 of calibration.json>",
    "method": "Traceable calibration method and reference",
    "uncertainty": 0.05,
    "uncertainty_units": "mm"
  },
  "dimensional_inspection": {
    "report_file": "dimensional-inspection.pdf",
    "sha256": "<64-character SHA-256 of dimensional-inspection.pdf>",
    "result": "pass",
    "acceptance_criteria": "Drawing number, revision, and tolerance table"
  },
  "material": {
    "certificate_file": "material-certificate.pdf",
    "sha256": "<64-character SHA-256 of material-certificate.pdf>"
  },
  "manufacturing_process": {
    "qualification_evidence": "process-qualification.pdf",
    "sha256": "<64-character SHA-256 of process-qualification.pdf>",
    "process_specification": "Controlled process specification and revision"
  },
  "structural_validation": {
    "analysis_report": "structural-analysis.pdf",
    "sha256": "<64-character SHA-256 of structural-analysis.pdf>",
    "result": "pass",
    "load_cases": ["LC-001"]
  },
  "independent_engineering_review": {
    "status": "approved",
    "reviewer": "Qualified reviewer identity",
    "approval_reference": "Controlled approval record",
    "scope": "Exact part number, revision, and reviewed requirements"
  }
}
```

## Screening rules

- Required identity fields: `part_number`, `revision`, and `coordinate_units`.
- Supported coordinate units: `mm`, `cm`, `m`, `in`, and `ft`.
- Every evidence file must exist, remain within the dossier directory, and match its declared SHA-256.
- Calibration requires a method, non-negative finite uncertainty, and uncertainty units matching the dossier coordinate units.
- Dimensional inspection and structural validation must explicitly report `pass`; inspection must cite acceptance criteria and structural validation must list load cases.
- Manufacturing process evidence must identify its controlled process specification.
- Independent engineering review must be approved and identify reviewer, approval reference, and scope.
- Duplicate JSON keys are rejected. The manifest is limited to 1 MiB and each evidence file to 250 MiB for this screening path.

## Run the qualification screen

From the repository root:

```bash
lumencad --qualify-manifest /path/to/part-dossier/qualification.json \
  --out-dir /path/to/review-output
```

The report is written to:

```text
review-output/manufacturing_qualification/manufacturing_qualification_report.json
```

A status of `ready_for_independent_release_authority_review` means only that the required fields and evidence references passed this automated screen. It does not establish that the evidence is authentic, technically correct, applicable to the part, or sufficient under the governing code.

## Required human and physical validation

A qualified, authorized reviewer must independently verify the actual evidence, applicable drawings and codes, material traceability, manufacturing process, inspection methods, measurement uncertainty, structural assumptions, and part identity. Physical validation and any regulatory/customer approvals remain separate gates. Missing, occluded, inferred, or uncalibrated geometry must not be represented as measured or accepted.

## Security and custody

The current implementation checks path containment, file existence, size limits, and SHA-256 integrity. It does not provide malware detection, quarantine, sandboxing, digital signatures, trusted timestamping, chain-of-custody attestation, or independently administered immutable evidence retention. Do not treat a locally generated report as a tamper-proof approval record or upload confidential evidence to the public source repository.
