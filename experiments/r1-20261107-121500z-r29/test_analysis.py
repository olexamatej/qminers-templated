import csv
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from analysis import fee_stress_summary, read_tracker_fills


class FeeStressSummaryTests(unittest.TestCase):
    def test_charges_all_buy_and_sell_lots_at_each_hypothetical_rate(self):
        result = fee_stress_summary(
            [
                {"side": "buy", "filled_lots": 2},
                {"side": "sell", "filled_lots": 3},
            ],
            baseline_pnl=Decimal("12.5"),
            engine_explicit_fee_per_lot=Decimal("0"),
        )

        self.assertEqual(result["filled_lots_by_side"], {"buy": 2, "sell": 3})
        self.assertEqual(result["total_filled_lots"], 5)
        self.assertEqual(
            result["scenarios"],
            [
                {
                    "hypothetical_fee_per_lot": "0",
                    "additional_fees": "0",
                    "delta_from_baseline": "0",
                    "stressed_pnl": "12.5",
                },
                {
                    "hypothetical_fee_per_lot": "0.1",
                    "additional_fees": "0.5",
                    "delta_from_baseline": "-0.5",
                    "stressed_pnl": "12",
                },
                {
                    "hypothetical_fee_per_lot": "0.5",
                    "additional_fees": "2.5",
                    "delta_from_baseline": "-2.5",
                    "stressed_pnl": "10",
                },
            ],
        )

    def test_zero_fee_scenario_preserves_negative_baseline(self):
        result = fee_stress_summary(
            [{"side": "sell", "filled_lots": 1}],
            baseline_pnl="-3.25",
            engine_explicit_fee_per_lot="0.00",
        )

        self.assertEqual(result["scenarios"][0]["stressed_pnl"], "-3.25")

    def test_empty_ledger_has_no_hypothetical_cost(self):
        result = fee_stress_summary([], baseline_pnl=4, engine_explicit_fee_per_lot=0)

        self.assertEqual(result["match_count"], 0)
        self.assertEqual(result["total_filled_lots"], 0)
        self.assertEqual([row["stressed_pnl"] for row in result["scenarios"]], ["4", "4", "4"])

    def test_requires_explicit_zero_engine_fees(self):
        with self.assertRaisesRegex(ValueError, "must be zero"):
            fee_stress_summary(
                [{"side": "buy", "filled_lots": 1}],
                baseline_pnl=0,
                engine_explicit_fee_per_lot="0.1",
            )

    def test_rejects_invalid_fill_rows(self):
        invalid_rows = (
            {"side": "bid", "filled_lots": 1},
            {"side": "buy", "filled_lots": 0},
            {"side": "sell", "filled_lots": -1},
            {"side": "buy", "filled_lots": 1.5},
            {"side": "buy"},
        )
        for row in invalid_rows:
            with self.subTest(row=row), self.assertRaises(ValueError):
                fee_stress_summary([row], baseline_pnl=0, engine_explicit_fee_per_lot=0)


class TrackerFillAdapterTests(unittest.TestCase):
    def test_maps_tracker_side_and_quantity_to_fee_lots(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fills.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["timestamp_us", "side", "quantity"])
                writer.writerow(["100", "B", "2"])
                writer.writerow(["200", "A", "3"])

            self.assertEqual(
                read_tracker_fills(path),
                [
                    {"side": "buy", "filled_lots": 2},
                    {"side": "sell", "filled_lots": 3},
                ],
            )

    def test_rejects_tracker_side_outside_physical_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fills.csv"
            path.write_text("side,quantity\nBUY,1\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "side must be 'B' or 'A'"):
                read_tracker_fills(path)


if __name__ == "__main__":
    unittest.main()
