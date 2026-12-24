# LUMEN BUILD INTELLIGENCE — Product and Engineering Specification

**Product owner:** MANSA AURUM LUMEN VENTURES, INC.  
**Software foundation:** LUMEN CAD  
**Status:** Prototype specification — not a validated construction product  
**First demonstrator:** BUILD-SCAN 1.0, one controlled room or building section

## 1. Product objective

Create an evidence-linked workflow that converts site captures and reference design information into a reviewable existing-conditions model, compares observed geometry with the reference, and produces a discrepancy report.

The system must distinguish:
- directly measured values;
- calibrated values derived from measured references;
- algorithmically inferred geometry;
- operator-entered information;
- unknown or occluded conditions.

It must never silently promote inferred geometry to measured fact.

## 2. First demonstrator scope

BUILD-SCAN 1.0 is limited to one controlled room, wall assembly, or small building section. It will:

1. ingest photographs and optional depth/point-cloud/mesh files;
2. record source provenance, capture time, device metadata when available, and operator notes;
3. require a defensible scale reference or metric scanner input before reporting physical dimensions;
4. generate a geometry report with coordinate units and uncertainty status;
5. ingest a reference plan or operator-defined reference dimensions;
6. compare only corresponding, registered geometry;
7. produce a discrepancy list with evidence links and review status;
8. export machine-readable JSON and a human-readable report.

Out of scope for the first demonstrator: autonomous code compliance, structural adequacy judgments, hidden-services detection from photographs, automatic approval of construction work, and manufacturing release.

## 3. Evidence and measurement model

Every value must include:
- value and unit;
- source type: measured, calibrated, inferred, operator-entered, or unknown;
- source artifact identifier and SHA-256 when applicable;
- method and software/model version;
- uncertainty or an explicit not-quantified state;
- timestamp and reviewer status.

A single perspective photograph does not establish absolute scale, camera pose, hidden geometry, or reliable dimensions of surfaces outside its observed plane. Relative monocular depth is not metric depth. Metric claims require a calibrated camera and scale reference, metric depth sensor, surveyed control points, or another documented measurement source.

## 4. Coordinate and registration workflow

Use a documented project coordinate frame. Each capture has its own sensor/camera frame. Registration must record:
- transform source and target frames;
- 4x4 rigid transform;
- registration algorithm;
- control-point or correspondence count;
- residual statistics;
- rejected/outlier count;
- acceptance threshold and reviewer.

Do not compare point clouds or meshes until they share a validated coordinate frame. Do not interpret PCA axes as architectural datums without explicit alignment.

## 5. Comparison logic

For registered surfaces, compute point-to-reference distances and report signed/absolute deviation where direction is meaningful. Report:
- mean absolute deviation;
- root-mean-square deviation;
- 95th percentile absolute deviation;
- maximum deviation with outlier flag;
- evaluated point count and coverage;
- occluded/unobserved regions;
- registration residuals separately from surface deviation.

Thresholds are project-configurable and must be supplied by an authorized design/construction professional. The software must not invent tolerances or claim building-code compliance.

## 6. Outputs

Prototype deliverables:
- capture_manifest.json;
- geometry_measurements.json;
- registration_report.json;
- deviation_report.json;
- issue_register.csv or JSON;
- annotated comparison visualization;
- review_summary.pdf (later milestone);
- source artifact hashes and reproducibility manifest.

## 7. Proposed architecture

- Ingestion: image, depth, point cloud, mesh, plan references.
- Vision adapters: existing segmentation and monocular-depth modules.
- Reconstruction: existing SF3D adapter and Open3D geometry processing.
- Calibration: camera intrinsics, metric scale, control points.
- Registration: rigid alignment and quality metrics.
- Comparison: surface distances and coverage.
- Evidence ledger: immutable source hashes and provenance.
- Reporting: JSON first, visual/PDF reporting after calculations are validated.

Existing LUMEN CAD adapters are optional components. Their current outputs are not assumed to be metrically accurate or mutually registered.

## 8. Acceptance tests for BUILD-SCAN 1.0

A release candidate is accepted only when:
1. a known-dimension test fixture is captured using a documented scale/calibration procedure;
2. measured dimensions are compared with independent reference measurements;
3. errors are reported in stated units and remain within a predeclared test tolerance;
4. registration is tested on known rigid transforms and reports residuals;
5. surface deviation metrics are verified against synthetic ground-truth geometry;
6. occluded regions are marked unknown rather than filled with asserted measurements;
7. repeated runs on the same inputs produce reproducible numeric reports within documented numerical tolerance;
8. every reported measurement traces to source evidence and method version;
9. failure cases (missing scale, invalid units, poor registration, insufficient coverage) fail closed;
10. a qualified construction/design reviewer signs off on interpretation before field use.

## 9. Safety, liability, and professional review

This is a measurement and documentation aid, not a licensed design professional, building inspector, surveyor, structural engineer, or authority having jurisdiction. It must not issue structural safety, code compliance, permit, or occupancy determinations. All design decisions and acceptance criteria remain with appropriately qualified professionals.

## 10. Delivery sequence

A. Evidence manifest and measurement schema.  
B. Metric calibration and coordinate-frame model.  
C. Registration and registration-quality tests.  
D. Surface deviation engine with synthetic ground-truth tests.  
E. Comparison report and issue register.  
F. Controlled-room demonstration with independent measurements.  
G. Only after validation: broader site monitoring, BIM interoperability, material quantity workflows, and prefabrication interfaces.
