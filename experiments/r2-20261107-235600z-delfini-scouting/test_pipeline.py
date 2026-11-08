"""Focused regression checks for the scouting data boundaries."""
import unittest
from unittest.mock import patch

import numpy as np

from collect_public import normalized_event, time_to_us
from private_chain import reconstruct_book, reconstruct_trades


class TapeParsingTests(unittest.TestCase):
    def test_microseconds_and_cancel_blanks(self):
        self.assertEqual(time_to_us('0.000067'), 67)
        self.assertEqual(time_to_us('5999.996013'), 5_999_996_013)
        event = normalized_event(['0.086277', 'Cancel', '1000005', '', '', '', ''])
        self.assertEqual(event, (86277, 'Cancel', 1000005, '', None, None, ''))
        with self.assertRaises(ValueError):
            normalized_event(['0.086277', 'Cancel', '1000005', 'B', '', '', ''])

    def test_insert_keeps_lifespan_and_family(self):
        event = normalized_event(['0.000067', 'Insert', '1000001', 'A', '3', '10001', 'G'])
        self.assertEqual(event, (67, 'Insert', 1000001, 'A', 3, 10001, 'G'))


class PrivateGridTests(unittest.TestCase):
    def test_origin_and_first_event_state(self):
        header = ['timestamp_us', 'side', 'price', 'owner', 'qty_diff']
        data = [
            {'timestamp_us': '5369', 'side': 'B', 'price': '9999', 'owner': 'market', 'qty_diff': '16'},
            {'timestamp_us': '6667', 'side': 'A', 'price': '10002', 'owner': 'market', 'qty_diff': '40'},
        ]
        with patch('private_chain.rows', return_value=iter([header, *data])):
            result = reconstruct_book(object(), np.asarray([0, 25_000_000], dtype=np.int64))
        self.assertEqual(result['origin_us'], 5369)
        self.assertEqual(result['arrays']['source_t_us'][0], 5369)
        self.assertEqual(result['arrays']['bid'][0], 9999)
        self.assertTrue(np.isnan(result['arrays']['ask'][0]))
        self.assertEqual(result['arrays']['mid'][1], 10000.5)
        self.assertEqual(result['errors'], [])

    def test_trade_belongs_to_first_grid_at_or_after_trade(self):
        grid = np.asarray([0, 1000, 2000], dtype=np.int64)
        header = ['timestamp_us', 'price', 'taker_side', 'quantity', 'taker_order_id',
                  'maker_order_id', 'taker_owner', 'maker_owner']
        data = [{'timestamp_us': '1500', 'price': '99', 'taker_side': 'B', 'quantity': '5',
                 'taker_order_id': 'u1', 'maker_order_id': 'm1',
                 'taker_owner': 'user', 'maker_owner': 'market'}]
        with patch('private_chain.rows', return_value=iter([header, *data])):
            result = reconstruct_trades(object(), grid, 0)
        self.assertEqual(result['aggressive_buy_lots'].tolist(), [0, 0, 5])
        self.assertEqual(result['own_inventory_delta'].tolist(), [0, 0, 5])
        self.assertEqual(result['own_cash_delta'].tolist(), [0, 0, -495])
        self.assertEqual(result['errors'], [])

    def test_disjoint_window_does_not_leak_to_prior_window(self):
        grid = np.asarray([0, 1000, 1_000_000, 1_001_000], dtype=np.int64)
        header = ['timestamp_us', 'price', 'taker_side', 'quantity', 'taker_order_id',
                  'maker_order_id', 'taker_owner', 'maker_owner']
        data = [{'timestamp_us': '500000', 'price': '99', 'taker_side': 'A', 'quantity': '7',
                 'taker_order_id': 'u1', 'maker_order_id': 'm1',
                 'taker_owner': 'user', 'maker_owner': 'market'}]
        with patch('private_chain.rows', return_value=iter([header, *data])):
            result = reconstruct_trades(object(), grid, 0)
        self.assertEqual(result['aggressive_sell_lots'].tolist(), [0, 0, 7, 0])
        self.assertEqual(result['own_inventory_delta'].tolist(), [0, 0, -7, -7])
        self.assertEqual(result['errors'], [])


if __name__ == '__main__':
    unittest.main()
