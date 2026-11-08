import json
import subprocess
import sys
import unittest

import test_experiments as fixtures
from experiment_tools.runner import run_candidate
from experiment_tools.store import digest, read_json
from explorer.data.clock import to_timestamp_us
from explorer.data.loader import load_metadata, load_view
from explorer.data.orderbook import get_book_at
from explorer.main import build_app


class ExplorerRuns(unittest.TestCase):
    setUp = fixtures.Experiments.setUp
    register = fixtures.Experiments.register
    run_train = fixtures.Experiments.run_train
    outcome = fixtures.Experiments.outcome

    def test_runner_metadata_clock_book_prefix_and_real_app_responses(self):
        self.strategy.write_text('from simulator.strategy import BaseStrategy\n'
            'from simulator.models import OrderRequest,Side,OrderType\n'
            'class Strategy(BaseStrategy):\n'
            ' def __init__(self):\n  super().__init__()\n  self.sent=False\n'
            ' def on_order_book_change(self,snapshot,trades):\n'
            '  if snapshot.asks and not self.sent:\n'
            '   self.sent=True\n'
            '   self.send_order(OrderRequest(side=Side.BUY,price=101,quantity=2,order_type=OrderType.IOC))\n')
        self.register()
        train = self.run_train()
        run = run_candidate(self.store, attribution=fixtures.ATTRIBUTION, parent=train, split='validation')
        self.assertEqual(self.outcome(run)['status'], 'completed')
        logs = self.root / 'logs/experiments' / run
        original = digest(logs / 'metadata.json')
        view = load_view(logs)
        self.assertEqual(view['origin_us'], 1000000)
        self.assertEqual(view['metadata']['trader_class'], 'Strategy')
        self.assertEqual(view['metadata']['latency'], .005)
        self.assertEqual(view['pnl']['elapsed_s'].iloc[0], 0)
        self.assertEqual(view['best_quotes']['elapsed_s'].iloc[0], 0)
        self.assertEqual(view['best_quotes']['best_bid'].iloc[0], 99)
        self.assertEqual(view['deltas']['timestamp_us'].min(), 0)
        self.assertEqual(view['events']['timestamp_us'].min(), 1000000)
        self.assertAlmostEqual(view['trades']['elapsed_s'].iloc[0], .005)
        self.assertEqual(to_timestamp_us(.005, view['origin_us']), 1005000)
        self.assertFalse(get_book_at(view['deltas'], 1000000).empty)
        self.assertEqual(view['pnl']['pnl'].iloc[-1], -4)
        client = build_app(logs).server.test_client()
        self.assertEqual(client.get('/').status_code, 200)
        layout = client.get('/_dash-layout')
        self.assertEqual(layout.status_code, 200)
        self.assertIn('experiment runner', layout.get_data(as_text=True))
        self.assertEqual(client.get('/_dash-dependencies').status_code, 200)
        self.assertEqual(digest(logs / 'metadata.json'), original)
        archived = load_metadata(self.store.run_dir(run))
        self.assertEqual(archived['time_origin_us'], 1000000)
        self.assertEqual(archived['trader_class'], 'Strategy')

    def test_original_cli_logs_still_load_without_rewriting_metadata(self):
        logs = self.root / 'legacy'
        result = subprocess.run([sys.executable, '-m', 'simulator.main', '--strategy', str(self.strategy),
                                 '--backtest', str(self.tape), '--log-dir', str(logs)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        metadata = read_json(logs / 'metadata.json')
        self.assertEqual(load_metadata(logs), metadata)
        view = load_view(logs)
        self.assertEqual(view['origin_us'], 0)
        self.assertEqual(view['pnl']['elapsed_s'].iloc[0], 0)
        self.assertEqual(build_app(logs).server.test_client().get('/_dash-layout').status_code, 200)


if __name__ == '__main__':
    unittest.main()
