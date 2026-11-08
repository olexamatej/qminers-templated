import unittest

import numpy as np
import pandas as pd

from analysis import (
    BLOCK_EDGES_US,
    HORIZONS_US,
    SPREAD_GROUPS,
    analyze_momentum,
    prepare_momentum_rows,
    project_d02_grid,
)


def make_grid(seconds: int) -> pd.DataFrame:
    count = seconds * 10
    times = np.arange(count, dtype=np.int64) * 100_000
    seconds_from_start = times / 1_000_000
    mid = 100.0 + 0.025 * seconds_from_start + 3 * np.sin(seconds_from_start / 5)
    spreads = 1 + (np.arange(count) % 3)
    return pd.DataFrame(
        {
            "time_us": times,
            "source_time_us": times,
            "mid": mid,
            "bid": mid - spreads / 2,
            "ask": mid + spreads / 2,
        }
    )


def row_at(rows: pd.DataFrame, time_us: int) -> pd.Series:
    return rows.loc[rows["time_us"] == time_us].iloc[0]


class MomentumPreparationTests(unittest.TestCase):
    def test_signal_uses_only_current_and_past_mid(self) -> None:
        original = make_grid(20)
        changed_future = original.copy()
        changed_future.loc[changed_future["time_us"] > 10_000_000, "mid"] += 50

        before = prepare_momentum_rows(original)
        after = prepare_momentum_rows(changed_future)

        self.assertEqual(
            row_at(before, 10_000_000)["momentum_1s"],
            row_at(after, 10_000_000)["momentum_1s"],
        )
        self.assertEqual(
            row_at(before, 10_000_000)["target_1s"],
            row_at(after, 10_000_000)["target_1s"] - 50,
        )

    def test_warmup_exact_horizons_and_fixed_block_end(self) -> None:
        end = BLOCK_EDGES_US[1]
        times = np.arange(end // 100_000, dtype=np.int64) * 100_000
        mid = times / 1_000_000
        grid = pd.DataFrame(
            {
                "time_us": times,
                "source_time_us": times,
                "mid": mid,
                "bid": mid - 0.5,
                "ask": mid + 0.5,
            }
        )

        rows = prepare_momentum_rows(grid)
        self.assertTrue(np.isnan(row_at(rows, 900_000)["momentum_1s"]))
        at_one_second = row_at(rows, 1_000_000)
        self.assertAlmostEqual(at_one_second["momentum_1s"], 1.0)
        self.assertAlmostEqual(at_one_second["target_100ms"], 0.1)
        self.assertAlmostEqual(at_one_second["target_1s"], 1.0)
        self.assertAlmostEqual(at_one_second["target_5s"], 5.0)

        at_boundary = row_at(rows, end - 100_000)
        self.assertFalse(at_boundary["target_100ms_in_window"])
        self.assertTrue(np.isnan(at_boundary["target_100ms"]))
        before_boundary = row_at(rows, end - 200_000)
        self.assertTrue(before_boundary["target_100ms_in_window"])
        self.assertAlmostEqual(before_boundary["target_100ms"], 0.1)

    def test_summary_discloses_missing_nonzero_and_60_second_uncertainty(self) -> None:
        grid = make_grid(180)
        grid.loc[500, "mid"] = np.nan
        grid.loc[700, ["bid", "ask"]] = np.nan

        result = analyze_momentum(grid)
        self.assertEqual(result["schema_version"], "s13.momentum-summary.v1")
        self.assertEqual(result["horizons_us"], HORIZONS_US)
        self.assertEqual(len(result["blocks"]), 3)
        self.assertEqual(len(result["blocks"][0]["groups"]), 9)

        block = result["blocks"][0]
        self.assertEqual(block["missing_spread_count"], 1)
        self.assertGreater(block["missing_momentum_count"], 0)
        self.assertGreater(block["nonzero_momentum_count"], 0)

        group = next(
            row
            for row in block["groups"]
            if row["spread_group"] == SPREAD_GROUPS[0] and row["horizon"] == "1s"
        )
        self.assertGreater(group["missing_target_count"], 0)
        self.assertGreater(group["nonzero_target_count"], 0)
        self.assertGreater(group["signed_mean_sample_count"], 0)
        self.assertIsNotNone(group["signed_mean_target_ticks"])
        self.assertIsNotNone(group["signed_mean_se_60s_ticks"])
        self.assertIsNotNone(group["momentum_target_correlation"])
        self.assertIsNotNone(group["correlation_se_60s"])
        self.assertEqual(group["signed_mean_60s_cluster_count"], 3)
        self.assertTrue(
            all(
                any(
                    entry["spread_group"] == spread_group and entry["grid_rows"] > 0
                    for entry in block["groups"]
                )
                for spread_group in SPREAD_GROUPS
            )
        )

    def test_price_translation_and_direction_reversal_preserve_diagnostics(self) -> None:
        grid = make_grid(180)
        translated = grid.copy()
        translated[["mid", "bid", "ask"]] += 37.25
        reflected = grid.copy()
        reflected["mid"] = -grid["mid"]
        reflected["bid"] = -grid["ask"]
        reflected["ask"] = -grid["bid"]

        original_rows = prepare_momentum_rows(grid)
        translated_rows = prepare_momentum_rows(translated)
        reflected_rows = prepare_momentum_rows(reflected)
        for name in ("momentum_1s", "target_100ms", "target_1s", "target_5s"):
            np.testing.assert_allclose(
                original_rows[name], translated_rows[name], equal_nan=True
            )
            np.testing.assert_allclose(
                -original_rows[name], reflected_rows[name], equal_nan=True
            )

        original = analyze_momentum(grid)
        translated_summary = analyze_momentum(translated)
        reflected_summary = analyze_momentum(reflected)
        for block_index in range(3):
            base_groups = original["blocks"][block_index]["groups"]
            translated_groups = translated_summary["blocks"][block_index]["groups"]
            reflected_groups = reflected_summary["blocks"][block_index]["groups"]
            for base, shifted, reversed_direction in zip(
                base_groups, translated_groups, reflected_groups
            ):
                if base["signed_mean_target_ticks"] is not None:
                    self.assertAlmostEqual(
                        base["signed_mean_target_ticks"],
                        shifted["signed_mean_target_ticks"],
                        places=10,
                    )
                    self.assertAlmostEqual(
                        base["signed_mean_target_ticks"],
                        reversed_direction["signed_mean_target_ticks"],
                    )
                if base["momentum_target_correlation"] is not None:
                    self.assertAlmostEqual(
                        base["momentum_target_correlation"],
                        shifted["momentum_target_correlation"],
                        places=10,
                    )
                    self.assertAlmostEqual(
                        base["momentum_target_correlation"],
                        reversed_direction["momentum_target_correlation"],
                    )

    def test_rejects_noncausal_or_irregular_grid(self) -> None:
        noncausal = make_grid(2)
        noncausal.loc[5, "source_time_us"] = noncausal.loc[5, "time_us"] + 1
        with self.assertRaisesRegex(ValueError, "later than time_us"):
            prepare_momentum_rows(noncausal)

        irregular = make_grid(2).drop(index=5).reset_index(drop=True)
        with self.assertRaisesRegex(ValueError, "complete 100ms lattice"):
            prepare_momentum_rows(irregular)

    def test_rejects_market_values_without_asof_source_time(self) -> None:
        grid = make_grid(2)
        grid.loc[5, "source_time_us"] = np.nan
        with self.assertRaisesRegex(ValueError, "required for every observed market row"):
            prepare_momentum_rows(grid)


class D02ProjectionTests(unittest.TestCase):
    def make_d02_grid(self) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "timestamp_us": [100_000, 200_000, 300_000],
                "source_timestamp_us": [90_000, 190_000, 290_000],
                "mid": [10.5, np.nan, 11.0],
                "bid": [10.0, np.nan, 10.0],
                "ask": [11.0, 11.0, 12.0],
                "bid_missing": [0, 1, 0],
                "ask_missing": [0, 0, 0],
            }
        )

    def test_projects_physical_columns_and_preserves_missingness(self) -> None:
        source = self.make_d02_grid()
        projected = project_d02_grid(source)

        self.assertEqual(
            list(projected.columns),
            ["time_us", "source_time_us", "mid", "bid", "ask"],
        )
        np.testing.assert_array_equal(projected["time_us"], source["timestamp_us"])
        np.testing.assert_array_equal(
            projected["source_time_us"], source["source_timestamp_us"]
        )
        for name in ("mid", "bid", "ask"):
            np.testing.assert_allclose(
                projected[name], source[name], equal_nan=True
            )
        self.assertTrue(np.isnan(projected.loc[1, "mid"]))
        self.assertTrue(np.isnan(projected.loc[1, "bid"]))

    def test_projection_rejects_missingness_flags_that_disagree_with_values(self) -> None:
        source = self.make_d02_grid()
        source.loc[1, "bid_missing"] = 0
        with self.assertRaisesRegex(ValueError, "bid_missing flag"):
            project_d02_grid(source)


if __name__ == "__main__":
    unittest.main()
