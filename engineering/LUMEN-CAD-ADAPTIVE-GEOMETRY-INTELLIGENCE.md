# LUMEN CAD Adaptive Geometry Intelligence

## Purpose
The adaptive reconstruction planner selects the strongest evidence-backed path
available for each project. It avoids treating a visually plausible mesh as
measured engineering geometry.

## Workflow selection
1. Registered 3D scan: compare the scan to CAD and independent measurement records.
2. Three or more overlapping photographs: use multi-view reconstruction; establish
   metric scale separately and review occluded surfaces.
3. One photograph with a measured reference: calibrate a planar profile only.
4. One uncalibrated photograph: permit visual inference and preview only.

## Evidence gates
Every result carries required inputs, validation gates, scale status, hidden
geometry status, and an export policy. Manufacturing release remains blocked
until independent engineering sign-off. User-provided dimensions are explicitly
not treated as independently verified instrument measurements.

## Existing modules reused
- `geometry_validation.py`: contour hierarchy, profile checks and planar homography.
- `multireference_calibration.py`: consistency checks across scale references.
- `calibration_uncertainty.py`: uncertainty propagation and tolerance guard bands.
- `multiview.py`: COLMAP sparse/dense reconstruction.
- `metrology_verification.py`: independent measurement comparison.
- `single_image.py`: optional learned single-view visual reconstruction.

## New decision layer
`lumencad.reconstruction_planner.plan_reconstruction` selects the route from
available evidence and returns a machine-readable plan. It does not fabricate
dimensions, infer invisible features as facts, or authorize manufacturing.
