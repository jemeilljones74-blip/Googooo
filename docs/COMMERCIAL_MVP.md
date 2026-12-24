# LUMEN CAD — Commercial MVP Delivery Standard

**Document status:** Productization plan for the first paid customer workflow.  
**Commercial status:** Pricing, demand, and customer conversion are unvalidated.  
**Engineering boundary:** Generated geometry is a draft deliverable until the customer-approved measurements and an appropriately qualified reviewer accept it for the stated use.

## First sellable workflow

Start with a narrowly scoped **image/drawing-to-reviewed-2D-CAD digitization service**. This is the most dependable current path in the application: it extracts visible contours, creates an SVG profile and an editable OpenSCAD extrusion, and records processing provenance. It is not yet a complete parametric reverse-engineering product.

### Target customer problems

- A small manufacturer or repair shop has a paper drawing or clear photograph but no usable vector profile.
- A fabricator needs a traceable draft profile before quoting or preparing a downstream CAD model.
- A product-development team needs repeatable conversion of legacy 2D outlines into editable starting geometry.

## Customer deliverable

For each accepted source asset, deliver one versioned project package containing:

1. The original customer-supplied source file, returned only when the agreed data-handling terms permit it.
2. A contour-review preview showing detected boundaries against the source.
3. An SVG profile that can be opened in common vector/CAD workflows.
4. An OpenSCAD extrusion script with the selected extrusion depth explicitly identified as an input.
5. A provenance manifest containing the source SHA-256, image dimensions, processing settings, output names, and calibration status.
6. A short review note identifying missed/false contours, unresolved scale, perspective concerns, and any customer action required.

STL is an optional downstream export when OpenSCAD is available and the customer requests it. A mesh or extrusion must not be represented as a fully recovered parametric solid.

## Customer workflow

1. **Scope:** identify the object/part, intended downstream use, required file format, and whether the customer needs a visual draft or dimensionally controlled output.
2. **Intake:** obtain permission to process the source and agree on retention/deletion terms before accepting confidential files.
3. **Reference:** record coordinate units and any measured reference. Confirm that a 2D scale reference lies in the same plane as the profile and that perspective distortion is controlled. A note in the multi-view workflow is provenance only; it does not calibrate scale.
4. **Generate:** run the deterministic profile pipeline and produce the package.
5. **Review:** inspect every contour and compare any claimed dimensions against customer-supplied traceable measurements. Record unresolved issues rather than silently correcting them.
6. **Deliver:** provide the versioned package and review note; obtain customer acceptance against the agreed scope.

## Commercial models to test

These are business-model options, not validated prices or revenue forecasts.

- **Per-asset conversion:** quote by source quality, contour complexity, number of views, required outputs, and review effort.
- **Batch digitization:** quote a defined batch with consistent acceptance criteria and a per-asset exception process.
- **Team subscription (later):** only after private persistent project storage, authentication, role-based access, customer separation, backups, and support operations are implemented and tested.
- **Integration/API (later):** only after stable versioned interfaces, workload limits, monitoring, and service-level targets exist.

Do not publish a fixed price until customer interviews and paid pilot results establish willingness to pay and actual delivery cost. Any previously discussed pilot fee remains an unvalidated pricing hypothesis unless confirmed by signed customer work.

## Acceptance criteria for a paid pilot

A pilot is ready to be offered only when the following can be demonstrated on representative, non-confidential test assets:

- Upload validation rejects unsupported formats, invalid signatures, empty files, and over-limit files.
- The source hash in the manifest matches the exact source bytes processed.
- The preview, SVG, OpenSCAD script, and manifest are present in the delivered archive.
- Re-running the same source with the same settings produces materially consistent contour output.
- The operator can identify and record false edges, missed edges, and perspective/occlusion limitations.
- Calibration state is explicit; no unverified pixel scale is presented as a measured physical dimension.
- A customer-facing review note is included, and the package is checked before delivery.
- A deletion/retention procedure is followed for source files and generated work products.

## Product gates before hosted customer accounts

The current Streamlit workspace is a development interface, not a multi-customer SaaS platform. Before accepting confidential customer projects in a hosted environment, implement and verify:

- Private repository and deployment configuration; the current GitHub repository is public.
- Identity provider integration with MFA and server-side role enforcement.
- Tenant isolation and authorization checks on every project/file operation.
- Private encrypted object storage and database storage, with managed key rotation.
- Malware scanning and content-type validation for all uploads.
- Rate limits, quotas, abuse monitoring, and safe job execution isolation.
- External append-only audit retention, alerting, tested backup/restore, and incident response.
- Terms of service, privacy/data-retention terms, customer consent, and an operational support process.

## Roadmap from service to software product

1. **Pilot service:** reliable single-image 2D profile package with human review.
2. **Repeatable project workspace:** persistent project records, revisions, job status, package history, and customer export.
3. **Measured scan workflow:** controlled multi-view and point-cloud intake with explicit coordinate frames, scale calibration, and deviation reports.
4. **Parametric CAD:** feature recognition and editable sketches/features with round-trip tests in target CAD systems.
5. **Team product:** tenant isolation, access controls, billing, support, monitoring, and documented service levels.

Revenue should begin with a service whose output can be inspected and accepted—not by selling unverified geometry as manufacturing-ready software.
