"""QS-001F.5 bounded continuous event-batch processor.

Processes already-acquired batches. This is not a live detector driver.
"""
from __future__ import annotations
import hashlib
import json
from collections import deque
from typing import Any, Iterable, Mapping
from tools.lumen_qs001f_instrument import validate_events


class ContinuousEventProcessor:
    def __init__(self, *, max_buffer_events: int = 10000, deduplicate: bool = True):
        if isinstance(max_buffer_events, bool) or not isinstance(max_buffer_events, int) or max_buffer_events < 1:
            raise ValueError("max_buffer_events must be a positive integer")
        self.max_buffer_events = max_buffer_events
        self.deduplicate = deduplicate
        self._buffer = deque()
        self._seen = set()
        self._last_sequence = None
        self._last_timestamp = None
        self._batch_index = 0
        self._accepted = 0
        self._duplicates = 0
        self._sequence_gaps = []
        self._out_of_order = 0
        self._interrupted = False

    @staticmethod
    def _fingerprint(event: Mapping[str, Any]) -> str:
        if event.get("event_id") is not None:
            identity = {"event_id": event["event_id"]}
        elif event.get("sequence") is not None:
            identity = {"sequence": event["sequence"]}
        else:
            identity = {k: event.get(k) for k in ("time_s", "wavelength_nm", "x_px", "y_px", "channel")}
        raw = json.dumps(identity, sort_keys=True, separators=(",", ":"), default=str)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def ingest(self, batch: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
        events = validate_events(batch)
        accepted_now = []
        duplicates_now = 0
        gaps_now = []
        out_of_order_now = 0
        # Validate sequence values before mutating processor state.
        for event in events:
            seq = event.get("sequence")
            if seq is not None and (isinstance(seq, bool) or not isinstance(seq, int) or seq < 0):
                raise ValueError("sequence must be a non-negative integer")
        for event in events:
            fingerprint = self._fingerprint(event)
            if self.deduplicate and fingerprint in self._seen:
                duplicates_now += 1
                continue
            seq = event.get("sequence")
            if seq is not None:
                if self._last_sequence is not None and seq > self._last_sequence + 1:
                    gap = {"expected": self._last_sequence + 1, "received": seq}
                    gaps_now.append(gap)
                    self._sequence_gaps.append(gap)
                if self._last_sequence is None or seq > self._last_sequence:
                    self._last_sequence = seq
            t = float(event["time_s"])
            if self._last_timestamp is not None and t < self._last_timestamp:
                out_of_order_now += 1
                self._out_of_order += 1
            self._last_timestamp = t if self._last_timestamp is None else max(self._last_timestamp, t)
            if self.deduplicate:
                self._seen.add(fingerprint)
            accepted_now.append(dict(event))
            self._accepted += 1

        self._duplicates += duplicates_now
        overflow = max(0, len(self._buffer) + len(accepted_now) - self.max_buffer_events)
        drop_existing = min(overflow, len(self._buffer))
        for _ in range(drop_existing):
            self._buffer.popleft()
        drop_incoming = overflow - drop_existing
        if drop_incoming:
            accepted_now = accepted_now[drop_incoming:]
        for event in accepted_now:
            self._buffer.append(event)
        self._batch_index += 1
        return {
            "batch_index": self._batch_index - 1,
            "received": len(events),
            "accepted": len(accepted_now),
            "duplicates": duplicates_now,
            "sequence_gaps": gaps_now,
            "out_of_order_events": out_of_order_now,
            "buffer_size": len(self._buffer),
            "buffer_overflow_events": overflow,
            "backpressure": overflow > 0,
        }

    def snapshot(self) -> dict[str, Any]:
        return {
            "events": list(self._buffer),
            "buffer_size": len(self._buffer),
            "capacity": self.max_buffer_events,
            "accepted_total": self._accepted,
            "duplicates_total": self._duplicates,
            "sequence_gaps": list(self._sequence_gaps),
            "out_of_order_total": self._out_of_order,
            "last_sequence": self._last_sequence,
            "last_timestamp_s": self._last_timestamp,
            "interrupted": self._interrupted,
        }

    def mark_interrupted(self) -> dict[str, Any]:
        self._interrupted = True
        return self.snapshot()

    def resume(self, checkpoint: Mapping[str, Any]) -> None:
        if not isinstance(checkpoint, Mapping):
            raise ValueError("checkpoint must be a mapping")
        events = checkpoint.get("events", [])
        if not isinstance(events, list):
            raise ValueError("checkpoint events must be a list")
        normalized = validate_events(events) if events else []
        if len(normalized) > self.max_buffer_events:
            raise ValueError("checkpoint exceeds configured buffer capacity")
        # Restore retained event state and counters; seen IDs are reconstructed from retained events.
        self._buffer = deque(normalized)
        self._seen = {self._fingerprint(e) for e in normalized}
        self._accepted = int(checkpoint.get("accepted_total", len(normalized)))
        self._duplicates = int(checkpoint.get("duplicates_total", 0))
        self._sequence_gaps = list(checkpoint.get("sequence_gaps", []))
        self._out_of_order = int(checkpoint.get("out_of_order_total", 0))
        self._last_sequence = checkpoint.get("last_sequence")
        self._last_timestamp = checkpoint.get("last_timestamp_s")
        self._interrupted = False

    def visualization_update(self) -> dict[str, Any]:
        events = list(self._buffer)
        if not events:
            return {"event_count": 0, "temporal_trace": [], "spectrum": [], "spatial_map": []}
        time_counts, spectral_counts, spatial_counts = {}, {}, {}
        for e in events:
            t = float(e["time_s"])
            w = float(e["wavelength_nm"])
            xy = (float(e["x_px"]), float(e["y_px"]))
            time_counts[t] = time_counts.get(t, 0) + 1
            spectral_counts[w] = spectral_counts.get(w, 0) + 1
            spatial_counts[xy] = spatial_counts.get(xy, 0) + 1
        return {
            "event_count": len(events),
            "temporal_trace": [{"time_s": k, "count": time_counts[k]} for k in sorted(time_counts)],
            "spectrum": [{"wavelength_nm": k, "count": spectral_counts[k]} for k in sorted(spectral_counts)],
            "spatial_map": [{"x_px": k[0], "y_px": k[1], "count": spatial_counts[k]} for k in sorted(spatial_counts)],
            "source": "bounded in-memory event buffer",
        }
