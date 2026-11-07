import csv
import tempfile
import unittest
from pathlib import Path

from tools.build_crypto_backtest import EXCHANGE_SPECS, Market, price, scaled


class CryptoBacktestTest(unittest.TestCase):
    def test_exchange_scale_uses_exact_price_grid(self):
        self.assertEqual(price('104650', EXCHANGE_SPECS['btcusd']['tick_per_usd']), 104650)
        self.assertEqual(price('2529.1', EXCHANGE_SPECS['ethusd']['tick_per_usd']), 25291)
        with self.assertRaises(ValueError):
            price('2529.01', EXCHANGE_SPECS['ethusd']['tick_per_usd'])

    def test_buffered_delete_after_snapshot_exchange_time(self):
        with tempfile.TemporaryDirectory() as directory:
            market = Market('btcusd', Path(directory))
            market.event(1_400_000, {'event': 'order_deleted', 'data': {'id': 1, 'microtimestamp': '1400000'}})
            market.event(1_500_000, {'event': 'snapshot', 'data': {'microtimestamp': '1200000', 'bids': [['10', '1', '1']], 'asks': []}})
            self.assertNotIn('m1', market.book)

    def test_trade_is_not_replayed_again_when_delayed_aggressor_arrives(self):
        with tempfile.TemporaryDirectory() as directory:
            market = Market('btcusd', Path(directory))
            market.event(0, {'event': 'snapshot', 'data': {'microtimestamp': '0', 'bids': [], 'asks': [['10', '1', '1']]}})
            trade = {'type': 0, 'sell_order_id': 1, 'buy_order_id': 2, 'amount_str': '0.1', 'price_str': '10'}
            market.event(60_000_000, {'event': 'trade', 'data': trade})
            market.event(60_000_001, {'event': 'order_created', 'data': {'id': 2, 'order_type': 0, 'amount_str': '0.1', 'price_str': '10'}})
            market.event(60_000_002, {'event': 'order_deleted', 'data': {'id': 2}})
            market.file.close()
            with market.path.open(newline='') as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([(r['OrderId'], r['Lifespan']) for r in rows], [('m1', 'G'), ('t1', 'F')])
            self.assertEqual(market.counts['represented_trades'], 1)
            self.assertEqual(scaled('0.00000199', 1_000_000), 1)


if __name__ == '__main__':
    unittest.main()
