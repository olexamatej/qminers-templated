from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from analysis import add_forward_targets, prepare_features, summarize_by_block


def make_grid(times: list[int], mids: list[float]) -> pd.DataFrame:
    bids = [mid - 0.5 if np.isfinite(mid) else np.nan for mid in mids]
    asks = [mid + 0.5 if np.isfinite(mid) else np.nan for mid in mids]
    return pd.DataFrame(
        {
            "time_us": times,
            "source_time_us": times,
            "missingness": [not np.isfinite(mid) for mid in mids],
            "mid": mids,
            "bid": bids,
            "ask": asks,
        }
    )


class PrepareFeaturesTests(unittest.TestCase):
    def test_mean_and_scale_use_only_the_strictly_past_lookback(self) -> None:
        times = [0, 100_000, 200_000, 300_000, 400_000, 500_000]
        grid = make_grid(times, [10, 11, 12, 13, 20, 21])

        result = prepare_features(
            grid,
            lookback_us=300_000,
            train_start_us=0,
            train_end_us=1_000_000,
        )

        row = result.loc[result["time_us"] == 400_000].iloc[0]
        self.assertEqual(row["past_mid_mean_300ms"], 12.0)
        self.assertAlmostEqual(row["past_mid_std_300ms"], np.sqrt(2.0 / 3.0))
        self.assertEqual(row["deviation_from_past_mean_300ms"], 8.0)
        self.assertAlmostEqual(row["deviation_z"], 8.0 / np.sqrt(2.0 / 3.0))
        self.assertAlmostEqual(row["contrarian_signal"], -row["deviation_z"])
        self.assertTrue(np.isnan(result.loc[0, "deviation_z"]))

    def test_suffix_changes_cannot_change_prefix_features(self) -> None:
        rng = np.random.default_rng(44)
        times = list(range(0, 5_000_000, 100_000))
        raw_mids = rng.normal(100.0, 3.0, size=len(times))
        raw_mids[[4, 17, 31]] = np.nan

        for cutoff_index in (12, 24, 36):
            changed_mids = raw_mids.copy()
            changed_mids[cutoff_index:] += rng.normal(
                50.0, 5.0, size=len(changed_mids) - cutoff_index
            )
            base = prepare_features(
                make_grid(times, raw_mids.tolist()),
                lookback_us=500_000,
                train_start_us=0,
                train_end_us=6_000_000,
            )
            changed = prepare_features(
                make_grid(times, changed_mids.tolist()),
                lookback_us=500_000,
                train_start_us=0,
                train_end_us=6_000_000,
            )
            prefix = np.arange(len(times)) < cutoff_index
            for column in (
                "history_count_500ms",
                "past_mid_mean_500ms",
                "past_mid_std_500ms",
                "deviation_from_past_mean_500ms",
                "deviation_z",
                "contrarian_signal",
            ):
                np.testing.assert_array_equal(
                    base.loc[prefix, column].to_numpy(),
                    changed.loc[prefix, column].to_numpy(),
                )

    def test_rejects_future_sources_and_nonchronological_grid(self) -> None:
        future_source = make_grid([0, 100_000], [10, 11])
        future_source.loc[1, "source_time_us"] = 100_001
        with self.assertRaisesRegex(ValueError, "as-of"):
            prepare_features(
                future_source,
                lookback_us=100_000,
                train_start_us=0,
                train_end_us=1_000_000,
            )

        unordered = make_grid([0, 200_000, 100_000], [10, 12, 11])
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            prepare_features(
                unordered,
                lookback_us=100_000,
                train_start_us=0,
                train_end_us=1_000_000,
            )

    def test_rejects_rows_at_the_exclusive_train_end(self) -> None:
        grid = make_grid([0, 1_000_000], [10, 11])
        with self.assertRaisesRegex(ValueError, "inside the declared train interval"):
            prepare_features(
                grid,
                lookback_us=100_000,
                train_start_us=0,
                train_end_us=1_000_000,
            )


class ForwardTargetTests(unittest.TestCase):
    def test_targets_require_exact_future_timestamp_and_purge_split_end(self) -> None:
        grid = make_grid(
            [0, 100_000, 200_000, 300_000, 500_000, 600_000],
            [10, 11, 12, 13, 15, 16],
        )
        result = add_forward_targets(
            grid,
            horizons_us={"100ms": 100_000},
            train_start_us=0,
            train_end_us=700_000,
        )

        row_300 = result.loc[result["time_us"] == 300_000].iloc[0]
        self.assertTrue(np.isnan(row_300["target_delta_mid_100ms"]))
        row_500 = result.loc[result["time_us"] == 500_000].iloc[0]
        self.assertEqual(row_500["target_time_us_100ms"], 600_000)
        self.assertEqual(row_500["target_source_time_us_100ms"], 600_000)
        self.assertEqual(row_500["target_delta_mid_100ms"], 1)
        row_600 = result.loc[result["time_us"] == 600_000].iloc[0]
        self.assertEqual(row_600["target_time_us_100ms"], 700_000)
        self.assertTrue(np.isnan(row_600["target_delta_mid_100ms"]))


class BlockMetricsTests(unittest.TestCase):
    def test_metrics_keep_every_expected_block_and_report_missingness(self) -> None:
        analysis = pd.DataFrame(
            {
                "deviation_z": [-1.0, 1.0, np.nan, -2.0, 2.0, np.nan],
                "target_delta_mid_100ms": [1.0, -1.0, 1.0, -1.0, 1.0, 0.0],
                "spread_ticks": [1.0, 1.0, 2.0, 2.0, 2.0, np.nan],
            }
        )
        metrics = summarize_by_block(
            analysis,
            ["a", "a", "a", "b", "b", "b"],
            expected_blocks=["a", "b", "empty"],
            horizons_us={"100ms": 100},
        )

        self.assertEqual(metrics["block_id"].drop_duplicates().tolist(), ["a", "b", "empty"])
        block_a = metrics.loc[
            (metrics["block_id"] == "a") & (metrics["spread_group"] == "all")
        ].iloc[0]
        self.assertEqual(block_a["n_rows"], 3)
        self.assertEqual(block_a["n_feature"], 2)
        self.assertEqual(block_a["n_label"], 3)
        self.assertEqual(block_a["n_scored"], 2)
        self.assertAlmostEqual(block_a["feature_missing_rate"], 1.0 / 3.0)
        self.assertAlmostEqual(block_a["pearson_r"], 1.0)
        self.assertEqual(block_a["mean_signed_move"], 1.0)
        self.assertEqual(block_a["directional_hit_rate"], 1.0)
        self.assertEqual(block_a["zero_predictor_rmse"], 1.0)
        spread_a = metrics.loc[
            (metrics["block_id"] == "a")
            & (metrics["spread_group"] == "value")
            & (metrics["spread_ticks"] == 1.0)
        ].iloc[0]
        spread_b = metrics.loc[
            (metrics["block_id"] == "b")
            & (metrics["spread_group"] == "value")
            & (metrics["spread_ticks"] == 2.0)
        ].iloc[0]
        self.assertEqual(spread_a["mean_signed_move"], 1.0)
        self.assertEqual(spread_b["mean_signed_move"], -1.0)
        empty_block = metrics.loc[
            (metrics["block_id"] == "empty") & (metrics["spread_group"] == "all")
        ].iloc[0]
        self.assertEqual(empty_block["n_rows"], 0)
        self.assertTrue(np.isnan(empty_block["joint_missing_rate"]))


if __name__ == "__main__":
    unittest.main()
