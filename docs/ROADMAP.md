# LUMEN CAD roadmap

## Milestone 0.1 — image outline to editable profile
- [x] Raster image ingestion through OpenCV
- [x] Visible edge and contour extraction
- [x] SVG profile output
- [x] OpenSCAD linear-extrusion output
- [x] Optional one-length pixel calibration
- [x] Source hash and assumptions manifest

## Milestone 0.2 — operator review and robust contours
- [ ] Preview image with detected contours overlaid
- [ ] Foreground/background selection and threshold controls
- [ ] Select, remove, and join contours
- [ ] Explicit outer-loop/hole classification review
- [ ] Unit and scale confirmation in the UI

## Milestone 0.3 — multi-view reconstruction
- [ ] Multi-image project intake with view labels
- [ ] Camera calibration and image feature matching
- [ ] Sparse/dense reconstruction using a photogrammetry backend
- [ ] Point-cloud and mesh inspection
- [ ] Confidence and coverage visualization

## Milestone 0.4 — editable CAD conversion
- [ ] Feature primitives and parametric constraints
- [ ] Cross-section and profile editing
- [ ] Mesh cleanup and watertightness diagnostics
- [ ] STEP export through a suitable CAD kernel
- [ ] Source-to-feature provenance map

## Verification gates
1. Unit tests for image read, empty contour handling, calibration validation, and deterministic manifest fields.
2. Golden-image tests for outline count and profile bounds.
3. OpenSCAD command-line render test where OpenSCAD is installed.
4. Independent visual review of each source image and generated profile.
5. Dimensional verification against a known reference before claiming scale accuracy.
6. Manufacturing review remains separate from successful file generation.

## Current limitation
A single image can support a traced 2D profile. It cannot uniquely determine a general object's complete 3D shape. Multi-view images, camera calibration, known dimensions, or additional measurements are required for stronger reconstruction.


## LUMEN BUILD INTELLIGENCE — BUILD-SCAN 1.0

The construction-technology workstream is defined in:
- `docs/BUILD_INTELLIGENCE_SPEC.md`
- `docs/BUILD_SCAN_DATA_CONTRACT.json`
- `docs/BUILD_SCAN_VERIFICATION_MATRIX.md`

First demonstrator: one controlled room or building section. Required sequence: source capture and provenance → metric calibration → coordinate registration → measured geometry → reference comparison → deviation report and human review.

**Release gates:** no metric dimensions without documented calibration; no comparison without validated registration; no conformance claim without a project-supplied tolerance and qualified reviewer; hidden/occluded conditions remain unknown. The first milestone is a controlled, independently measured demonstration—not autonomous building inspection or code compliance.

