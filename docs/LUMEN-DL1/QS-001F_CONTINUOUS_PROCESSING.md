# LUMEN QS-001F.5 — Continuous Event Processing

**Program owner / originator:** Jemeill Llamar Jones  
**Status:** Software implementation and tests committed; execution status pending.  
**Branch:** research/lumen-qs-001f-photon-signature-imaging

## Purpose
Process already-acquired detector event batches continuously at the software boundary, with bounded memory, duplicate detection, sequence-gap and timestamp-order monitoring, interruption checkpoints, and incremental visualization summaries.

## Implemented
- Bounded in-memory event buffer with explicit overflow/backpressure report.
- Duplicate filtering using event_id, then sequence, then a deterministic event-field fingerprint.
- Sequence-gap detection and out-of-order timestamp reporting.
- Checkpoint snapshot and resume for retained buffer and monitoring state.
- Incremental temporal, spectral, and spatial summaries.
- Input validation through the QS-001F.4 event schema.

## API
```python
from tools.lumen_qs001f_continuous import ContinuousEventProcessor

processor = ContinuousEventProcessor(max_buffer_events=10000)
status = processor.ingest(event_batch)
view = processor.visualization_update()
checkpoint = processor.mark_interrupted()
# After restart:
processor.resume(checkpoint)
```

## Operational boundaries
This module consumes supplied batches; it is not a detector driver or network stream client. The buffer is in-memory. A production deployment should persist checkpoints atomically, use durable event IDs, define a vendor-specific ordering policy, and test recovery across process and machine failure. Overflow discards the oldest retained buffered events and is explicitly reported; it does not backpressure a physical detector. Resume restores only the supplied checkpoint contents and counters, not an external acquisition device state.

## Tests
Tests cover sequence gaps, duplicate IDs, bounded buffer behavior, out-of-order timestamps, checkpoint/resume, visualization summaries, invalid sequence values, and empty visualization output. Passing status is not claimed until a workflow result is observed.
