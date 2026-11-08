import unittest

import numpy as np

from analysis import (
    DATASET_ID,
    DEFAULT_SMALL_N,
    HORIZONS_US,
    SPREAD_GROUPS,
    TRAIN_END_US,
    TRAIN_START_US,
    VOLATILITY_GROUPS,
    analyze_grid,
)


def make_grid(*, count=700, start_us=TRAIN_START_US):
    times = start_us + np.arange(count, dtype=np.int64) * 100_000
    log_steps = np.zeros(count)
    if count > 650:
        log_steps[650:] = np.where(np.arange(count - 650) % 2 == 0, 0.01, -0.01)
    mid = 100.5 * np.exp(np.cumsum(log_steps))
    spreads = 1 + (np.arange(count) % 3)
    bid = mid - spreads / 2
    ask = mid + spreads / 2
    bid_qty = 5 + (np.arange(count) % 7).astype(float)
    ask_qty = 7 + (np.arange(count) % 5).astype(float)
    bid_qty[::23] = 0
    ask_qty[::23] = 0
    ofi = np.cumsum((np.arange(count) % 5) - 2).astype(float)
    return {
        "time_us": times,
        "source_time_us": times.copy(),
        "mid": mid,
        "bid": bid,
        "ask": ask,
        "bid_qty": bid_qty,
        "ask_qty": ask_qty,
        "event_ofi_cumulative": ofi,
    }


class AnalyzeGridTests(unittest.TestCase):
    def test_emits_every_predeclared_cell_and_reports_small_samples(self):
        result = analyze_grid(make_grid())

        self.assertEqual(result["dataset_id"], DATASET_ID)
        self.assertEqual(result["train_interval_us"], [TRAIN_START_US, TRAIN_END_US])
        self.assertEqual(len(result["groups"]), len(SPREAD_GROUPS) * len(VOLATILITY_GROUPS) * len(HORIZONS_US))
        self.assertEqual(
            {(row["spread_group"], row["volatility_group"]) for row in result["groups"]},
            {(spread, vol) for spread in SPREAD_GROUPS for vol in VOLATILITY_GROUPS},
        )
        self.assertTrue(all(row["assigned_n"] > 0 for row in result["groups"]))
        for row in result["groups"]:
            self.assertLessEqual(row["paired_n"], row["assigned_n"])
            self.assertEqual(row["small_n"], row["paired_n"] < DEFAULT_SMALL_N)
            self.assertEqual(set(row["signals"]), {
                "touch_imbalance",
                "event_ofi_1s",
                "momentum_1s_ticks",
                "reversion_1s_ticks",
            })
            for metric in row["signals"].values():
                self.assertEqual(metric["paired_n"], row["paired_n"])
        self.assertGreater(
            sum(row["missing_by_field"]["touch_imbalance"] for row in result["groups"]), 0
        )
        self.assertEqual(result["volatility"]["valid_rows"], 100)
        self.assertIsNotNone(result["volatility"]["threshold"])
        self.assertGreater(result["unassigned_rows"]["missing_volatility"], 0)

    def test_momentum_and_reversion_metrics_are_opposites_on_the_same_rows(self):
        result = analyze_grid(make_grid())

        for row in result["groups"]:
            momentum = row["signals"]["momentum_1s_ticks"]
            reversion = row["signals"]["reversion_1s_ticks"]
            self.assertEqual(momentum["paired_n"], reversion["paired_n"])
            if momentum["directional_mean_ticks"] is not None:
                self.assertAlmostEqual(
                    momentum["directional_mean_ticks"], -reversion["directional_mean_ticks"]
                )
            if momentum["correlation"] is not None:
                self.assertAlmostEqual(momentum["correlation"], -reversion["correlation"])

    def test_touch_imbalance_is_invariant_to_positive_size_scaling(self):
        grid = make_grid()
        doubled = dict(grid)
        doubled["bid_qty"] = grid["bid_qty"] * 2
        doubled["ask_qty"] = grid["ask_qty"] * 2

        original = analyze_grid(grid)
        scaled = analyze_grid(doubled)
        for before, after in zip(original["groups"], scaled["groups"]):
            self.assertEqual(
                before["signals"]["touch_imbalance"], after["signals"]["touch_imbalance"]
            )

    def test_horizon_tail_is_missing_instead_of_reading_past_input(self):
        start = TRAIN_END_US - 700 * 100_000
        result = analyze_grid(make_grid(start_us=start))
        five_second_rows = [row for row in result["groups"] if row["horizon_us"] == 5_000_000]

        self.assertTrue(five_second_rows)
        self.assertTrue(
            any(row["missing_by_field"]["forward_mid_change_ticks"] > 0 for row in five_second_rows)
        )
        self.assertLess(start + 699 * 100_000, TRAIN_END_US)

    def test_rejects_grid_rows_outside_train_and_future_asof_sources(self):
        outside = make_grid()
        outside["time_us"] = outside["time_us"].copy()
        outside["time_us"][-1] = TRAIN_END_US
        with self.assertRaisesRegex(ValueError, "locked train interval"):
            analyze_grid(outside)

        future_source = make_grid()
        future_source["source_time_us"] = future_source["source_time_us"].copy()
        future_source["source_time_us"][10] += 1
        with self.assertRaisesRegex(ValueError, "as-of or before"):
            analyze_grid(future_source)

        fractional_source = make_grid()
        fractional_source["source_time_us"] = fractional_source["source_time_us"].astype(float)
        fractional_source["source_time_us"][10] += 0.5
        with self.assertRaisesRegex(ValueError, "integer microseconds"):
            analyze_grid(fractional_source)

        field_source = make_grid()
        field_source["mid_source_time_us"] = field_source["time_us"].copy()
        field_source["mid_source_time_us"][10] += 1
        with self.assertRaisesRegex(ValueError, "as-of or before"):
            analyze_grid(field_source)

    def test_invalid_spreads_are_counted_as_unassigned(self):
        grid = make_grid()
        grid["ask"] = grid["ask"].copy()
        grid["ask"][600] = grid["bid"][600] - 1

        result = analyze_grid(grid)

        self.assertGreater(result["unassigned_rows"]["missing_or_invalid_spread"], 0)

    def test_empty_grid_still_returns_all_groups_as_small_n(self):
        grid = make_grid(count=0)
        result = analyze_grid(grid)

        self.assertEqual(len(result["groups"]), 18)
        self.assertTrue(all(row["assigned_n"] == 0 for row in result["groups"]))
        self.assertTrue(all(row["paired_n"] == 0 and row["small_n"] for row in result["groups"]))
        self.assertIsNone(result["volatility"]["threshold"])


if __name__ == "__main__":
    unittest.main()
