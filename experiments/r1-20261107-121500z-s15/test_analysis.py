import unittest

from analysis import (
    FLOW_WINDOW_US,
    TRAIN_END_US,
    SchemaError,
    aggregate_near_touch_events,
    paired_predictive_comparison,
)


def cancel_row(time_us, row_index, side, price, volume, *, best_bid=99, best_ask=101):
    return {
        "event_time_us": time_us,
        "row_index": row_index,
        "operation": "Cancel",
        "side": side,
        "effective_price": price,
        "effective_volume": volume,
        "best_bid_before_price": best_bid,
        "best_ask_before_price": best_ask,
    }


def insert_row(time_us, row_index, side, price, volume, *, lifespan="G", best_bid=99, best_ask=101):
    return {
        "event_time_us": time_us,
        "row_index": row_index,
        "operation": "Insert",
        "side": side,
        "price": price,
        "lifespan": lifespan,
        "rested_volume": volume,
        "best_bid_after_price": best_bid,
        "best_ask_after_price": best_ask,
    }


def prediction_rows(count=100):
    grid_rows = []
    flow_rows = []
    base_time = 120_000
    for index in range(count):
        time_us = base_time + index * FLOW_WINDOW_US
        touch = ((index * 7) % 19 - 9) / 10
        cancel = ((index * 11) % 23 - 11) / 10
        replenish = ((index * 13) % 29 - 14) / 10
        bid_qty = 100.0 * (1 + touch)
        ask_qty = 100.0 * (1 - touch)
        target = 0.25 * touch + 0.35 * cancel + 0.20 * replenish + 0.03 * ((index % 5) - 2)
        mid = 1_000.0 + index * 0.01
        grid = {
            "time_us": time_us,
            "source_time_us": time_us,
            "mid": mid,
            "bid_qty": bid_qty,
            "ask_qty": ask_qty,
        }
        for horizon_us in (100_000, 1_000_000, 5_000_000):
            tag = horizon_us // 1_000
            grid[f"forward_mid_{tag}ms"] = mid + target * (1_000_000 / horizon_us) ** 0.15
            grid[f"label_source_{tag}ms_us"] = time_us + horizon_us
        grid_rows.append(grid)
        flow_rows.append(
            {
                "time_us": time_us,
                "event_source_time_us": time_us,
                "flow_window_complete": True,
                "cancel_bid_touch_qty": max(-cancel, 0) + 0.1,
                "cancel_ask_touch_qty": max(cancel, 0) + 0.1,
                "replenish_bid_touch_qty": max(replenish, 0) + 0.1,
                "replenish_ask_touch_qty": max(-replenish, 0) + 0.1,
            }
        )
    return grid_rows, flow_rows


class NearTouchAggregationTests(unittest.TestCase):
    def test_uses_pre_event_touch_for_cancels_and_post_event_touch_for_resting_adds(self):
        events = [
            cancel_row(100_000, 1, "B", 99, 3),
            insert_row(100_000, 2, "B", 99, 2),
            cancel_row(100_000, 3, "A", 100, 7),  # one tick behind the ask touch
            cancel_row(150_000, 4, "A", 101, 4),
            insert_row(200_000, 5, "A", 101, 8, lifespan="F"),  # IOC never replenishes
        ]

        rows = aggregate_near_touch_events(events, [100_000, 200_000, 250_000])

        self.assertEqual(rows[0]["cancel_bid_touch_qty"], 3.0)
        self.assertEqual(rows[0]["replenish_bid_touch_qty"], 2.0)
        self.assertEqual(rows[0]["cancel_ask_touch_qty"], 0.0)
        self.assertEqual(rows[0]["source_event_count_100ms"], 3)
        self.assertFalse(rows[0]["flow_window_complete"])
        self.assertEqual(rows[1]["cancel_ask_touch_qty"], 4.0)
        self.assertEqual(rows[1]["replenish_ask_touch_qty"], 0.0)
        self.assertEqual(rows[2]["source_event_count_100ms"], 1)  # lower boundary is excluded
        self.assertTrue(rows[2]["flow_window_complete"])

    def test_does_not_consume_future_events_for_an_earlier_grid_row(self):
        events = [
            cancel_row(100_000, 1, "A", 101, 2),
            cancel_row(150_000, 2, "A", 101, 5),
        ]

        rows = aggregate_near_touch_events(events, [100_000, 200_000])

        self.assertEqual(rows[0]["cancel_ask_touch_qty"], 2.0)
        self.assertEqual(rows[1]["cancel_ask_touch_qty"], 5.0)  # the lower boundary is excluded

    def test_rejects_unordered_or_out_of_interval_event_records(self):
        with self.assertRaisesRegex(SchemaError, "nondecreasing"):
            aggregate_near_touch_events(
                [cancel_row(200_000, 1, "B", 99, 1), cancel_row(100_000, 2, "B", 99, 1)],
                [300_000],
            )
        with self.assertRaisesRegex(SchemaError, "permitted training interval"):
            aggregate_near_touch_events(
                [cancel_row(TRAIN_END_US, 1, "B", 99, 1)],
                [TRAIN_END_US - 1],
            )

    def test_requires_replay_resolved_cancel_fields(self):
        incomplete = {
            "event_time_us": 100_000,
            "row_index": 1,
            "operation": "Cancel",
            "side": "B",
        }

        with self.assertRaisesRegex(SchemaError, "effective_price"):
            aggregate_near_touch_events([incomplete], [100_000])


