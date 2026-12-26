# LUMEN QS-001F.2 — Photon Visualization Data Layer

**Program owner / originator:** Jemeill Llamar Jones  
**Status:** Render-ready visualization schema implemented; test execution pending.  
**Branch:** `research/lumen-qs-001f-photon-signature-imaging`

## Purpose

This increment turns QS-001F event-analysis output into a consistent, renderer-independent dashboard payload. It is deliberately separate from the event analyzer and can feed a future web interface, notebook, or desktop viewer without changing the analysis model.

## Implemented panels

1. **Temporal trace:** detections per time bin.
2. **Spectrum:** detections per reported wavelength bin.
3. **Spatial heatmap:** detector x/y pixel bins and event counts.
4. **Joint signature:** tabular time, wavelength, x/y and count records.

The output includes labels, panel kinds, event-count conservation checks, and measurement annotations. It does not infer physical spatial dimensions from pixels or absolute sample quantity from counts.

## API

```python
from tools.lumen_qs001f_photon_signature import analyze_photon_events
from tools.lumen_qs001f_visualization import build_photon_visualization

analysis = analyze_photon_events(events)
dashboard = build_photon_visualization(analysis)
```

## Validation

The builder checks source identity, required data structures, finite coordinate/bin values, non-negative integer counts, and count conservation for all four panels. Tests cover panel presence, event totals, pixel-scale honesty, and malformed inputs.

## Scope limits

This is a render-ready data contract, not a graphical user interface or detector driver. A future front end must render the supplied series faithfully, preserve source units, show calibration state, and avoid implying physical dimensions or concentration where those are not validated.
