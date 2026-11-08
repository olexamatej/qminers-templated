"""The measured R4 baseline must reach the dashboard's real HTTP consumers."""
from functools import partial
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

from dashboard import market, runs
from dashboard.app import Api, STATIC_DIR, make_handler

REPO = Path(__file__).resolve().parents[1]


class DashboardRunsTests(unittest.TestCase):
    def test_full_train_baseline_and_real_curve_reach_the_api(self):
        api = Api(market.load())
        self.assertEqual(api.errors, [])
        baseline = api.find('baseline-round4')
        self.assertEqual(baseline['row']['metrics']['pnl'], 1096243.72)
        self.assertEqual(baseline['row']['split'], 'train')
        self.assertEqual(baseline['receipt']['dataset']['events'], 2398520)
        segments = api.state()['datasets'][0]['segments']
        self.assertEqual([s['name'] for s in segments], ['train'])
        self.assertEqual(segments[0]['end_us'], 5999999361)
        series = api.series('train', 300, None, None, ['baseline-round4'])
        curve = series['runs']['baseline-round4']
        self.assertEqual(curve['status'], 'ověřeno')
        self.assertEqual(len(curve['t']), 6001)
        self.assertEqual(curve['t'][0], 0.005934)
        self.assertEqual(curve['t'][-1], 5999.999361)
        self.assertEqual(curve['pnl'][-1], 1096243.72)
        self.assertNotIn('inventory', curve)

    def test_all_saved_hill_climb_attempts_are_visible(self):
        api = Api(market.load())
        existing = {'baseline_ctfv': 'baseline_ctfv-round4',
                    'ctfv_jump_rider_t1000': 'ctfv-jump-rider-t1000-round4',
                    'ctfv_jump_rider_t300': 'ctfv-jump-rider-t300-round4',
                    'fair_value_rider': 'hc-fair_value_rider-round4'}
        for directory in (REPO / 'hc/runs/r4').iterdir():
            if not directory.is_dir():
                continue
            run_id = existing.get(directory.name, 'hc-' + directory.name + '-round4')
            run = api.find(run_id)
            if not (directory / 'result.json').exists():
                self.assertEqual(run['row']['status'], 'unfinished')
                self.assertEqual(run['row']['metrics'], {})
                continue
            metrics = json.loads((directory / 'result.json').read_text())
            self.assertEqual(run['row']['metrics'], metrics)
            self.assertEqual(run['curve']['pnl'][-1], metrics['pnl'])
            self.assertEqual(run['curve']['t'][-1], 5999.999361)
        imported = api.find('hc-B_vtc20-round4')
        self.assertEqual(imported['row']['params'], {'VT_COOL_US': '20_000'})
        self.assertEqual(imported['row']['author']['member'], 'neuvedeno')

    def test_vacuum_rider_reaches_dashboard_with_measured_curve(self):
        import hashlib
        api = Api(market.load())
        run = api.find('r4-vacuum-rider-round4')
        self.assertEqual(run['row']['strategy'], 'strategies/r4_vacuum_rider.py')
        self.assertEqual(run['receipt']['strategy']['sha256'], hashlib.sha256(
            (REPO / 'strategies/r4_vacuum_rider.py').read_bytes()).hexdigest())
        self.assertEqual(run['receipt']['dataset']['events'], 2398520)
        curve = api.series('train', 300, None, None, ['r4-vacuum-rider-round4'])['runs']['r4-vacuum-rider-round4']
        self.assertEqual(curve['status'], 'ověřeno')
        self.assertEqual(curve['t'][-1], 5999.999361)
        self.assertEqual(curve['pnl'][-1], run['row']['metrics']['pnl'])
        self.assertEqual(len(curve['t']), 6001)

    def test_chart_window_keeps_the_previous_real_sample(self):
        api = Api(market.load())
        series = api.series('train', 60, 300000000, 600000000, ['baseline-round4'])
        curve = series['runs']['baseline-round4']
        self.assertLessEqual(curve['t'][0], 300)
        self.assertGreater(curve['t'][1], 300)
        self.assertLessEqual(curve['t'][-1], 600)
        with self.assertRaises(ValueError):
            api.series('train', 60, None, None, ['does-not-exist'])
        for old_split in ('public', 'validation', 'test', 'walk-forward'):
            with self.assertRaises(ValueError):
                api.series(old_split, 60, None, None)

    def test_saved_core_and_completed_ablations_reach_charts_without_replay(self):
        api = Api(market.load())
        expected = {'core-round4': 1061985.72, 'no-fv-round4': 939625.88,
                    'no-residual-round4': 1021104.66}
        series = api.series('train', 300, None, None, list(expected))
        for run_id, pnl in expected.items():
            run = api.find(run_id)
            self.assertEqual(run['row']['metrics']['pnl'], pnl)
            self.assertFalse(run['row']['params']['RIDE'])
            self.assertIsNone(run['row']['created'])
            self.assertEqual(len(series['runs'][run_id]['t']), 6001)
            self.assertEqual(series['runs'][run_id]['pnl'][-1], pnl)
            self.assertEqual(series['runs'][run_id]['t'][-1], 5999.999361)
        core = series['runs']['core-round4']
        self.assertEqual(len(core['inventory']), len(core['t']))
        self.assertEqual(core['inventory'][0], 0)
        self.assertEqual(core['inventory'][-1], 100)
        self.assertNotIn('inventory', series['runs']['no-fv-round4'])

    def test_incomplete_saved_observation_and_invalid_inventory_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            receipt = json.loads((REPO / 'results/core-round4.json').read_text())
            receipt['checks']['reached_last_market_event'] = False
            (root / 'core-round4.json').write_text(json.dumps(receipt))
            records, errors = runs.load(root)
            self.assertEqual(records, {})
            self.assertIn('Replay did not complete', errors[0])
            receipt['checks']['reached_last_market_event'] = True
            (root / 'core-round4.json').write_text(json.dumps(receipt))
            curve = json.loads((REPO / 'results/core-round4.curve.json').read_text())
            curve['inventory'] = [0, 100]
            (root / 'core-round4.curve.json').write_text(json.dumps(curve))
            records, errors = runs.load(root)
            self.assertEqual(records, {})
            self.assertIn('Invalid inventory curve', errors[0])

    def test_missing_or_invalid_curve_is_reported_without_invented_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copy2(REPO / 'results/baseline-round4.json', root)
            records, errors = runs.load(root)
            self.assertEqual(errors, [])
            self.assertEqual(records['baseline-round4']['row']['metrics']['pnl'], 1096243.72)
            self.assertIsNone(records['baseline-round4']['curve'])
            (root / 'baseline-round4.curve.json').write_text(json.dumps({'t': [0, 5999.999361], 'pnl': [0, 42]}))
            records, errors = runs.load(root)
            self.assertEqual(records, {})
            self.assertIn('Final curve PnL differs', errors[0])

    def test_refresh_finds_new_results_without_restarting_dashboard(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            api = Api(market.load(), root)
            self.assertEqual(api.runs, {})
            shutil.copy2(REPO / 'results/baseline-round4.json', root)
            shutil.copy2(REPO / 'results/baseline-round4.curve.json', root)
            api.refresh()
            self.assertEqual(api.find('baseline-round4')['row']['curve'], 'ověřeno')

    def test_book_snapshot_matches_the_market_grid(self):
        points, book = market.load(), market.load_book()
        api = Api(points, book=book)
        self.assertEqual(len(book), len(points))
        # The as-of snapshot is the one at or before t, and its best quote and size agree with the grid.
        for second in (1, 3, 2999, 5999):
            snapshot = api.book_at(second * 1_000_000 + 400_000, 1)['snapshots'][0]
            point = points[second - 1]
            self.assertEqual(snapshot['t'], second)
            self.assertEqual(snapshot['bids'][0], (point['bid'], point['bid_q']))
            self.assertEqual(snapshot['asks'][0], (point['ask'], point['ask_q']))
            self.assertEqual(sum(q for _, q in snapshot['bids']), point['bid_visible'])
            self.assertEqual(sum(q for _, q in snapshot['asks']), point['ask_visible'])
        self.assertEqual([s['t'] for s in api.book_at(5_998_000_000, 5)['snapshots']], [5998, 5999])
        for count in (0, 121):
            with self.assertRaises(ValueError):
                api.book_at(0, count)
        with self.assertRaises(ValueError):
            Api(points).book_at(0, 1)

    def test_http_list_series_detail_and_static_app(self):
        api = Api(market.load(), book=market.load_book())
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(make_handler(api), directory=str(STATIC_DIR)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        def get(path):
            with urlopen(base + path, timeout=5) as response:
                return json.load(response)
        try:
            self.assertEqual(get('/api/runs?dataset=round-4')['runs'][0]['id'], 'baseline-round4')
            self.assertEqual(get('/api/series?split=train&runs=baseline-round4')['runs']['baseline-round4']['pnl'][-1], 1096243.72)
            detail = get('/api/run?id=baseline-round4')
            self.assertEqual(detail['log_status'], 'ověřeno')
            self.assertEqual(detail['outcome']['strategy']['sha256'], '9a02addf106f326a2a93847ad778714fa33e34aece0450bbef4ce80b76a0233f')
            self.assertEqual(get('/api/book?t=3000000&count=2')['snapshots'][1]['t'], 4)
            self.assertEqual(get('/api/fills?run=baseline-round4')['fills'], [])
            ids = {run['id'] for run in get('/api/runs')['runs']}
            self.assertTrue({'baseline-round4', 'core-round4', 'no-fv-round4', 'no-residual-round4'} <= ids)
            with urlopen(base + '/analysis/r4-baseline/') as response:
                self.assertIn('Rozborka jádra strategie', response.read().decode())
            with urlopen(base + '/analysis/r4-baseline/jumps.csv') as response:
                self.assertEqual(len(response.read().decode().splitlines()), 65)
            with self.assertRaises(HTTPError) as error:
                get('/api/series?split=test&runs=baseline-round4')
            self.assertEqual(error.exception.code, 400)
            with urlopen(base + '/') as response:
                self.assertIn(b'type="module"', response.read())
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    unittest.main()
