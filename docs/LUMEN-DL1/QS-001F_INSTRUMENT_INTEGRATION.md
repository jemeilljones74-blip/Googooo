# LUMEN QS-001F.4 — Instrument Integration

**Program owner / originator:** Jemeill Llamar Jones  
**Status:** Software layer committed; automated test result not yet verified.  
**Branch:** research/lumen-qs-001f-photon-signature-imaging

## Purpose

Provide a vendor-neutral boundary between detector-exported event data and QS-001F analysis. This increment imports existing files and processes already-acquired event batches. It does not operate a detector, install vendor SDKs, or claim live hardware acquisition.

## Event schema

Required numeric fields:

- time_s — source-clock timestamp in seconds
- wavelength_nm — raw detector wavelength value in nanometers
- x_px, y_px — detector/image coordinates in pixels

Optional fields such as channel, event_id, sequence, and quality flags are retained as supplied. No physical distance is inferred from pixel coordinates.

## Implemented interfaces

- load_events: CSV, JSON array/object with an events array, and JSONL ingestion.
- validate_events: required-field, type, finite-value, and range validation.
- synchronize_timestamps: applies an explicitly supplied affine clock mapping, t_mapped = t_raw × scale + offset. Without an offset, status is explicitly unsynchronized.
- calibrate_wavelengths: applies ascending-power polynomial coefficients over a declared raw wavelength range and screens monotonicity.
- subtract_background: exposure-normalized subtraction requiring confirmation that acquisition settings match. Raw counts and signed corrected rate are retained.
- correct_nonparalyzable_dead_time: optional nonparalyzable detector model, requiring a declared dead time and rejecting the saturation region.
- EventBatchAdapter: normalizes already-acquired batches for downstream processing.

## Correction order and provenance

Retain original detector exports. Preserve raw timestamps and wavelengths when transformations are applied. Record the supplied clock mapping and wavelength polynomial alongside derived values. Background and dead-time correction are separate operations; do not apply either unless the acquisition configuration and detector model justify it. Do not silently clip negative background-subtracted values.

## Scientific boundaries

Clock synchronization accuracy depends on real synchronization markers and measured drift. Wavelength accuracy depends on traceable line standards and a valid instrument-specific calibration. Background subtraction assumes matched acquisition settings and independent counting statistics for its approximate uncertainty. Dead-time correction assumes a nonparalyzable detector; confirm this model and dead-time constant with the instrument documentation and experiment.

No detector hardware has been connected. No vendor-specific file dialect, continuous device stream, detector efficiency, pile-up, spectral response, or absolute sample concentration is certified by this module. A downstream concentration estimate still requires a validated, matrix-appropriate calibration and uncertainty budget.

## Tests

The test module covers CSV/JSON/JSONL import, schema validation, explicit and absent clock synchronization, wavelength calibration and nonmonotonic rejection, background subtraction, dead-time correction, saturation rejection, and event batch normalization. Passing status is not claimed until the repository workflow returns a successful run.
