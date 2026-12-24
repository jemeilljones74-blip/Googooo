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
