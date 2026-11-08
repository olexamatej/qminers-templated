import unittest

from analysis import (
    BLOCK_IDS,
    FEATURE_FIELDS,
    TRAIN_END_US,
    analyze_grid,
)


def make_row(grid_time_us, mid, *, source_time_us=None, missing=()):
    missing = set(missing)
    row = {
        "grid_time_us": grid_time_us,
        "source_time_us": grid_time_us if source_time_us is None else source_time_us,
    }
    for feature in FEATURE_FIELDS:
        row[feature] = None if feature in missing else (mid if feature == "mid" else 1.0)
    row["missingness"] = {feature: feature in missing for feature in FEATURE_FIELDS}
    return row


class CausalGridAnalysisTests(unittest.TestCase):
    def test_returns_and_acf_use_exact_targets_and_report_pair_counts(self):
        rows = [
            make_row(100_000 + index * 100_000, 100.0 * (1.01**index))
            for index in range(53)
        ]

        result = analyze_grid(rows)
        by_horizon = result["returns"]

        self.assertEqual(by_horizon["100000"]["label_count"], 52)
        self.assertAlmostEqual(by_horizon["100000"]["mean_simple_return"], 0.01)
        self.assertEqual(by_horizon["1000000"]["label_count"], 43)
        self.assertEqual(by_horizon["5000000"]["label_count"], 3)
        self.assertEqual(
            by_horizon["100000"]["acf_within_time_blocks"][0]["pair_count"], 51
        )
        self.assertFalse(result["annualized"])
        self.assertEqual(result["acf_definition"]["independent_event_claim"], False)

    def test_source_after_grid_is_rejected(self):
        row = make_row(100_000, 100.0, source_time_us=100_001)
        with self.assertRaisesRegex(ValueError, "source_time_us exceeds grid_time_us"):
            analyze_grid([row])

    def test_prefix_source_is_allowed_but_train_suffix_is_rejected(self):
        prefix_sourced = make_row(100_000, 100.0, source_time_us=8_000)
        result = analyze_grid([prefix_sourced])
        self.assertEqual(result["grid_rows"], 1)

        with self.assertRaisesRegex(ValueError, "outside locked train interval"):
            analyze_grid([make_row(TRAIN_END_US, 101.0)])

    def test_labels_at_block_and_train_boundaries_are_purged(self):
        rows = [
            make_row(2_399_900_000, 100.0),
            make_row(4_799_900_000, 100.0),
            make_row(7_199_900_000, 100.0),
        ]

        result = analyze_grid(rows)
        first = result["blocks"][0]["dropped_labels"]["100000"]
        second = result["blocks"][1]["dropped_labels"]["100000"]
        third = result["blocks"][2]["dropped_labels"]["100000"]
        self.assertEqual(first["purged_cross_block_or_train_end"], 1)
        self.assertEqual(second["purged_cross_block_or_train_end"], 1)
        self.assertEqual(third["purged_cross_block_or_train_end"], 1)
        self.assertEqual(result["blocks"][2]["end_us_exclusive"], TRAIN_END_US)
        self.assertEqual([block["block_id"] for block in result["blocks"]], list(BLOCK_IDS))

    def test_missingness_is_reported_without_backfill(self):
        rows = [
            make_row(100_000, 100.0),
            make_row(200_000, None, missing=("mid",)),
            make_row(300_000, 102.0),
        ]

        result = analyze_grid(rows)
        mid_missing = result["missingness"]["fields"]["mid"]
        self.assertEqual(mid_missing["missing_rows"], 1)
        self.assertEqual(mid_missing["observed_rows"], 2)
        self.assertEqual(result["returns"]["100000"]["label_count"], 0)
        self.assertEqual(
            result["blocks"][0]["dropped_labels"]["100000"]["missing_mid"], 2
        )

    def test_missingness_flag_must_match_value_and_input_order_is_preserved(self):
        inconsistent = make_row(100_000, 100.0)
        inconsistent["missingness"]["mid"] = True
        with self.assertRaisesRegex(ValueError, "disagrees"):
            analyze_grid([inconsistent])

        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            analyze_grid([make_row(200_000, 101.0), make_row(100_000, 100.0)])


if __name__ == "__main__":
    unittest.main()
