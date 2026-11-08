import unittest

import numpy as np

from analysis import TRAIN_END_US, TRAIN_START_US, prepare_s12_grid


BLOCK_SPLIT_US = TRAIN_START_US + 3_000_000


def make_grid(row_count: int = 201) -> dict[str, np.ndarray]:
    timestamp_us = TRAIN_START_US + np.arange(row_count, dtype=np.int64) * 100_000
    mid = 10_000.0 + np.arange(row_count, dtype=np.float64) * 0.5
    mid_source_us = timestamp_us.copy()
    mid_missing = np.zeros(row_count, dtype=np.bool_)

    cumulative = np.zeros(row_count, dtype=np.int64)
    cumulative[timestamp_us >= TRAIN_START_US + 1_000_000] = 3
    cumulative[timestamp_us >= TRAIN_START_US + 5_000_000] = 10
    cumulative[timestamp_us >= TRAIN_START_US + 6_000_000] = 12
    trade_source_us = timestamp_us.copy()
    trade_missing = np.zeros(row_count, dtype=np.bool_)
    return {
        "timestamp_us": timestamp_us,
        "mid": mid,
        "mid_source_us": mid_source_us,
        "mid_missing": mid_missing,
        "market_market_signed_trade_volume_cumulative": cumulative,
        "market_market_trade_source_us": trade_source_us,
        "market_market_trade_missing": trade_missing,
    }


def blocks() -> list[tuple[str, int, int]]:
    return [
        ("train-a", TRAIN_START_US, BLOCK_SPLIT_US),
        ("train-b", BLOCK_SPLIT_US, TRAIN_END_US),
    ]


class PrepareS12GridTests(unittest.TestCase):
    def test_fixed_five_second_cumulative_difference(self) -> None:
        result = prepare_s12_grid(make_grid(), blocks())
        five_seconds = np.flatnonzero(result["timestamp_us"] == TRAIN_START_US + 5_000_000)[0]
        six_seconds = np.flatnonzero(result["timestamp_us"] == TRAIN_START_US + 6_000_000)[0]

        self.assertFalse(result["trade_flow_5s_missing"][five_seconds])
        self.assertEqual(result["trade_flow_5s_signed_volume"][five_seconds], 10)
        self.assertEqual(result["trade_flow_5s_start_us"][six_seconds], TRAIN_START_US + 1_000_000)
        self.assertEqual(result["trade_flow_5s_start_grid_us"][six_seconds], TRAIN_START_US + 1_000_000)
        self.assertEqual(result["trade_flow_5s_signed_volume"][six_seconds], 9)

    def test_warmup_missingness_and_horizon_labels(self) -> None:
        result = prepare_s12_grid(make_grid(), blocks())
        one_second = np.flatnonzero(result["timestamp_us"] == TRAIN_START_US + 1_000_000)[0]

        self.assertTrue(np.all(result["trade_flow_5s_missing"][:50]))
        self.assertFalse(result["mid_change_100ms_missing"][one_second])
        self.assertFalse(result["mid_change_1s_missing"][one_second])
        self.assertEqual(result["mid_change_100ms"][one_second], 0.5)
        self.assertEqual(result["mid_change_1s"][one_second], 5.0)
        self.assertTrue(result["mid_change_5s_missing"][one_second])

    def test_target_labels_do_not_cross_analysis_block_end(self) -> None:
        result = prepare_s12_grid(make_grid(), blocks())
        before_edge = np.flatnonzero(result["timestamp_us"] == BLOCK_SPLIT_US - 100_000)[0]
        at_edge = np.flatnonzero(result["timestamp_us"] == BLOCK_SPLIT_US)[0]

        self.assertTrue(result["mid_change_100ms_missing"][before_edge])
        self.assertEqual(result["block_id"][at_edge], "train-b")
        self.assertFalse(result["mid_change_100ms_missing"][at_edge])

    def test_feature_is_independent_of_later_cumulative_values(self) -> None:
        original = make_grid()
        changed = make_grid()
        sample_time = TRAIN_START_US + 5_000_000
        changed["market_market_signed_trade_volume_cumulative"][
            changed["timestamp_us"] > sample_time
        ] += 1_000

        original_result = prepare_s12_grid(original, blocks())
        changed_result = prepare_s12_grid(changed, blocks())
        sample = np.flatnonzero(original_result["timestamp_us"] == sample_time)[0]
        self.assertEqual(
            original_result["trade_flow_5s_signed_volume"][sample],
            changed_result["trade_flow_5s_signed_volume"][sample],
        )

    def test_cumulative_offset_does_not_change_flow(self) -> None:
        original = make_grid()
        offset = make_grid()
        offset["market_market_signed_trade_volume_cumulative"] += 500

        original_result = prepare_s12_grid(original, blocks())
        offset_result = prepare_s12_grid(offset, blocks())
        np.testing.assert_array_equal(
            original_result["trade_flow_5s_signed_volume"],
            offset_result["trade_flow_5s_signed_volume"],
        )
        np.testing.assert_array_equal(
            original_result["trade_flow_5s_missing"],
            offset_result["trade_flow_5s_missing"],
        )

    def test_requires_market_market_cumulative_schema(self) -> None:
        grid = make_grid()
        grid["signed_trade_volume_cumulative"] = grid.pop(
            "market_market_signed_trade_volume_cumulative"
        )

        with self.assertRaisesRegex(ValueError, "market_market_signed_trade_volume_cumulative"):
            prepare_s12_grid(grid, blocks())

    def test_future_source_timestamp_is_rejected(self) -> None:
        grid = make_grid()
        grid["market_market_trade_source_us"][20] = grid["timestamp_us"][20] + 1

        with self.assertRaisesRegex(ValueError, "later than its as-of timestamp"):
            prepare_s12_grid(grid, blocks())

    def test_locked_train_suffix_is_rejected(self) -> None:
        grid = make_grid()
        grid["timestamp_us"][-1] = TRAIN_END_US

        with self.assertRaisesRegex(ValueError, "inside the locked train interval"):
            prepare_s12_grid(grid, blocks())

    def test_missing_trade_source_masks_flow(self) -> None:
        grid = make_grid()
        grid["market_market_trade_missing"][50] = True
        timestamp = TRAIN_START_US + 5_000_000

        result = prepare_s12_grid(grid, blocks())
        sample = np.flatnonzero(result["timestamp_us"] == timestamp)[0]
        self.assertTrue(result["trade_flow_5s_missing"][sample])


if __name__ == "__main__":
    unittest.main()
