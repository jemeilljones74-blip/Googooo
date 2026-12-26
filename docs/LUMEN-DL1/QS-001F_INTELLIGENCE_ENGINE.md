# LUMEN QS-001F.6 — Photon Intelligence Engine

**Program owner / originator:** Jemeill Llamar Jones  
**Status:** Implementation committed; automated execution status pending.  
**Branch:** research/lumen-qs-001f-photon-signature-imaging

## Purpose
Build comparable photon-event fingerprints and descriptive analytics from the QS-001F event schema. This layer adds temporal, spectral and spatial histograms; event-pair delay statistics; spatial moments; robust anomaly screening; and optional reference-signature similarity.

## Implementation
- Normalized signature vector combines temporal, wavelength, detector-x and detector-y histograms.
- Pair-delay histogram counts unordered event pairs within a configured time window.
- Spatial reconstruction reports detector-pixel centroid and population covariance.
- Anomaly screening uses median/MAD robust scores on temporal and spectral bins.
- Reference comparison uses cosine similarity between same-layout normalized vectors.
- Pair-comparison guard rejects workloads above a configurable safety limit.

## Example
```python
from tools.lumen_qs001f_intelligence import analyze_photon_signatures

result = analyze_photon_signatures(
    event_batch,
    time_bins=32,
    wavelength_bins=32,
    spatial_bins=16,
    correlation_window_s=1e-6,
)
```

## Interpretation boundaries
The pair-delay histogram is a raw count histogram, not a normalized second-order correlation function g2. A physically meaningful g2 analysis requires an explicit acquisition model, exposure/normalization, detector response and dead-time treatment, background and accidental-coincidence estimation, and suitable controls. Photon-event correlations alone do not establish quantum coherence or entanglement. The anomaly flags are screening signals, not causal diagnoses. Spatial moments remain in detector pixel coordinates; they are not a reconstruction of the physical source scene.

Histogram ranges are derived from each batch. For valid cross-run comparison, production use must define fixed calibrated bin edges and preserve calibration metadata. The reference comparison validates vector length but cannot independently verify that two datasets share the same calibration or binning configuration.

## Tests
Run:
```bash
python -m unittest tests.test_lumen_qs001f_intelligence -v
```
The tests cover count conservation, pair-delay counting, spatial moments, identical-reference similarity, workload guard, malformed reference and empty input. Test execution is not claimed until a CI result is observed.
