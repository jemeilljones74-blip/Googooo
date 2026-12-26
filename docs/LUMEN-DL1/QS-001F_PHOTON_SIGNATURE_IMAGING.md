# LUMEN QS-001F — Photon Signature & Microprocess Imaging

**Program owner / originator:** Jemeill Llamar Jones  
**Status:** Software foundation committed; automated test execution not yet observed.  
**Branch:** `research/lumen-qs-001f-photon-signature-imaging`  
**Parent research layer:** `research/lumen-dl1-q1-quantum-layer`

## Purpose

QS-001F is the software-side measurement and analysis layer for timestamped photon detector events. It organizes detector events into time, wavelength, and spatial distributions and retains their joint signature. It is an extension of the existing LUMEN optical/quantum measurement research, not a duplicate standalone photon research program.

## Implemented in v0.1

Module: `tools/lumen_qs001f_photon_signature.py`

Input event schema:

| Field | Meaning | Unit |
|---|---|---|
| `time_s` | detector event time | seconds |
| `wavelength_nm` | reported photon wavelength | nanometres |
| `x_px` | detector/image horizontal coordinate | pixels |
| `y_px` | detector/image vertical coordinate | pixels |

The analyzer produces:
- acquisition start/end/duration and bin settings;
- mean detected wavelength;
- time histogram;
- wavelength histogram;
- spatial event map;
- joint time–wavelength–x–y signature;
- explicit calibration and measurement-status flags.

The output preserves pixel coordinates and reported wavelength values. Bins are deterministic and use the lower edge as the bin label.

## Run

From the repository root:

```python
from tools.lumen_qs001f_photon_signature import analyze_photon_events

events = [
    {"time_s": 0.001, "wavelength_nm": 520.2, "x_px": 10.2, "y_px": 4.8},
    {"time_s": 0.002, "wavelength_nm": 520.8, "x_px": 10.7, "y_px": 4.1},
]

result = analyze_photon_events(
    events,
    time_bin_s=0.001,
    wavelength_bin_nm=1.0,
    spatial_bin_px=1.0,
)
```

Run tests:

```bash
python -m unittest tests.test_lumen_qs001f_photon_signature -v
```

## Measurement model

The event stream is represented as a discrete event set:

```
E = {(t_i, lambda_i, x_i, y_i)} for i = 1 ... N
```

For bin widths `Δt`, `Δλ`, and `Δx`, the software computes counts in each cell:

```
C(a,b,c,d) = number of events assigned to
             time-bin a, wavelength-bin b,
             x-bin c, and y-bin d.
```

This preserves the joint signature rather than reducing every event to one scalar intensity. The marginal time, spectrum, and spatial maps are derived from the same event set, so their total counts must each equal N.

## Validation boundaries

The software checks input types, finite values, non-negative event times, positive wavelengths, positive bin widths, and event-count conservation across each histogram.

The current increment does **not**:
- acquire photons from a physical detector;
- calibrate a detector or verify calibration certificates;
- correct dark counts, background, detector dead time, or wavelength-dependent efficiency;
- infer concentration, absolute molecule count, or sample quantity;
- identify a chemical species from a spectrum;
- establish a biological or quantum process from a synthetic event stream.

A calibration flag records supplied metadata; it is not independent proof that calibration is correct. Absolute micro-quantity measurement requires a sample-specific, traceable calibration curve, detection-efficiency characterization, blank/background model, uncertainty propagation, and independent validation.

## Integration plan

1. **QS-001F.1 — Event ingestion and signature aggregation:** implemented in v0.1.
2. **QS-001F.2 — Detailed visualization:** render time traces, spectra, spatial maps, and selected joint slices from the event output.
3. **QS-001F.3 — Calibration and uncertainty:** detector response, background, efficiency, calibration curve, confidence intervals, and limits of detection.
4. **QS-001F.4 — Instrument adapters:** documented file formats and validated adapters for selected photon-counting instruments.
5. **QS-001F.5 — DL1 coupling:** pass only traceable optical observables into the DL1-Q1 comparison harness; do not convert photon signatures into molecular coherence or proton-transfer claims without a defined physical model and suitable data.

## Provenance

This is a LUMEN research software component with Jemeill Llamar Jones recorded as program owner and originator. Synthetic fixtures are software tests, not detector measurements or experimental evidence.
