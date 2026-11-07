import unittest

from analysis import (
    BookOrder,
    BookSnapshot,
    PriceLevel,
    aggregate_price_levels,
    analyze_snapshots,
)


class AggregatePriceLevelsTests(unittest.TestCase):
    def test_sums_same_price_and_keeps_own_size_separate(self):
        levels = aggregate_price_levels(
            [
                BookOrder(price=100, quantity=3),
                BookOrder(price=100, quantity=2, is_own=True),
                BookOrder(price=99, quantity=4),
            ]
        )

        self.assertEqual(
            levels,
            {
                100: PriceLevel(total_quantity=5, own_quantity=2, external_quantity=3),
                99: PriceLevel(total_quantity=4, own_quantity=0, external_quantity=4),
            },
        )

    def test_rejects_nonpositive_lots(self):
        with self.assertRaisesRegex(ValueError, "positive integer"):
            aggregate_price_levels([BookOrder(price=100, quantity=0)])


class TimeWeightedAnalysisTests(unittest.TestCase):
    def test_unequal_intervals_weight_spread_depth_and_touch_queue(self):
        result = analyze_snapshots(
            [
                BookSnapshot(
                    time_us=0,
                    bids=(
                        BookOrder(price=100, quantity=3),
                        BookOrder(price=100, quantity=2, is_own=True),
                    ),
                    asks=(BookOrder(price=102, quantity=4),),
                ),
                BookSnapshot(
                    time_us=2,
                    bids=(BookOrder(price=101, quantity=6),),
                    asks=(BookOrder(price=103, quantity=2),),
                ),
            ],
            start_us=0,
            end_us=10,
        )

        self.assertEqual(result["coverage"]["covered_us"], 10)
        self.assertEqual(result["mean_spread_ticks"], 2.0)
        self.assertEqual(result["spread_denominator_us"], 10)
        self.assertEqual(result["full"]["bid"]["total_depth_lots"], 5.8)
        self.assertEqual(result["full"]["bid"]["touch_total_lots"], 5.8)
        self.assertEqual(result["full"]["bid"]["own_depth_lots"], 0.4)
        self.assertEqual(result["full"]["bid"]["external_depth_lots"], 5.4)
        self.assertEqual(
            result["full"]["bid"]["price_level_average_lots"]["100"],
            {"total_lots": 1.0, "own_lots": 0.4, "external_lots": 0.6},
        )

    def test_public20_excludes_exact_twenty_tick_boundary_like_engine(self):
        result = analyze_snapshots(
            [
                BookSnapshot(
                    time_us=0,
                    bids=(BookOrder(price=100, quantity=1),),
                    asks=(BookOrder(price=102, quantity=3),),
                ),
                BookSnapshot(
                    time_us=1,
                    bids=(
                        BookOrder(price=101, quantity=2),
                        BookOrder(price=81, quantity=100),
                        BookOrder(price=80, quantity=50),
                    ),
                    asks=(
                        BookOrder(price=103, quantity=4),
                        BookOrder(price=123, quantity=5),
                        BookOrder(price=124, quantity=6),
                    ),
                ),
            ],
            start_us=0,
            end_us=5,
        )

        self.assertEqual(result["full"]["bid"]["total_depth_lots"], 121.8)
        self.assertEqual(result["public20"]["bid"]["total_depth_lots"], 1.8)
        self.assertEqual(result["full"]["ask"]["total_depth_lots"], 12.6)
        self.assertEqual(result["public20"]["ask"]["total_depth_lots"], 3.8)
        self.assertNotIn("81", result["public20"]["bid"]["price_level_average_lots"])
        self.assertNotIn("123", result["public20"]["ask"]["price_level_average_lots"])
        self.assertNotIn("80", result["public20"]["bid"]["price_level_average_lots"])
        self.assertNotIn("124", result["public20"]["ask"]["price_level_average_lots"])

    def test_empty_sides_are_counted_and_have_zero_depth(self):
        result = analyze_snapshots(
            [
                BookSnapshot(
                    time_us=0,
                    bids=(),
                    asks=(BookOrder(price=10, quantity=2),),
                ),
                BookSnapshot(
                    time_us=2,
                    bids=(BookOrder(price=9, quantity=1),),
                    asks=(),
                ),
            ],
            start_us=0,
            end_us=5,
        )

        self.assertEqual(result["coverage"]["empty_bid_us"], 2)
        self.assertEqual(result["coverage"]["empty_ask_us"], 3)
        self.assertEqual(result["coverage"]["both_sides_empty_us"], 0)
        self.assertEqual(result["coverage"]["two_sided_us"], 0)
        self.assertIsNone(result["mean_spread_ticks"])
        self.assertEqual(result["full"]["bid"]["total_depth_lots"], 0.6)
        self.assertEqual(result["full"]["ask"]["total_depth_lots"], 0.8)

    def test_missing_source_and_unobserved_prefix_are_distinct_from_empty_book(self):
        result = analyze_snapshots(
            [
                BookSnapshot(time_us=2, bids=(), asks=(), missing=True),
                BookSnapshot(time_us=4, bids=(), asks=()),
            ],
            start_us=0,
            end_us=6,
        )

        self.assertEqual(result["coverage"]["unobserved_us"], 2)
        self.assertEqual(result["coverage"]["missing_source_us"], 2)
        self.assertEqual(result["coverage"]["covered_us"], 2)
        self.assertEqual(result["coverage"]["both_sides_empty_us"], 2)
        self.assertEqual(result["full"]["bid"]["total_depth_lots"], 0.0)

    def test_prefix_state_is_clipped_to_train_start_and_final_duration_to_end(self):
        result = analyze_snapshots(
            [
                BookSnapshot(
                    time_us=2,
                    bids=(BookOrder(price=100, quantity=4),),
                    asks=(BookOrder(price=102, quantity=2),),
                ),
                BookSnapshot(
                    time_us=5,
                    bids=(BookOrder(price=100, quantity=6),),
                    asks=(BookOrder(price=102, quantity=2),),
                ),
            ],
            start_us=4,
            end_us=10,
        )

        self.assertEqual(result["window"], {"start_us": 4, "end_us": 10, "duration_us": 6})
        self.assertEqual(result["coverage"]["covered_us"], 6)
        self.assertEqual(result["full"]["bid"]["total_depth_lots"], 34 / 6)
        self.assertEqual(result["full"]["ask"]["total_depth_lots"], 2.0)

    def test_static_state_average_is_invariant_to_interval_splitting(self):
        state = BookSnapshot(
            time_us=0,
            bids=(BookOrder(price=100, quantity=4, is_own=True),),
            asks=(BookOrder(price=102, quantity=3),),
        )
        baseline = analyze_snapshots([state], start_us=0, end_us=20)

        for split_at in range(1, 20):
            split_state = BookSnapshot(
                time_us=split_at,
                bids=state.bids,
                asks=state.asks,
            )
            split = analyze_snapshots([state, split_state], start_us=0, end_us=20)
            self.assertEqual(split["full"], baseline["full"])
            self.assertEqual(split["public20"], baseline["public20"])
            self.assertEqual(split["mean_spread_ticks"], baseline["mean_spread_ticks"])

    def test_level_conservation_holds_for_full_and_public_views(self):
        result = analyze_snapshots(
            [
                BookSnapshot(
                    time_us=0,
                    bids=(
                        BookOrder(price=100, quantity=2, is_own=True),
                        BookOrder(price=100, quantity=3),
                        BookOrder(price=99, quantity=1),
                    ),
                    asks=(BookOrder(price=102, quantity=4),),
                )
            ],
            start_us=0,
            end_us=7,
        )

        for view_name in ("full", "public20"):
            view = result[view_name]
            for side in ("bid", "ask"):
                metrics = view[side]
                self.assertEqual(
                    metrics["total_depth_lots"],
                    metrics["own_depth_lots"] + metrics["external_depth_lots"],
                )
                level_total = sum(
                    level["total_lots"]
                    for level in metrics["price_level_average_lots"].values()
                )
                self.assertEqual(metrics["total_depth_lots"], level_total)

    def test_rejects_out_of_order_and_non_train_rows(self):
        valid = BookSnapshot(time_us=1, bids=(), asks=())
        with self.assertRaisesRegex(ValueError, "nondecreasing"):
            analyze_snapshots(
                [valid, BookSnapshot(time_us=0, bids=(), asks=())],
                start_us=0,
                end_us=3,
            )
        with self.assertRaisesRegex(ValueError, "exclude rows"):
            analyze_snapshots(
                [BookSnapshot(time_us=3, bids=(), asks=())], start_us=0, end_us=3
            )


if __name__ == "__main__":
    unittest.main()
