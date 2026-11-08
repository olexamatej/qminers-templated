from __future__ import annotations

import unittest

from analysis import aggregate_event_study


def grid_row(grid_time_us: int, mid: float, *, source_time_us: int | None = None) -> dict[str, object]:
    return {
        "grid_time_us": grid_time_us,
        "source_time_us": grid_time_us if source_time_us is None else source_time_us,
        "is_missing": False,
        "mid": mid,
    }


def impulse(
    impulse_id: str,
    event_time_us: int,
    side: str,
    executed_quantity: int,
) -> dict[str, object]:
    return {
        "impulse_id": impulse_id,
        "event_time_us": event_time_us,
        "aggressor_side": side,
        "executed_quantity": executed_quantity,
    }


class EventStudyTests(unittest.TestCase):
    def test_latest_missing_post_grid_does_not_reuse_an_older_valid_price(self):
        rows = [grid_row(0, 100), grid_row(100, 101),
                {'grid_time_us': 200, 'source_time_us': 200, 'mid': None, 'is_missing': True}]
        result = aggregate_event_study(rows, [impulse('gap', 100, 'buy', 1)],
                                       horizons_us={'test': 100}, train_start_us=0, train_end_us=300)
        summary = result['horizons']['test']
        self.assertEqual(summary['eligible_events'], 0)
        self.assertEqual(summary['excluded_events']['missing_post_mid'], 1)

    def test_optional_block_purge_rejects_crossing_nominal_target_with_stale_source(self):
        grid = [grid_row(0, 100), grid_row(90, 101), grid_row(110, 102, source_time_us=95)]
        kwargs = dict(horizons_us={'test': 20}, train_start_us=0, train_end_us=200, block_us=100)
        events = [impulse('cross', 90, 'buy', 1)]
        self.assertEqual(aggregate_event_study(grid, events, **kwargs)['horizons']['test']['eligible_events'], 1)
        summary = aggregate_event_study(grid, events, purge_block_boundaries=True, **kwargs)['horizons']['test']
        self.assertEqual(summary['eligible_events'], 0)
        self.assertEqual(summary['excluded_events']['boundary_purged'], 1)

    def test_defaults_cover_the_three_registered_horizons(self) -> None:
        result = aggregate_event_study(
            [grid_row(0, 100)],
            [],
            train_start_us=0,
            train_end_us=10_000_000,
        )
        self.assertEqual(
            {name: value["horizon_us"] for name, value in result["horizons"].items()},
            {"100ms": 100_000, "1s": 1_000_000, "5s": 5_000_000},
        )

    def test_one_insert_is_one_event_and_quantity_weighting_is_separate(self) -> None:
        result = aggregate_event_study(
            [grid_row(0, 100), grid_row(100, 102), grid_row(200, 104), grid_row(300, 110)],
            [impulse("insert-a", 100, "buy", 1), impulse("insert-b", 200, "buy", 9)],
            horizons_us={"test": 100},
            train_start_us=0,
            train_end_us=400,
        )
        summary = result["horizons"]["test"]
        self.assertEqual(summary["eligible_events"], 2)
        self.assertEqual(summary["event_weighted"]["n_events"], 2)
        self.assertEqual(summary["event_weighted"]["mean_signed_markout"], 6.0)
        self.assertEqual(
            summary["executed_quantity_weighted"]["mean_signed_markout"], 7.6
        )
        self.assertEqual(summary["executed_quantity_weighted"]["total_executed_quantity"], 10)

    def test_pre_mid_strictly_excludes_same_time_source_and_post_has_no_future_row(self) -> None:
        result = aggregate_event_study(
            [grid_row(0, 100), grid_row(100, 900), grid_row(200, 102), grid_row(300, 999)],
            [impulse("insert-a", 100, "buy", 1)],
            horizons_us={"test": 100},
            train_start_us=0,
            train_end_us=400,
        )
        observation = result["horizons"]["test"]["observations"][0]
        self.assertEqual(observation["pre_mid"], 100.0)
        self.assertEqual(observation["post_mid"], 102.0)
        self.assertEqual(observation["post_source_time_us"], 200)
        self.assertLessEqual(observation["post_source_time_us"], observation["target_time_us"])

    def test_future_grid_row_is_not_backfilled_into_earlier_horizon(self) -> None:
        result = aggregate_event_study(
            [grid_row(0, 100), grid_row(100, 101), grid_row(150, 999)],
            [impulse("insert-a", 100, "buy", 1)],
            horizons_us={"test": 25},
            train_start_us=0,
            train_end_us=200,
        )
        summary = result["horizons"]["test"]
        self.assertEqual(summary["eligible_events"], 1)
        observation = summary["observations"][0]
        self.assertEqual(observation["post_source_time_us"], 100)
        self.assertLessEqual(observation["post_source_time_us"], 125)
        self.assertEqual(observation["post_mid"], 101.0)

    def test_horizon_touching_train_end_is_purged(self) -> None:
        result = aggregate_event_study(
            [grid_row(0, 100), grid_row(100, 102), grid_row(200, 104)],
            [impulse("insert-a", 100, "buy", 1)],
            horizons_us={"test": 100},
            train_start_us=0,
            train_end_us=200,
        )
        summary = result["horizons"]["test"]
        self.assertEqual(summary["eligible_events"], 0)
        self.assertEqual(summary["excluded_events"]["boundary_purged"], 1)
        self.assertIsNone(summary["event_weighted"]["mean_signed_markout"])

    def test_standard_error_uses_equal_weighted_60_second_block_means(self) -> None:
        result = aggregate_event_study(
            [
                grid_row(0, 100),
                grid_row(100, 100),
                grid_row(101, 102),
                grid_row(200, 102),
                grid_row(201, 106),
                grid_row(60_000_100, 106),
                grid_row(60_000_101, 116),
            ],
            [
                impulse("a", 100, "buy", 1),
                impulse("b", 200, "buy", 1),
                impulse("c", 60_000_100, "buy", 1),
            ],
            horizons_us={"test": 1},
            train_start_us=0,
            train_end_us=60_000_200,
        )
        summary = result["horizons"]["test"]["event_weighted"]
        self.assertEqual(summary["n_events"], 3)
        self.assertEqual(summary["n_60s_blocks"], 2)
        self.assertAlmostEqual(summary["block_standard_error"], 3.5)

    def test_missing_pre_mark_is_reported(self) -> None:
        missing = {
            "grid_time_us": 0,
            "source_time_us": None,
            "is_missing": True,
            "mid": None,
        }
        result = aggregate_event_study(
            [missing],
            [impulse("insert-a", 10, "buy", 1)],
            horizons_us={"test": 5},
            train_start_us=0,
            train_end_us=100,
        )
        summary = result["horizons"]["test"]
        self.assertEqual(summary["excluded_events"]["missing_pre_mid"], 1)
        self.assertEqual(summary["eligible_events"], 0)

    def test_missing_post_mark_is_reported_instead_of_reusing_pre_mid(self) -> None:
        result = aggregate_event_study(
            [
                grid_row(0, 100),
                {
                    "grid_time_us": 15,
                    "source_time_us": None,
                    "is_missing": True,
                    "mid": None,
                },
            ],
            [impulse("insert-a", 10, "buy", 1)],
            horizons_us={"test": 5},
            train_start_us=0,
            train_end_us=100,
        )
        summary = result["horizons"]["test"]
        self.assertEqual(summary["excluded_events"]["missing_post_mid"], 1)
        self.assertEqual(summary["eligible_events"], 0)

    def test_duplicate_impulse_ids_are_rejected_to_avoid_fill_expansion(self) -> None:
        with self.assertRaisesRegex(ValueError, "aggregate fills per insert"):
            aggregate_event_study(
                [grid_row(0, 100), grid_row(100, 101)],
                [impulse("same", 10, "buy", 1), impulse("same", 10, "buy", 1)],
                horizons_us={"test": 5},
                train_start_us=0,
                train_end_us=100,
            )

    def test_grid_cannot_claim_a_source_after_its_asof_time(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be later"):
            aggregate_event_study(
                [{"grid_time_us": 0, "source_time_us": 1, "is_missing": False, "mid": 100}],
                [impulse("a", 10, "buy", 1)],
                horizons_us={"test": 1},
                train_start_us=0,
                train_end_us=100,
            )


if __name__ == "__main__":
    unittest.main()
