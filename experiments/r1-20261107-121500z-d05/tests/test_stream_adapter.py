import unittest

from analysis import BookOrder, BookSnapshot, aggregate_price_levels, analyze_snapshots
from stream_adapter import (
    GridDepthState,
    ScalarBookState,
    analyze_event_states,
    analyze_grid_states,
)


def scalar_state(snapshot):
    bids = aggregate_price_levels(snapshot.bids)
    asks = aggregate_price_levels(snapshot.asks)
    bid_prices = sorted(bids, reverse=True)
    ask_prices = sorted(asks)
    bid = bid_prices[0] if bid_prices else None
    ask = ask_prices[0] if ask_prices else None
    bid_public = sum(
        level.total_quantity
        for price, level in bids.items()
        if bid is not None and price > bid - 20
    )
    ask_public = sum(
        level.total_quantity
        for price, level in asks.items()
        if ask is not None and price < ask + 20
    )
    return ScalarBookState(
        time_us=snapshot.time_us,
        bid=bid,
        ask=ask,
        bid_touch_qty=bids[bid].total_quantity if bid is not None else 0,
        ask_touch_qty=asks[ask].total_quantity if ask is not None else 0,
        bid_full_qty=sum(level.total_quantity for level in bids.values()),
        ask_full_qty=sum(level.total_quantity for level in asks.values()),
        bid_public_qty=bid_public,
        ask_public_qty=ask_public,
    )


class EventScalarAdapterTests(unittest.TestCase):
    def test_scalar_weighting_matches_fullbook_with_cutoff_gaps_and_empty_side(self):
        snapshots = [
            BookSnapshot(
                time_us=0,
                bids=(
                    BookOrder(price=100, quantity=3),
                    BookOrder(price=81, quantity=4),
                    BookOrder(price=80, quantity=50),
                ),
                asks=(
                    BookOrder(price=102, quantity=5),
                    BookOrder(price=121, quantity=2),
                    BookOrder(price=122, quantity=9),
                    BookOrder(price=123, quantity=99),
                ),
            ),
            BookSnapshot(time_us=3, bids=(), asks=(BookOrder(price=103, quantity=8),)),
            BookSnapshot(
                time_us=3,
                bids=(BookOrder(price=101, quantity=2),),
                asks=(BookOrder(price=104, quantity=3),),
            ),
            BookSnapshot(
                time_us=7,
                bids=(BookOrder(price=101, quantity=6),),
                asks=(BookOrder(price=105, quantity=5),),
            ),
        ]
        reference = analyze_snapshots(snapshots, start_us=0, end_us=11)
        scalar = analyze_event_states(
            (scalar_state(snapshot) for snapshot in snapshots), start_us=0, end_us=11
        )

        self.assertEqual(scalar["coverage"]["covered_us"], reference["coverage"]["covered_us"])
        self.assertEqual(scalar["coverage"]["empty_bid_us"], reference["coverage"]["empty_bid_us"])
        self.assertEqual(scalar["coverage"]["empty_ask_us"], reference["coverage"]["empty_ask_us"])
        self.assertEqual(scalar["coverage"]["two_sided_us"], reference["coverage"]["two_sided_us"])
        self.assertEqual(scalar["coverage"]["locked_or_crossed_us"], reference["coverage"]["locked_or_crossed_us"])
        self.assertEqual(scalar["mean_spread_ticks"], reference["mean_spread_ticks"])
        for view in ("full", "public20"):
            for side in ("bid", "ask"):
                self.assertEqual(
                    scalar[view][side]["total_depth_lots"],
                    reference[view][side]["total_depth_lots"],
                )
                self.assertEqual(
                    scalar[view][side]["touch_queue_lots"],
                    reference[view][side]["touch_total_lots"],
                )
        self.assertEqual(scalar["public20"]["bid"]["total_depth_lots"], 53 / 11)
        self.assertEqual(scalar["public20"]["ask"]["total_depth_lots"], 53 / 11)
        self.assertEqual(scalar["event_rows"], 4)
        self.assertEqual(scalar["same_timestamp_updates"], 1)
        self.assertEqual(scalar["price_level_profiles_available"], False)
        self.assertEqual(
            scalar["initial_state_before_first_train_event"],
            {"status": "unknown", "duration_within_interval_us": 0},
        )
        self.assertEqual(
            scalar["full_vs_public20"]["bid"]["full_minus_public_mean_lots"],
            reference["full"]["bid"]["total_depth_lots"]
            - reference["public20"]["bid"]["total_depth_lots"],
        )

    def test_leading_unknown_and_empty_states_have_distinct_coverage(self):
        result = analyze_event_states(
            [
                ScalarBookState(3, None, 10, 0, 2, 0, 2, 0, 2),
                ScalarBookState(6, None, None, 0, 0, 0, 0, 0, 0),
            ],
            start_us=0,
            end_us=10,
        )

        self.assertEqual(result["coverage"]["unobserved_us"], 3)
        self.assertEqual(result["coverage"]["empty_bid_us"], 7)
        self.assertEqual(result["coverage"]["empty_ask_us"], 4)
        self.assertEqual(result["coverage"]["both_sides_empty_us"], 4)
        self.assertEqual(result["coverage"]["covered_us"], 7)


class GridDepthAdapterTests(unittest.TestCase):
    def test_grid_depth_values_are_cumulative_and_sampled_separately(self):
        result = analyze_grid_states(
            [
                GridDepthState(
                    2, 1, 100, 102, (3, 7, 9, 9, 9), (5, 7, 7, 7, 7)
                ),
                GridDepthState(
                    5, 4, None, 103, (0, 0, 0, 0, 0), (8, 12, 12, 12, 12)
                ),
            ],
            start_us=0,
            end_us=10,
        )

        self.assertEqual(result["grid_rows"], 2)
        self.assertEqual(result["coverage"]["unobserved_us"], 2)
        self.assertEqual(result["coverage"]["covered_us"], 8)
        self.assertEqual(
            result["initial_state_before_first_grid_sample"],
            {"status": "unknown", "duration_within_interval_us": 2},
        )
        self.assertEqual(result["coverage"]["empty_bid_us"], 5)
        averages = result["first5_public_occupied_level_quantities"][
            "average_lots_by_cumulative_level"
        ]
        self.assertTrue(result["first5_public_occupied_level_quantities"]["values_are_cumulative"])
        self.assertEqual(averages["bid"]["level_1_cumulative"], 9 / 8)
        self.assertEqual(averages["bid"]["level_2_cumulative"], 21 / 8)
        self.assertEqual(averages["ask"]["level_1_cumulative"], 55 / 8)

    def test_no_source_grid_time_is_not_misreported_as_empty_book(self):
        result = analyze_grid_states(
            [GridDepthState(0, None, None, None, (0, 0, 0, 0, 0), (0, 0, 0, 0, 0))],
            start_us=0,
            end_us=5,
        )

        self.assertEqual(result["coverage"]["missing_source_us"], 5)
        self.assertEqual(result["coverage"]["covered_us"], 0)
        self.assertEqual(result["coverage"]["empty_bid_us"], 0)
        self.assertEqual(
            result["first5_public_occupied_level_quantities"]["average_lots_by_cumulative_level"]["bid"]["level_1_cumulative"],
            None,
        )


if __name__ == "__main__":
    unittest.main()
