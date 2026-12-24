# LUMEN-SONAR 1.0 — Acoustic Processing Specification

**Status:** Initial software prototype; no hardware driver or validated NDT procedure is included.

## Purpose

Add an evidence-preserving acoustic signal path to LUMEN BUILD INTELLIGENCE. The first implementation screens a recorded one-dimensional NumPy A-scan for a candidate amplitude-threshold crossing and computes a conditional pulse-echo depth estimate.

## Governing equation

For a valid pulse-echo path:

\[
d = \frac{c(t_{arrival}-t_{delay})}{2}
\]

where sound velocity and timing delay must come from a documented calibration for the inspected material and probe setup. The factor of two assumes the pulse travels to a reflector and returns along the same path.

For independent velocity and timing uncertainties, first-order propagation is:

\[
u_d = \frac{1}{2}\sqrt{(t_c u_c)^2 + (c u_t)^2}
\]

where \(t_c\) is corrected round-trip time, \(u_c\) is sound-velocity uncertainty, and \(u_t\) is arrival-time uncertainty.

## Current implementation

- Input: recorded one-dimensional `.npy` waveform.
- Signal screening: first absolute-amplitude threshold crossing after optional blanking.
- Required calibration inputs: sample rate and material sound velocity.
- Optional timing correction: coupling delay.
- Output: candidate echo sample, corrected travel time, conditional depth, uncertainty from supplied uncertainty inputs, source SHA-256, and limitations.
- CLI command: `--analyze-sonar`.

Example:

```bash
python -m lumencad.cli room.jpg --out-dir output \
  --analyze-sonar --sonar-waveform recorded_ascan.npy \
  --sonar-sample-rate 25000000 --sonar-velocity 4000
```

The values above are illustrative command parameters, not recommended instrument settings or a validated material velocity. Sonar-only mode does not require an image input; combine it with an image path only when intentionally running both workflows.


## Multi-position C-scan mapping

The prototype also supports a coordinate-tagged map assembled from multiple A-scans. Create a JSON manifest alongside the waveform files:

```json
{
  "coordinate_units": "mm",
  "scans": [
    {"file": "scan_001.npy", "x": 0.0, "y": 0.0},
    {"file": "scan_002.npy", "x": 10.0, "y": 0.0},
    {"file": "scan_003.npy", "x": 20.0, "y": 0.0}
  ]
}
```

Run without an image input:

```bash
python -m lumencad.cli --out-dir output \
  --build-cscan --sonar-scan-manifest scans.json \
  --sonar-sample-rate 25000000 --sonar-velocity 4000
```

Outputs are `sonar_c_scan/c_scan_points.csv` and `sonar_c_scan/c_scan_report.json`. Each row represents an actual supplied probe coordinate and includes peak amplitude and a candidate depth estimate. No spatial interpolation or image rendering is performed. All waveforms must have matching sample counts and acquisition windows. The manifest must explicitly declare coordinates in metres or millimetres.

## Critical limitations

1. An amplitude threshold crossing is not a validated echo classifier. Ringing, noise, mode conversion, coupling artifacts, and earlier interfaces can be selected.
2. The calculation assumes a known propagation path and valid material velocity. Concrete and composite building materials can be heterogeneous and anisotropic.
3. The module does not detect, classify, or size cracks or voids.
4. It does not control transducers, acquire hardware data, perform phased-array beamforming, or generate a calibrated tomographic image.
5. It does not infer hidden building conditions from ordinary photographs.
6. It is not a structural assessment, code-compliance tool, or substitute for a qualified NDT procedure and inspector.

## Validation gates before field use

- Verify sample-rate and timing calibration against traceable reference equipment.
- Validate sound velocity on representative material specimens with independently measured path lengths.
- Test known reflectors at multiple depths and orientations.
- Characterize noise, ringing, attenuation, coupling, temperature, and repeatability.
- Compare with an accepted inspection method and qualified interpretation.
- Establish application-specific acceptance criteria and qualified reviewer approval.
- Retain raw A-scans, instrument/probe identifiers, calibration records, setup geometry, processing version, and reviewer decisions.

## Future sensor integrations

Separate adapters may later support ultrasonic phased-array instruments, air-coupled ultrasound, and underwater multibeam sonar. These are different acquisition and interpretation domains; they must not share assumptions about propagation medium, velocity, calibration, or geometry without explicit sensor-specific models.


## C-scan candidate point-cloud export

The measured C-scan points can be exported as a basic 3D point cloud. The scan coordinates form X/Y, and each threshold-derived candidate depth is represented as negative Z. If the C-scan manifest uses millimetres, X/Y are converted to metres; candidate depth is already stored in metres.

Export immediately after building a C-scan:

```bash
python -m lumencad.cli --out-dir output \\
  --build-cscan --sonar-scan-manifest scans.json \\
  --sonar-sample-rate 25000000 --sonar-velocity 4000 \\
  --export-sonar-point-cloud
```

Or export an existing report:

```bash
python -m lumencad.cli --out-dir output \\
  --export-sonar-point-cloud --sonar-cscan-report output/sonar_c_scan/c_scan_report.json
```

Outputs: `sonar_point_cloud/acoustic_candidate_points.ply`, `acoustic_candidate_points.csv`, and `acoustic_point_cloud_report.json`. The PLY retains candidate depth, peak amplitude, and scan index as vertex properties. This is a measured-point export only—not a reconstructed surface, volumetric image, defect boundary, or registered building model. Camera/LiDAR/CAD coordinate registration and geometric reconstruction remain separate tasks.


## Survey-control registration

The optional `--register-correspondences` workflow solves a rigid transform from paired 3D control points using the Kabsch/SVD least-squares method. The transform maps source coordinates into the reference coordinate frame and does not estimate scale. Input must be JSON with an explicit shared `coordinate_units` value and equally sized `source_points` and `reference_points` arrays, each containing XYZ triples. Three non-collinear pairs are the minimum; broader, well-distributed control points are preferred.

The report contains the homogeneous 4x4 transform, determinant check, translation, per-pair residuals, RMS and maximum residual, and source SHA-256. The residuals only describe fit to supplied correspondences. They do not independently validate survey accuracy, acoustic depth calibration, or the quality of point selection. Review control-point provenance and spatial distribution before using the transform for sensor fusion.


## Full-cloud rigid transform

The registration input may include `source_cloud_csv`, a CSV path with numeric `x,y,z` columns. Relative paths are resolved relative to the correspondence JSON. The same Kabsch-derived transform is applied to every point, producing registered CSV and ASCII PLY outputs. The report records point count and input SHA-256. The source cloud and control points must share the same coordinate units and axis convention; this function does not perform unit conversion or estimate scale.


## Registered multi-sensor cloud fusion

The optional cloud-fusion stage concatenates two or more measured XYZ CSV clouds that have already been registered into a common declared coordinate frame. The manifest must declare one coordinate unit and a non-empty coordinate frame identifier. Every source is hashed and point-counted; the CSV output preserves a per-point source label. The PLY output contains the combined XYZ coordinates.

This stage does not solve sensor extrinsics, estimate cross-modal correspondences, synchronize acquisitions, remove outliers, interpolate a surface, or infer unmeasured geometry. A shared frame name is an operator assertion, not proof of alignment. Validate each camera/LiDAR/sonar transform against independent surveyed control points and calibration records before relying on fused geometry.
