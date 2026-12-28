# LUMEN CAD Geometry Intelligence — metrology verification

## Existing reconstruction capabilities
The repository already includes planar homography calibration, multi-reference scale estimation, and a COLMAP structure-from-motion / multi-view-stereo workflow that can produce sparse models, dense point clouds, and optional Poisson meshes. These outputs retain arbitrary scale unless constrained by a measured reference and are not automatically manufacturing-ready.

## Independent metrology comparison
`lumencad.metrology_verification.evaluate_independent_measurements` compares CAD nominal dimensions with externally supplied measured dimensions. Each record includes:
- CAD feature identifier and measurement identifier
- measured dimension and expanded uncertainty, in mm
- tolerance, in mm
- instrument identifier and calibration-certificate identifier
- calibration due date, measurement date, and traceability reference
- user-attested instrument calibration status

The guard-band decision is:
`abs(measured - nominal) + expanded_uncertainty <= tolerance`.

## Evidence and decision boundaries
- Instrument/certificate identity is not authenticated by this software.
- Calibration status is user-attested and documentary review remains necessary.
- An expired calibration or non-valid attestation requires evidence review.
- Passing results are labelled PASS_FOR_REVIEW, never manufacturing release.
- This module does not claim that an unobserved internal feature has been measured.


## Independent dimensional inspection and scan deviation

The application includes a separate independent-measurement review workflow. It compares CAD nominal feature dimensions with externally supplied measurement records using the guard-band rule implemented in `metrology_verification.py`. Measurement records include instrument and calibration identifiers, measurement date, calibration due date, uncertainty, tolerance, and traceability reference. The application stores the report and optional reconstructed scan evidence in the private project workspace.

The optional CAD-to-scan deviation workflow uses Open3D to calculate closest-triangle-surface distances from scan points to a supplied reference CAD mesh. It exports a deviation-colored PLY and a JSON summary (mean, RMS, 95th percentile, maximum, and count outside the entered deviation limit). The scan and CAD mesh must already share a registered coordinate frame and declared coordinate units. The workflow does not automatically align scans, authenticate calibration certificates, certify the scan scale, recover occluded surfaces, or authorize manufacturing release.