class PairedComparisonTests(unittest.TestCase):
    def test_fit_purges_nominal_target_even_when_future_grid_has_stale_source(self):
        grid, flows = prediction_rows(count=20)
        for row in grid:
            row['label_source_1000ms_us'] = row['time_us']
        result = paired_predictive_comparison(grid, flows, horizons_us=(1_000_000,), evaluation_blocks=1)
        block = result['horizons']['1000000']['blocks'][0]
        expected = sum(row['time_us'] < block['start_us'] and
                       row['time_us'] + 1_000_000 < block['start_us'] for row in grid)
        self.assertEqual(block['train_count'], expected)
        self.assertLess(expected, 10)

    def test_compares_touch_only_and_augmented_models_on_paired_rows(self):
        grid, flows = prediction_rows()

        result = paired_predictive_comparison(grid, flows, evaluation_blocks=4)

        for horizon in ("100000", "1000000", "5000000"):
            summary = result["horizons"][horizon]
            self.assertGreater(summary["out_of_sample_count"], 0)
            self.assertLessEqual(summary["augmented_mse"], summary["baseline_mse"] + 1e-10)
            self.assertGreater(summary["block_uncertainty"]["scored_blocks"], 0)
            self.assertEqual(
                sum(block["test_count"] for block in summary["blocks"] if block["status"] == "scored"),
                summary["out_of_sample_count"],
            )

    def test_training_labels_are_purged_until_their_source_is_known(self):
        grid, flows = prediction_rows(count=20)

        result = paired_predictive_comparison(grid, flows, horizons_us=(100_000,), evaluation_blocks=4)

        first = result["horizons"]["100000"]["blocks"][0]
        self.assertEqual(first["start_us"], grid[4]["time_us"])
        self.assertEqual(first["train_count"], 3)

    def test_rejects_noncausal_sources_and_suffix_labels(self):
        grid, flows = prediction_rows(count=10)
        grid[0]["source_time_us"] = grid[0]["time_us"] + 1
        flows[0]["flow_window_complete"] = False
        with self.assertRaisesRegex(SchemaError, "later than its as-of"):
            paired_predictive_comparison(grid, flows, horizons_us=(100_000,))

        grid, flows = prediction_rows(count=10)
        grid[0]["label_source_100ms_us"] = TRAIN_END_US
        flows[0]["flow_window_complete"] = False
        with self.assertRaisesRegex(SchemaError, "strictly before train_end_us"):
            paired_predictive_comparison(grid, flows, horizons_us=(100_000,))

        grid, flows = prediction_rows(count=10)
        flows[0]["event_source_time_us"] = flows[0]["time_us"] + 1
        with self.assertRaisesRegex(SchemaError, "event source is later"):
            paired_predictive_comparison(grid, flows, horizons_us=(100_000,))


if __name__ == "__main__":
    unittest.main()
