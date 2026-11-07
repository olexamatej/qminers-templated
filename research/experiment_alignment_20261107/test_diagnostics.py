import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

SPEC = importlib.util.spec_from_file_location('alignment_diagnostics', Path(__file__).with_name('diagnostics.py'))
diagnostics = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(diagnostics)


class AlignmentAdapters(unittest.TestCase):
    def test_labels_purge_nominal_target_at_block_end_even_if_source_is_earlier(self):
        grid = pd.DataFrame({'timestamp_us': [2399800000, 2399900000, 2400000000, 2400100000],
                             'source_timestamp_us': [2399799999, 2399899999, 2399999999, 2400099999],
                             'mid': [100., 101., 102., 103.]})
        valid, mids, source = diagnostics.labels(grid)[100000]
        np.testing.assert_array_equal(valid, [True, False, True, False])
        self.assertEqual(mids[0] - grid.mid.iloc[0], 1)
        self.assertLess(source[1], 2400000000)

    def test_labels_do_not_substitute_next_grid_for_absent_exact_target(self):
        grid = pd.DataFrame({'timestamp_us': [100000, 300000],
                             'source_timestamp_us': [99999, 299999], 'mid': [100., 101.]})
        valid, _, _ = diagnostics.labels(grid)[100000]
        self.assertFalse(valid.any())

    def test_touch_flow_adapter_preserves_same_timestamp_source_order(self):
        rows = [dict(timestamp_us='10000', sequence='0', operation='Insert', side='B',
                     bid='99', ask='101', removed_side='', removed_price='', removed_quantity='0',
                     price='99', lifespan='G', insert_resting_quantity='5'),
                dict(timestamp_us='10000', sequence='1', operation='Cancel', side='',
                     bid='', ask='101', removed_side='B', removed_price='99', removed_quantity='5',
                     price='', lifespan='', insert_resting_quantity='0')]
        with patch.object(diagnostics, 'event_rows', return_value=iter(rows)):
            first, second = list(diagnostics.s15_events())
        self.assertIsNone(first['best_bid_before_price'])
        self.assertEqual(first['best_bid_after_price'], 99)
        self.assertEqual(second['best_bid_before_price'], 99)
        self.assertEqual(second['effective_volume'], 5)
        self.assertEqual(second['side'], 'B')

    def test_depth_adapter_passes_marginal_not_cumulative_levels(self):
        row = {'timestamp_us': 100000, 'source_timestamp_us': 99999, 'mid': 100.,
               'bid_qty': 5, 'ask_qty': 7}
        for side, depths in [('bid', [5, 8, 8, 10, 10]), ('ask', [7, 9, 12, 12, 12])]:
            row.update({f'{side}_depth_{k}': v for k, v in enumerate(depths, 1)})
        module = diagnostics.load('s10')
        captured = []
        with patch.object(diagnostics, 'load', return_value=module), patch.object(module, 'analyze_grid', side_effect=lambda rows: captured.extend(rows)):
            diagnostics.s10(pd.DataFrame([row]))
        self.assertEqual(captured[0].bid_qty_by_level, (5, 3, 0, 2, 0))
        self.assertEqual(captured[0].ask_qty_by_level, (7, 2, 3, 0, 0))


if __name__ == '__main__':
    unittest.main()
