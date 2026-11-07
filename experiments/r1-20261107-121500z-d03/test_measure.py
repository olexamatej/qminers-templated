import csv
import gzip
import hashlib
import io
import unittest

from analysis import event_timing_diagnostics, hypothetical_callback_delay_summary
from measure import EVENT_COLUMNS, _compact_event_timing, read_train_event_timestamps


def make_events_gzip(timestamps, columns=EVENT_COLUMNS):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for sequence, timestamp_us in enumerate(timestamps):
        row = {column: "" for column in columns}
        row["sequence"] = str(sequence)
        row["timestamp_us"] = str(timestamp_us)
        writer.writerow(row)
    return gzip.compress(output.getvalue().encode("utf-8"), mtime=0)


class D02AdapterTests(unittest.TestCase):
    def parse(self, payload, *, start=8_661, end=20_000, count=3):
        return read_train_event_timestamps(
            payload,
            expected_sha256=hashlib.sha256(payload).hexdigest(),
            start_us=start,
            end_us=end,
            expected_event_count=count,
        )

    def test_synthetic_event_alignment_uses_raw_timestamp_in_source_row_order(self):
        payload = make_events_gzip([8_661, 8_661, 13_862])
        timestamps = self.parse(payload)

        self.assertEqual(timestamps, [8_661, 8_661, 13_862])
        compact = _compact_event_timing(event_timing_diagnostics(timestamps))
        self.assertEqual(compact["event_count"], 3)
        self.assertEqual(compact["interarrival_us"]["count"], 2)
        self.assertEqual(compact["interarrival_us"]["p50"], 2_600.5)
        self.assertEqual(compact["intensity_1s"]["event_count_by_bin"], [3])
        self.assertEqual(compact["sub_latency_bursts"]["event_count"], 2)
        self.assertEqual(compact["long_gaps"]["interarrival_us"]["count"], 1)

    def test_exact_ordered_schema_is_required(self):
        payload = make_events_gzip([8_661, 8_662, 8_663], columns=EVENT_COLUMNS[:-1])
        with self.assertRaisesRegex(ValueError, "schema mismatch"):
            self.parse(payload)

    def test_hash_mismatch_fails_before_decompression(self):
        payload = make_events_gzip([8_661, 8_662, 8_663])
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            read_train_event_timestamps(payload, expected_sha256="0" * 64)

    def test_train_interval_is_start_inclusive_and_end_exclusive(self):
        payload = make_events_gzip([8_661, 8_662, 20_000])
        with self.assertRaisesRegex(ValueError, "outside TRAIN"):
            self.parse(payload)

    def test_decreasing_timestamps_are_rejected_not_sorted(self):
        payload = make_events_gzip([8_662, 8_661, 8_663])
        with self.assertRaisesRegex(ValueError, "order decreases"):
            self.parse(payload)

    def test_exact_event_count_is_checked(self):
        payload = make_events_gzip([8_661, 8_662])
        with self.assertRaisesRegex(ValueError, "event count mismatch"):
            self.parse(payload)


class CallbackScheduleTests(unittest.TestCase):
    def test_theoretical_ready_boundary_and_train_end_censoring(self):
        summary = hypothetical_callback_delay_summary([0, 5_001, 8_000, 13_000])

        self.assertEqual(summary["submission_count"], 4)
        self.assertEqual(summary["callback_observed_within_interval_count"], 3)
        self.assertEqual(summary["right_censored_at_interval_end_count"], 1)
        self.assertEqual(summary["delay_after_ready_us"]["count"], 3)
        self.assertEqual(summary["delay_after_ready_us"]["p50"], 1)
        self.assertEqual(summary["delay_after_ready_us"]["min"], 0)
        self.assertEqual(summary["delay_after_ready_us"]["max"], 2_999)


if __name__ == "__main__":
    unittest.main()
