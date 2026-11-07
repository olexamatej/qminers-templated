import unittest
from itertools import combinations_with_replacement

from analysis import (
    ActivationObservation,
    activation_timing_row,
    activation_timing_summary,
    event_timing_diagnostics,
    interarrival_us,
    is_ready_by_market_event,
)


class EventTimingTests(unittest.TestCase):
    def test_interarrival_preserves_row_order_and_duplicate_timestamps(self):
        self.assertEqual(interarrival_us([10, 10, 25]), (0, 15))

    def test_quantiles_use_linear_interpolation(self):
        result = event_timing_diagnostics([0, 0, 10, 30, 60])
        self.assertEqual(result["interarrival_us"]["count"], 4)
        self.assertEqual(result["interarrival_us"]["p50"], 15)
        self.assertEqual(result["interarrival_us"]["p90"], 27)
        self.assertAlmostEqual(result["interarrival_us"]["p95"], 28.5)

    def test_fixed_one_second_bins_assign_boundary_events_to_next_bin(self):
        result = event_timing_diagnostics([100, 1_000_099, 1_000_100])
        intensity = result["intensity_1s"]
        self.assertEqual(intensity["anchor_us"], 100)
        self.assertEqual([row["event_count"] for row in intensity["bins"]], [2, 1])
        self.assertEqual(sum(row["event_count"] for row in intensity["bins"]), 3)

    def test_bursts_join_only_gaps_strictly_below_five_milliseconds(self):
        result = event_timing_diagnostics([0, 4_999, 9_999, 14_999])
        bursts = result["sub_latency_bursts"]
        self.assertEqual(bursts["count"], 1)
        self.assertEqual(bursts["event_count"], 2)
        self.assertEqual(bursts["duration_us"]["max"], 4_999)
        self.assertEqual(result["long_gaps"]["interarrival_us"]["count"], 2)

    def test_empty_and_single_event_inputs_have_empty_gap_summaries(self):
        empty = event_timing_diagnostics([])
        single = event_timing_diagnostics([42])
        self.assertEqual(empty["event_count"], 0)
        self.assertEqual(empty["intensity_1s"]["bins"], [])
        self.assertIsNone(empty["interarrival_us"]["p50"])
        self.assertEqual(single["event_count"], 1)
        self.assertEqual(single["intensity_1s"]["bins"][0]["event_count"], 1)
        self.assertEqual(single["sub_latency_bursts"]["count"], 0)

    def test_decreasing_timestamps_are_rejected_instead_of_sorted(self):
        with self.assertRaises(ValueError):
            event_timing_diagnostics([10, 9])

    def test_count_and_gap_relationships_on_small_ordered_sequences(self):
        for length in range(5):
            for times in combinations_with_replacement(range(4), length):
                gaps = interarrival_us(times)
                expected_span = times[-1] - times[0] if times else 0
                self.assertEqual(sum(gaps), expected_span)

                intensity = event_timing_diagnostics(times)["intensity_1s"]
                counts = [row["event_count"] for row in intensity["bins"]]
                self.assertEqual(sum(counts), len(times))
                shifted = event_timing_diagnostics(
                    tuple(timestamp + 1_000_000 for timestamp in times)
                )["intensity_1s"]
                self.assertEqual(
                    counts, [row["event_count"] for row in shifted["bins"]]
                )


class ActivationTimingTests(unittest.TestCase):
    def test_event_at_exact_ready_time_is_due_before_market_row(self):
        ready_us = 5_100
        self.assertFalse(is_ready_by_market_event(ready_us, ready_us - 1))
        self.assertTrue(is_ready_by_market_event(ready_us, ready_us))

        row = activation_timing_row(
            submitted_us=100,
            actual_internal_activation_us=ready_us,
            public_callback_us=ready_us,
        )
        self.assertEqual(row["required_ready_us"], ready_us)
        self.assertEqual(row["internal_activation_delta_us"], 0)
        self.assertEqual(row["public_callback_delay_after_activation_us"], 0)

    def test_public_callback_delay_is_separate_from_internal_activation_lag(self):
        summary = activation_timing_summary(
            [
                ActivationObservation(100, 5_100, 9_100),
                ActivationObservation(200, 5_202, 9_202),
            ]
        )
        self.assertEqual(summary["internal_activation"]["on_time_count"], 1)
        self.assertEqual(summary["internal_activation"]["late_count"], 1)
        self.assertEqual(
            summary["internal_activation"]["delta_us"]["max"], 2
        )
        self.assertEqual(
            summary["public_callback"]["delay_after_activation_us"]["p50"],
            4_000,
        )
        self.assertEqual(
            summary["public_callback"]["delay_after_ready_us"]["p50"],
            4_001,
        )

    def test_missing_public_callback_does_not_enter_callback_summary(self):
        summary = activation_timing_summary(
            [ActivationObservation(0, 5_000, None)]
        )
        self.assertEqual(summary["observation_count"], 1)
        self.assertEqual(summary["public_callback"]["observed_count"], 0)
        self.assertIsNone(
            summary["public_callback"]["delay_after_activation_us"]["p50"]
        )


if __name__ == "__main__":
    unittest.main()
