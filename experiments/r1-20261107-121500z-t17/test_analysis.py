"""T17 preparation checks against the real simulator and a synthetic tape."""

import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from analysis import assert_no_trade_result
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig


HEADER = ["Time", "Operation", "OrderId", "Side", "Volume", "Price", "Lifespan"]
STRATEGY_PATH = Path(__file__).with_name("strategy.py")


class NoTradePreparation(unittest.TestCase):
    def test_template_stays_flat_on_synthetic_engine_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            tape = Path(directory) / "synthetic.csv"
            with tape.open("w", newline="") as output:
                writer = csv.writer(output)
                writer.writerow(HEADER)
                writer.writerows(
                    [
                        [0, "Insert", "bid", "B", 3, 99, "G"],
                        [0.001, "Insert", "ask", "A", 4, 101, "G"],
                        [0.002, "Insert", "market-buy", "B", 2, 101, "F"],
                        [0.003, "Cancel", "bid", "", "", "", ""],
                        [0.004, "Insert", "bid-later", "B", 2, 98, "G"],
                    ]
                )

            strategy = load_strategy_from_file(STRATEGY_PATH)
            public_callback = Mock(wraps=strategy.on_order_book_change)
            private_callback = Mock(wraps=strategy.on_private_order_update)
            strategy.on_order_book_change = public_callback
            strategy.on_private_order_update = private_callback
            simulator = ExchangeSimulator(
                strategy,
                SimulationConfig(
                    order_accept_delay_ms=5,
                    public_depth=20,
                    max_position=100,
                    max_potential_position=1000,
                    position_breach_penalty_per_second=10_000,
                ),
            )

            result = simulator.run(tape)

        account = assert_no_trade_result(result)
        self.assertEqual(
            account,
            {
                "cash": 0.0,
                "inventory": 0,
                "pnl": 0.0,
                "breach_penalty": 0.0,
                "fills": 0,
                "traded_volume": 0,
            },
        )
        self.assertEqual(public_callback.call_count, 5)
        self.assertTrue(any(call.args[1] for call in public_callback.call_args_list))
        private_callback.assert_not_called()

    def test_summary_requires_complete_zero_account_and_rejects_nonzero_values(self):
        complete = {
            "cash": 0,
            "inventory": 0,
            "pnl": 0,
            "breach_penalty": 0,
            "fills": 0,
            "traded_volume": 0,
        }
        self.assertEqual(assert_no_trade_result(complete), complete)
        with self.assertRaisesRegex(ValueError, "missing required account fields"):
            assert_no_trade_result({"cash": 0})
        for field in complete:
            with self.subTest(field=field), self.assertRaisesRegex(AssertionError, field):
                assert_no_trade_result({**complete, field: 1})


if __name__ == "__main__":
    unittest.main()
