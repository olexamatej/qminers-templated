from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from analysis import TRAIN_START_US, analyze


class EquityBlockAnalysisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.pnl_path = self.root / "pnl.csv"
        self.outcome_path = self.root / "outcome.json"
        self.fills_path = self.root / "fills.csv"
        self._write_pnl()
        self._write_fills()
        self._write_outcome()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _write_pnl(self) -> None:
        rows = [
            (TRAIN_START_US, 0),
            (2_400_000_000, 10),
            (4_800_000_000, 4),
            (7_199_999_000, 8),
        ]
        with self.pnl_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["timestamp_us", "elapsed_s", "pnl"])
            for timestamp_us, pnl in rows:
                writer.writerow([timestamp_us, (timestamp_us - TRAIN_START_US) / 1_000_000, pnl])

    def _write_fills(self) -> None:
        rows = [
            (1_000_000, "o1", "B", 100, 2, -200, 2),
            (2_400_000_000, "o2", "A", 110, 1, -90, 1),
            (2_500_000_000, "o3", "A", 120, 3, 270, -2),
            (4_800_000_000, "o4", "B", 130, 1, 140, -1),
            (7_199_999_000, "o5", "B", 140, 2, -140, 1),
            (7_200_002_000, "o6", "A", 150, 1, 10, 0),
        ]
        with self.fills_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["timestamp_us", "order_id", "side", "price", "quantity", "cash", "inventory"])
            writer.writerows(rows)

    def _write_outcome(self, *, pnl: int = 8, cash: int = 10, inventory: int = 0) -> None:
        self.outcome_path.write_text(json.dumps({
            "last_market_event_us": 7_199_999_000,
            "actual_end_us": 7_200_004_000,
            "metrics": {"pnl": pnl, "cash": cash, "inventory": inventory},
        }), encoding="utf-8")

    def test_reports_separate_contributions_and_correct_worst_block(self) -> None:
        report = analyze(self.pnl_path, self.outcome_path, self.fills_path)

        self.assertEqual([block["contribution_pnl"] for block in report["blocks"]], [10, -6, 4])
        self.assertEqual(report["worst_pnl_contribution_block"], "train_2")
        self.assertEqual(
            sum(block["contribution_pnl"] for block in report["blocks"]),
            report["terminal"]["pnl"] - report["blocks"][0]["start_pnl"],
        )
        self.assertFalse(report["accounts_summed"])
        self.assertNotIn("total_pnl", report)

    def test_preserves_actual_post_drain_valuation_coordinate(self) -> None:
        report = analyze(self.pnl_path, self.outcome_path, self.fills_path)

        self.assertEqual(report["terminal"]["curve_timestamp_us"], 7_199_999_000)
        self.assertEqual(report["terminal"]["valuation_coordinate_us"], 7_200_004_000)
        self.assertEqual(report["terminal"]["eof_drain_us"], 5_000)
        self.assertEqual(report["terminal"]["post_split_drain_us"], 4_000)
        self.assertEqual(report["blocks"][2]["valuation_coordinate_us"], 7_200_004_000)

    def test_optional_ledger_assigns_boundary_and_eof_drain_fills(self) -> None:
        report = analyze(self.pnl_path, self.outcome_path, self.fills_path)
        fills = [block["fills"] for block in report["blocks"]]

        self.assertEqual([block["fill_event_count"] for block in fills], [1, 2, 3])
        self.assertEqual([block["traded_volume"] for block in fills], [2, 4, 4])
        self.assertEqual(fills[2]["post_window_drain_fill_events"], 1)
        self.assertEqual(fills[2]["end_inventory"], 0)
        self.assertAlmostEqual(fills[2]["exposure_duration_s"], 2_400.004)
        self.assertAlmostEqual(fills[2]["exposure_lot_seconds"], 2_400.002)
        self.assertEqual(report["worst_exposure_block"], "train_1")

    def test_missing_ledger_is_marked_missing_not_zero(self) -> None:
        report = analyze(self.pnl_path, self.outcome_path)

        self.assertFalse(report["source"]["fill_ledger_available"])
        self.assertIsNone(report["worst_exposure_block"])
        self.assertTrue(all(block["fills"] is None for block in report["blocks"]))

    def test_rejects_a_terminal_curve_that_disagrees_with_outcome(self) -> None:
        self._write_outcome(pnl=9)

        with self.assertRaisesRegex(ValueError, "terminal value does not match"):
            analyze(self.pnl_path, self.outcome_path)

    def test_rejects_fill_ledger_accounting_mismatch(self) -> None:
        content = self.fills_path.read_text(encoding="utf-8").replace("-200,2", "-201,2", 1)
        self.fills_path.write_text(content, encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "cumulative cash/inventory"):
            analyze(self.pnl_path, self.outcome_path, self.fills_path)

    def test_final_block_ends_at_actual_eof_instead_of_split_boundary(self) -> None:
        self._write_outcome()
        self.outcome_path.write_text(json.dumps({
            "last_market_event_us": 7_199_999_000,
            "actual_end_us": 7_199_999_000,
            "metrics": {"pnl": 8, "cash": 0, "inventory": 0},
        }), encoding="utf-8")
        self.fills_path.write_text(
            "timestamp_us,order_id,side,price,quantity,cash,inventory\n",
            encoding="utf-8",
        )

        report = analyze(self.pnl_path, self.outcome_path, self.fills_path)

        self.assertAlmostEqual(report["blocks"][2]["fills"]["exposure_duration_s"], 2_399.999)


if __name__ == "__main__":
    unittest.main()
