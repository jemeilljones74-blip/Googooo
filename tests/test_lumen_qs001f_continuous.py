import unittest
from tools.lumen_qs001f_continuous import ContinuousEventProcessor

def event(t, seq=None, event_id=None):
    row = {"time_s": t, "wavelength_nm": 520.0, "x_px": 1.0, "y_px": 2.0}
    if seq is not None: row["sequence"] = seq
    if event_id is not None: row["event_id"] = event_id
    return row

class ContinuousProcessorTests(unittest.TestCase):
    def test_ingests_batches_and_tracks_sequence_gaps(self):
        p = ContinuousEventProcessor()
        result = p.ingest([event(1, 1), event(2, 3)])
        self.assertEqual(result["accepted"], 2)
        self.assertEqual(result["sequence_gaps"], [{"expected": 2, "received": 3}])

    def test_duplicate_event_ids_are_ignored(self):
        p = ContinuousEventProcessor()
        e = event(1, 1, "abc")
        p.ingest([e])
        result = p.ingest([e])
        self.assertEqual(result["duplicates"], 1)
        self.assertEqual(p.snapshot()["buffer_size"], 1)

    def test_bounded_buffer_and_backpressure(self):
        p = ContinuousEventProcessor(max_buffer_events=2)
        result = p.ingest([event(1), event(2), event(3)])
        self.assertEqual(result["buffer_size"], 2)
        self.assertTrue(result["backpressure"])

    def test_out_of_order_is_reported(self):
        p = ContinuousEventProcessor()
        result = p.ingest([event(2), event(1)])
        self.assertEqual(result["out_of_order_events"], 1)

    def test_checkpoint_resume(self):
        p = ContinuousEventProcessor()
        p.ingest([event(1, 1, "a"), event(2, 2, "b")])
        checkpoint = p.mark_interrupted()
        q = ContinuousEventProcessor()
        q.resume(checkpoint)
        self.assertFalse(q.snapshot()["interrupted"])
        self.assertEqual(q.snapshot()["buffer_size"], 2)

    def test_visualization_updates_from_buffer(self):
        p = ContinuousEventProcessor()
        p.ingest([event(1), event(1), event(2)])
        view = p.visualization_update()
        self.assertEqual(view["event_count"], 3)
        self.assertEqual(sum(x["count"] for x in view["spectrum"]), 3)

    def test_invalid_sequence_rejected(self):
        p = ContinuousEventProcessor()
        with self.assertRaises(ValueError):
            p.ingest([event(1, -1)])

    def test_empty_visualization(self):
        self.assertEqual(ContinuousEventProcessor().visualization_update()["event_count"], 0)

if __name__ == "__main__":
    unittest.main()
