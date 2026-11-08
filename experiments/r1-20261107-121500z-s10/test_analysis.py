import unittest

from analysis import (
    BLOCK_EDGES_US,
    DEPTH_LEVELS,
    HORIZONS_US,
    TRAIN_END_US,
    ForwardMove,
    GridExample,
    analyze_grid,
)


def example(
    time_us,
    movement=1.0,
    *,
    touch_bid=9.0,
    touch_ask=1.0,
    bid_levels=(9.0, 1.0, 0.0, 0.0, 0.0),
    ask_levels=(1.0, 9.0, 0.0, 0.0, 0.0),
    source_times=None,
    label_overrides=None,
):
    labels = {}
    for horizon in HORIZONS_US:
        source = (source_times or {}).get(horizon, time_us + horizon)
        labels[horizon] = ForwardMove(movement, source)
    labels.update(label_overrides or {})
    return GridExample(
        time_us=time_us,
        touch_bid_qty=touch_bid,
        touch_ask_qty=touch_ask,
        bid_qty_by_level=bid_levels,
        ask_qty_by_level=ask_levels,
        labels=labels,
    )


def comparison(result, block, horizon, levels):
    return next(
        row for row in result["comparisons"]
        if row["block"] == block
        and row["horizon_us"] == horizon
        and row["depth_levels"] == levels
    )


class AnalysisTests(unittest.TestCase):
    def test_emits_full_grid_and_compares_touch_on_paired_rows(self):
        start = BLOCK_EDGES_US[0] + 100_000
        rows = [
            example(start, 2.0),
            example(start + 100_000, -1.0, touch_bid=1.0, touch_ask=9.0),
        ]

        result = analyze_grid(rows)

        self.assertEqual(len(result["comparisons"]), 3 * 3 * 5)
        self.assertEqual(len(result["block_uncertainty"]), 3 * 5)
        first = comparison(result, 1, HORIZONS_US[0], 2)
        self.assertEqual(first["n_grid"], 2)
        self.assertEqual(first["n_paired"], 2)
        self.assertEqual(first["touch"]["n"], first["depth"]["n"])
        self.assertAlmostEqual(first["touch"]["signed_mean_move"], 1.5)
        self.assertAlmostEqual(first["depth"]["signed_mean_move"], 0.0)
        self.assertAlmostEqual(first["paired_delta_signed_mean"], -1.5)
        self.assertAlmostEqual(first["touch"]["pearson_r"], 1.0)
        self.assertIsNone(first["depth"]["pearson_r"])

    def test_counts_missing_features_missing_labels_and_block_purges(self):
        block_end = BLOCK_EDGES_US[1]
        rows = [
            example(BLOCK_EDGES_US[0] + 100_000),
            example(
                BLOCK_EDGES_US[0] + 200_000,
                touch_bid=None,
                bid_levels=(None, 1.0, 0.0, 0.0, 0.0),
            ),
            example(
                block_end - 200_000,
                label_overrides={HORIZONS_US[0]: ForwardMove(None, None)},
            ),
            example(
                block_end - 50_000,
                source_times={horizon: block_end for horizon in HORIZONS_US},
            ),
        ]

        result = analyze_grid(rows)
        row = comparison(result, 1, HORIZONS_US[0], 1)

        self.assertEqual(row["n_grid"], 4)
        self.assertEqual(row["n_touch_missing"], 1)
        self.assertEqual(row["n_depth_missing"], 1)
        self.assertEqual(row["n_label_missing"], 1)
        self.assertEqual(row["n_label_purged"], 1)
        self.assertEqual(row["n_paired"], 1)

    def test_depth_one_matches_touch_and_top_k_uses_level_quantities(self):
        row = example(
            BLOCK_EDGES_US[0] + 100_000,
            bid_levels=(9.0, 1.0, 0.0, 0.0, 0.0),
            ask_levels=(1.0, 9.0, 0.0, 0.0, 0.0),
        )
        result = analyze_grid([row])

        for levels in DEPTH_LEVELS:
            values = comparison(result, 1, HORIZONS_US[0], levels)
            self.assertEqual(values["n_paired"], 1)
        level_one = comparison(result, 1, HORIZONS_US[0], 1)
        self.assertEqual(level_one["touch"], level_one["depth"])
        level_two = comparison(result, 1, HORIZONS_US[0], 2)
        self.assertAlmostEqual(level_two["depth"]["signed_mean_move"], 0.0)

    def test_block_uncertainty_uses_three_equal_weight_block_deltas(self):
        starts = [BLOCK_EDGES_US[index] + 100_000 for index in range(3)]
        rows = [
            example(starts[0], 1.0),
            example(starts[1], 0.0, touch_bid=1.0, touch_ask=9.0),
            example(starts[2], 1.0, touch_bid=1.0, touch_ask=9.0),
        ]

        result = analyze_grid(rows)
        stats = next(
            row for row in result["block_uncertainty"]
            if row["horizon_us"] == HORIZONS_US[0] and row["depth_levels"] == 2
        )

        self.assertEqual(stats["n_blocks"], 3)
        self.assertAlmostEqual(stats["mean"], 0.0)
        self.assertAlmostEqual(stats["sd"], 1.0)
        self.assertAlmostEqual(stats["se"], 1.0 / (3**0.5))

    def test_rejects_data_outside_train_and_nonmonotone_rows(self):
        with self.assertRaises(ValueError):
            analyze_grid([example(TRAIN_END_US)])
        time = BLOCK_EDGES_US[0] + 200_000
        with self.assertRaises(ValueError):
            analyze_grid([example(time), example(time)])

    def test_rejects_invalid_book_quantities_and_short_depth_vectors(self):
        with self.assertRaises(ValueError):
            analyze_grid([example(BLOCK_EDGES_US[0] + 100_000, touch_bid=-1.0)])
        short = example(
            BLOCK_EDGES_US[0] + 100_000,
            bid_levels=(1.0,),
        )
        with self.assertRaises(ValueError):
            analyze_grid([short])


if __name__ == "__main__":
    unittest.main()
