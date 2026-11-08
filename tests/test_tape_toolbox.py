import csv
import gzip
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pandas as pd

from dashboard.build_market import sha256
from tools.profile_data import HEADER
from tools.tape_toolbox import (COLUMNS, DATASET, RULES, FeatureFeed, Lifecycle, Rolling,
                                build, labels, load_rules, query, scan, verified)


class TapeToolboxTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def source(self, rows=None):
        rows = rows or [
            [0, 'Insert', 'b', 'B', 10, 99, 'G'],
            [0, 'Insert', 'a', 'A', 20, 103, 'G'],
            [.1, 'Insert', 'take', 'B', 3, 103, 'F'],
            [.1, 'Insert', 'b2', 'B', 4, 100, 'G'],
            [.11, 'Cancel', 'b2', '', '', '', ''],
            [.2, 'Cancel', 'a', '', '', '', ''],
            [.21, 'Insert', 'a2', 'A', 20, 101, 'G'],
            [.3, 'Cancel', 'unknown', '', '', '', ''],
            [1, 'broken-holdout-payload', '', '', '', '', ''],
        ]
        source = self.root / 'input.csv'
        with source.open('w', newline='') as f:
            w = csv.writer(f)
            w.writerow(HEADER)
            w.writerows(rows)
        dataset = self.root / 'dataset.json'
        dataset.write_text(json.dumps(dict(id=sha256(source), segments=[dict(name='train', start_us=0, end_us=1_000_000)])))
        return source, dataset

    def pack(self, **kwargs):
        source, dataset = self.source()
        pack = self.root / 'features'
        build(source, pack, end_s=1, dataset_path=dataset, allow_python=True, **kwargs)
        return pack

    def row(self, i, t, x, **extra):
        row = dict.fromkeys(COLUMNS, 0.0)
        row.update(event_index=i, timestamp_us=t, mid=100, spread=x, valid_book=1, segment_id=0, history_us=t)
        row.update(extra)
        return row

    def rules(self):
        return [dict(name='wide', feature='spread', direction='above', enter=3, exit=1,
                     min_history_us=0, max_active_us=100, cooldown_us=20,
                     action_hypothesis='Test reducing exposure')]

    def test_replay_matching_order_windows_and_missing_resets(self):
        pack = self.pack()
        f = pd.read_csv(pack / 'features.csv.gz')
        self.assertEqual(f.event_index.tolist(), list(range(8)))
        self.assertEqual(f.iloc[0].valid_book, 0)
        self.assertEqual(f.iloc[1].mid, 101)
        self.assertEqual(f.iloc[2].trade_lots, 3)
        self.assertEqual(f.iloc[2].signed_trade_lots, 3)
        self.assertEqual(f.iloc[2].ask_q, 17)
        self.assertEqual(f.iloc[3].timestamp_us, 100000)
        self.assertEqual(f.iloc[3].mid, 101.5)
        self.assertEqual(f.iloc[3].ofi_lots, 4)
        self.assertEqual(f.iloc[3].flow_ratio_100ms, 1)
        self.assertEqual(f.iloc[4].bid_age_us, 0)
        self.assertEqual(f.iloc[5].valid_book, 0)
        self.assertTrue(math.isnan(f.iloc[5].flow_ratio_100ms))
        self.assertEqual(f.iloc[6].segment_id, f.iloc[3].segment_id + 1)
        self.assertEqual(f.iloc[6].history_us, 0)
        self.assertEqual(f.iloc[6].volume_1s, 0)
        self.assertTrue(math.isnan(f.iloc[6].delta_mid_ticks))
        events = pd.read_csv(pack / 'events.csv.gz')
        self.assertEqual(events.event_index.tolist(), f.event_index.tolist())
        self.assertEqual(events.iloc[3].order_id, 'b2')
        self.assertNotIn('fwd_mid', f.columns)
        self.assertEqual(verified(pack, 'tape-features')[1]['observed_us'], [0, 300000])

    def test_rolling_left_open_and_earlier_same_timestamp_events(self):
        w = Rolling(10)
        self.assertEqual(w.push(0, (2, 2, 0, 0))[:3], (1, 2, 2))
        self.assertEqual(w.push(0, (3, -3, 0, 0))[:3], (2, 5, -1))
        self.assertEqual(w.push(10, (7, 7, 0, 0))[:3], (1, 7, 7))

    def test_lifecycle_hysteresis_timeout_cooldown_and_censoring(self):
        m = Lifecycle(self.rules(), 1000)
        for row in [self.row(0, 0, 0), self.row(1, 10, 3), self.row(2, 20, 2),
                    self.row(3, 30, 3), self.row(4, 110, 1), self.row(5, 120, 3),
                    self.row(6, 130, 3), self.row(7, 140, 1), self.row(8, 160, 3)]:
            m.step(row)
        m.finish()
        self.assertEqual([e['start_us'] for e in m.episodes], [10, 130, 160])
        self.assertEqual([e['end_reason'] for e in m.episodes], ['timeout', 'recovered', 'end_of_observation'])
        self.assertEqual(m.episodes[0]['deadline_us'], 110)
        self.assertEqual([e['censored'] for e in m.episodes], [False, False, True])
        self.assertEqual([r['event_index'] for r in m.transitions], [1, 4, 6, 7, 8, 8])

    def test_timeout_observed_late_and_gaps_have_priority(self):
        for max_gap, reason in [(1000, 'timeout'), (50, 'gap')]:
            m = Lifecycle(self.rules(), max_gap)
            m.step(self.row(0, 0, 3))
            m.step(self.row(1, 150, 1))
            self.assertEqual(m.episodes[0]['end_reason'], reason)
            self.assertEqual(m.episodes[0]['end_us'], 150)
            self.assertEqual(m.episodes[0]['deadline_us'], 100)
            self.assertEqual(len(m.transitions), 2)
        m = Lifecycle(self.rules(), 50)
        m.step(self.row(0, 0, 3))
        m.step(self.row(1, 150, 3, valid_book=0))
        self.assertEqual(m.episodes[0]['end_reason'], 'invalid_book')
        self.assertTrue(m.episodes[0]['censored'])

    def test_scan_query_labels_are_separate_and_ties_are_asof(self):
        pack = self.pack()
        patterns = self.root / 'patterns'
        scan(pack, RULES, patterns)
        result = query(pack, 100000, 200000, limit=1)
        self.assertEqual((result['matched'], result['returned'], result['omitted']), (3, 1, 2))
        self.assertEqual(result['rows'][0]['event_index'], 2)
        self.assertEqual(result['rows'][0]['event']['order_id'], 'take')
        episodes = pd.read_csv(patterns / 'episodes.csv.gz')
        wide = episodes[episodes.pattern.eq('wide-spread')].iloc[0]
        out = self.root / 'labels'
        labels(pack, patterns, out, horizons_us=[100000, 200000], max_age_us=100000)
        outcomes = pd.read_csv(out / 'outcomes.csv.gz')
        match = outcomes[(outcomes.episode_id == wide.episode_id) & (outcomes.horizon_us == 100000)].iloc[0]
        self.assertEqual(match.target_event_index, 3)  # last of both 100ms events
        self.assertEqual(match.delta_mid_ticks, .5)
        gap = outcomes[(outcomes.episode_id == wide.episode_id) & (outcomes.horizon_us == 200000)].iloc[0]
        self.assertEqual(gap.censor_reason, 'invalid_or_gap')
        self.assertTrue(math.isnan(gap.delta_mid_ticks))
        self.assertIn('__control__', outcomes.pattern.tolist())
        self.assertTrue((out / 'summary.csv').exists())
        self.assertFalse((pack / 'outcomes.csv.gz').exists())
        with self.assertRaisesRegex(ValueError, 'already exists'):
            scan(pack, RULES, patterns)
        with gzip.open(pack / 'features.csv.gz', 'at') as f:
            f.write('tampering\n')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            query(pack, 0, 1000000)

    def test_labels_censor_boundary_and_stale_targets(self):
        pack = self.pack()
        patterns = self.root / 'patterns'
        scan(pack, RULES, patterns)
        out = self.root / 'outcomes'
        labels(pack, patterns, out, horizons_us=[50000, 1000000], max_age_us=1000)
        f = pd.read_csv(out / 'outcomes.csv.gz')
        self.assertIn('boundary', f.censor_reason.tolist())
        self.assertIn('stale_target', f.censor_reason.tolist())
        self.assertTrue(f[f.censor_reason.notna()].delta_mid_ticks.isna().all())

    def test_feature_and_transition_prefix_invariance(self):
        pack = self.pack()
        source, dataset = self.source()
        with source.open('a') as f:
            f.write('2,Insert,future,B,100,300,G\n')
        d = json.loads(dataset.read_text())
        d['id'] = sha256(source)
        dataset.write_text(json.dumps(d))
        other = self.root / 'other'
        build(source, other, end_s=1, dataset_path=dataset, allow_python=True)
        self.assertEqual(gzip.decompress((pack / 'features.csv.gz').read_bytes()),
                         gzip.decompress((other / 'features.csv.gz').read_bytes()))
        for p, name in [(pack, 'scan1'), (other, 'scan2')]:
            scan(p, RULES, self.root / name)
        for filename in ('episodes.csv.gz', 'transitions.csv.gz'):
            self.assertEqual(gzip.decompress((self.root / 'scan1' / filename).read_bytes()),
                             gzip.decompress((self.root / 'scan2' / filename).read_bytes()))

    def test_train_guard_identity_and_failed_build_cleanup(self):
        source, dataset = self.source()
        out = self.root / 'output'
        with self.assertRaisesRegex(ValueError, 'holdouts'):
            build(source, out, end_s='1.000001', dataset_path=dataset, allow_python=True)
        with self.assertRaisesRegex(ValueError, 'hash'):
            build(source, out, end_s=1, dataset_path=DATASET, allow_python=True)
        self.assertFalse(out.exists())
        source, dataset = self.source([[0, 'Insert', 'b', 'B', -1, 99, 'G']])
        with self.assertRaisesRegex(ValueError, 'CSV line'):
            build(source, out, end_s=1, dataset_path=dataset, allow_python=True)
        self.assertFalse(out.exists())
        self.assertFalse(list(self.root.glob('.tape-toolbox-*')))

    def test_rule_validation_guards_and_below_direction(self):
        path = self.root / 'rules.json'
        rules = self.rules()
        rules[0].update(direction='below', enter=-3, exit=-1, guard_feature='volume_100ms', guard_min=10)
        path.write_text(json.dumps(rules))
        m = Lifecycle(load_rules(path), 1000)
        m.step(self.row(0, 0, -3))
        self.assertFalse(m.active)
        m.step(self.row(1, 1, -3, volume_100ms=10))
        m.step(self.row(2, 2, -1))
        self.assertEqual(m.episodes[0]['end_reason'], 'recovered')
        for bad in [dict(rules[0], feature='future_mid'), dict(rules[0], enter=-1),
                    dict(rules[0], max_active_us=0), dict(rules[0], typo=True),
                    dict(rules[0], name='__control__')]:
            path.write_text(json.dumps([bad]))
            with self.assertRaises(ValueError):
                load_rules(path)

    def test_native_reference_parity(self):
        from simulator.simulator import ExchangeSimulator
        if ExchangeSimulator.__module__ != 'simulator._engine_native':
            self.skipTest('native backend unavailable in this reference process')
        pack = self.pack()
        source, dataset = self.root / 'input.csv', self.root / 'dataset.json'
        reference = self.root / 'reference'
        program = ('from tools.tape_toolbox import build; import sys; '
                   'build(sys.argv[1], sys.argv[2], end_s=1, dataset_path=sys.argv[3], allow_python=True)')
        subprocess.run([sys.executable, '-c', program, str(source), str(reference), str(dataset)],
                       env=dict(os.environ, QMINERS_PYTHON='1'), check=True, capture_output=True)
        self.assertEqual(gzip.decompress((pack / 'features.csv.gz').read_bytes()),
                         gzip.decompress((reference / 'features.csv.gz').read_bytes()))

    def test_no_two_sided_book_produces_empty_scan_and_labels(self):
        source, dataset = self.source([[0, 'Insert', 'b', 'B', 10, 99, 'G'],
                                       [.5, 'Cancel', 'unknown', '', '', '', '']])
        pack, patterns, out = [self.root / p for p in ('pack', 'patterns', 'out')]
        build(source, pack, end_s=1, dataset_path=dataset, allow_python=True)
        summary = scan(pack, RULES, patterns)
        self.assertTrue(all(s['episodes'] == 0 for s in summary.values()))
        self.assertEqual(labels(pack, patterns, out), 0)
        self.assertTrue(pd.read_csv(out / 'outcomes.csv.gz').empty)

    def test_callback_gap_resets_features_and_warmup(self):
        source, dataset = self.source([[0, 'Insert', 'b', 'B', 10, 99, 'G'],
                                       [0, 'Insert', 'a', 'A', 10, 103, 'G'],
                                       [.1, 'Cancel', 'unknown', '', '', '', '']])
        pack = self.root / 'pack'
        build(source, pack, end_s=1, dataset_path=dataset, max_gap_us=50000, allow_python=True)
        f = pd.read_csv(pack / 'features.csv.gz')
        self.assertEqual(f.iloc[-1].segment_id, f.iloc[-2].segment_id + 1)
        self.assertEqual(f.iloc[-1].history_us, 0)
        self.assertEqual(f.iloc[-1].events_1s, 1)
        self.assertEqual(f.iloc[-1].bid_age_us, 0)


if __name__ == '__main__':
    unittest.main()
