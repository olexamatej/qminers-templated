"""Causal event features, explicit pattern lifecycles and bounded tape queries.

See tools/tape_toolbox.md. Production builds require a registered train manifest.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
import gzip
import json
import math
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from dashboard.build_market import best, sha256
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
from tools.profile_data import ROOT, normalize, time_us, write_json

DATASET = ROOT / 'experiments/datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json'
RULES = Path(__file__).with_name('tape_patterns.json')
CODE_SHA256 = sha256(Path(__file__))
COLUMNS = ['event_index', 'timestamp_us', 'segment_id', 'valid_book', 'history_us',
           'bid', 'ask', 'mid', 'spread', 'bid_q', 'ask_q', 'bid_visible', 'ask_visible',
           'imbalance', 'microprice_offset_ticks', 'delta_mid_ticks', 'ofi_lots',
           'trade_lots', 'signed_trade_lots', 'bid_age_us', 'ask_age_us',
           'touch_changes_20ms', 'events_100ms', 'volume_100ms', 'signed_volume_100ms',
           'flow_ratio_100ms', 'ofi_100ms', 'events_1s', 'volume_1s',
           'signed_volume_1s', 'flow_ratio_1s', 'ofi_1s']
INTEGER_COLUMNS = {'event_index', 'timestamp_us', 'segment_id', 'valid_book',
                   'bid_q', 'ask_q', 'bid_visible', 'ask_visible', 'trade_lots', 'signed_trade_lots'}
QUERY_COLUMNS = ['event_index', 'timestamp_us', 'mid', 'spread', 'bid_q', 'ask_q',
                 'imbalance', 'volume_100ms', 'flow_ratio_100ms', 'ofi_100ms', 'touch_changes_20ms']


@contextmanager
def staging(out):
    out = Path(out).resolve()
    if out.exists() or out.is_symlink():
        raise ValueError(f'Output already exists: {out}')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.tape-toolbox-', dir=out.parent) as tmp:
        stage = Path(tmp) / 'pack'
        stage.mkdir()
        yield stage
        stage.rename(out)


def seal(stage, manifest):
    manifest['created_utc'] = datetime.now(timezone.utc).isoformat()
    manifest['tool_sha256'] = CODE_SHA256
    manifest['artifacts_sha256'] = {p.name: sha256(p) for p in sorted(stage.iterdir())}
    write_json(stage / 'manifest.json', manifest)


def verified(pack, kind):
    pack = Path(pack).resolve()
    manifest = json.loads((pack / 'manifest.json').read_text())
    if manifest.get('kind') != kind or manifest.get('format_version') != 1:
        raise ValueError(f'Expected {kind} pack version 1')
    for name, digest in manifest['artifacts_sha256'].items():
        if Path(name).name != name or sha256(pack / name) != digest:
            raise ValueError(f'Pack artifact hash mismatch: {name}')
    return pack, manifest


class Rolling:
    def __init__(self, width):
        self.width = width
        self.rows = deque()
        self.total = [0, 0, 0, 0]

    def push(self, t, values):
        self.rows.append((t, values))
        for i, x in enumerate(values):
            self.total[i] += x
        while self.rows and self.rows[0][0] <= t - self.width:
            _, old = self.rows.popleft()
            for i, x in enumerate(old):
                self.total[i] -= x
        return len(self.rows), *self.total


class FeatureFeed(BaseStrategy):
    """Only public callbacks; never sends orders. Rolling state resets at gaps."""

    def __init__(self, emit, max_gap_us=1_000_000):
        super().__init__()
        self.emit = emit
        self.max_gap_us = max_gap_us
        self.index = -1
        self.segment = -1
        self.last_t = self.quote = None
        self.counts = Counter()
        self.reset()

    def reset(self):
        self.windows = [Rolling(100_000), Rolling(1_000_000)]
        self.touches = Rolling(20_000)
        self.origin = self.bid_since = self.ask_since = None
        self.quote = None

    def on_order_book_change(self, snapshot, trades):
        self.index += 1
        t = snapshot.timestamp_us
        if self.last_t is not None and t - self.last_t > self.max_gap_us:
            self.reset()
        self.last_t = t
        bid, B = best(snapshot.bids)
        ask, A = best(snapshot.asks)
        valid = math.isfinite(bid) and math.isfinite(ask)
        row = dict.fromkeys(COLUMNS, math.nan)
        volume = sum(tr.quantity for tr in trades)
        signed = sum(tr.quantity * (1 if tr.book_side == 'ask' else -1) for tr in trades)
        row.update(event_index=self.index, timestamp_us=t, segment_id=self.segment,
                   valid_book=int(valid), bid=bid, ask=ask, bid_q=B, ask_q=A,
                   bid_visible=sum(o.quantity for o in snapshot.bids),
                   ask_visible=sum(o.quantity for o in snapshot.asks),
                   trade_lots=volume, signed_trade_lots=signed)
        self.counts['events'] += 1
        self.counts['invalid_book_events'] += not valid
        self.counts['matched_lots'] += volume
        if valid:
            touch = ofi = delta = 0
            if self.quote is None:
                self.segment += 1
                self.origin = self.bid_since = self.ask_since = t
                delta = math.nan
            else:
                b0, a0, B0, A0 = self.quote
                ofi = (bid >= b0) * B - (bid <= b0) * B0 - (ask <= a0) * A + (ask >= a0) * A0
                delta = (bid + ask - b0 - a0) / 2
                touch = int(bid != b0 or ask != a0)
                if bid != b0:
                    self.bid_since = t
                if ask != a0:
                    self.ask_since = t
            self.quote = (bid, ask, B, A)
            mid = (bid + ask) / 2
            row.update(segment_id=self.segment, history_us=t - self.origin,
                       mid=mid, spread=ask - bid, imbalance=(B - A) / (B + A),
                       microprice_offset_ticks=(ask * B + bid * A) / (B + A) - mid,
                       delta_mid_ticks=delta, ofi_lots=ofi,
                       bid_age_us=t - self.bid_since, ask_age_us=t - self.ask_since,
                       touch_changes_20ms=self.touches.push(t, (touch, 0, 0, 0))[1])
            for name, window in zip(('100ms', '1s'), self.windows):
                count, v, s, o, _ = window.push(t, (volume, signed, ofi, 0))
                row.update({f'events_{name}': count, f'volume_{name}': v,
                            f'signed_volume_{name}': s, f'flow_ratio_{name}': s / v if v else 0,
                            f'ofi_{name}': o})
        else:
            self.reset()
        self.emit(row)


def build(source, out, end_s='3600', dataset_path=DATASET, max_gap_us=1_000_000,
          allow_python=False):
    source = Path(source).resolve()
    dataset = json.loads(Path(dataset_path).read_text())
    end_us = time_us(end_s)
    train = next(s for s in dataset['segments'] if s['name'] == 'train')
    if not train['start_us'] < end_us <= train['end_us']:
        raise ValueError('Requested end must lie inside registered train; holdouts are closed')
    if type(max_gap_us) is not int or max_gap_us <= 0:
        raise ValueError('max_gap_us must be a positive integer')
    backend = ExchangeSimulator.__module__
    if backend != 'simulator._engine_native' and not allow_python:
        raise RuntimeError('Native backend required: uv run --extra native python build_native.py')
    source_hash = sha256(source)
    if source_hash not in (dataset['id'], dataset.get('original_sha256')):
        raise ValueError('Input hash does not match registered dataset (CSV or original archive)')
    sources = [Path(__file__), ROOT / 'tools/profile_data.py', ROOT / 'dashboard/build_market.py',
               ROOT / 'simulator/simulator.py', ROOT / 'simulator/models.py', ROOT / 'simulator/native.py']
    source_hashes = {str(p.relative_to(ROOT)): sha256(p) for p in sources}
    source_hashes['tools/tape_toolbox.py'] = CODE_SHA256
    native_manifest = ROOT / 'simulator/_native_manifest.py'
    if backend == 'simulator._engine_native':
        source_hashes['simulator/_native_manifest.py'] = sha256(native_manifest)
    with staging(out) as stage:
        replay = stage / 'replay.csv'
        quality = normalize(source, replay, stage / 'events.csv.gz', end_us)
        replay_hash = sha256(replay)
        with gzip.open(stage / 'features.csv.gz', 'wt', newline='') as stream:
            writer = csv.DictWriter(stream, COLUMNS)
            writer.writeheader()
            feed = FeatureFeed(writer.writerow, max_gap_us)
            ExchangeSimulator(feed, SimulationConfig(
                order_accept_delay_ms=5, public_depth=20, max_position=100,
                max_potential_position=1000, position_breach_penalty_per_second=10000)).run(replay)
        if feed.counts['events'] != quality['events']:
            raise RuntimeError('Replay callback count differs from normalized event count')
        replay.unlink()
        write_json(stage / 'summary.json', dict(feed.counts))
        (stage / 'AGENT_REPORT.md').write_text(
            '# Event tape pack\n\n'
            f'Dataset `{dataset["id"]}`; train prefix [0, {end_us}) µs.\n\n'
            f'- {quality["events"]:,} ordered event features; '
            f'{feed.counts["invalid_book_events"]:,} events without a two-sided book.\n'
            '- Join normalized events by event_index, never timestamp alone.\n'
            '- Next: scan using tools/tape_patterns.json; query small windows.\n'
            '- Features are causal public observations; no fitted thresholds, strategy or PnL.\n'
            '- Read tools/tape_toolbox.md for formulas, visibility and gap limitations.\n')
        seal(stage, dict(format_version=1, kind='tape-features', dataset_id=dataset['id'],
                         dataset_manifest_sha256=sha256(Path(dataset_path)), source=str(source),
                         source_file_sha256=source_hash, replay_prefix_sha256=replay_hash,
                         window_us=[0, end_us], observed_us=[quality['first_timestamp_us'], quality['last_timestamp_us']],
                         backend=backend, max_gap_us=max_gap_us, quality_prefix=quality,
                         columns={c: 'int64' if c in INTEGER_COLUMNS else 'float64 (NaN = missing)' for c in COLUMNS},
                         retrospective_fields=[],
                         source_hashes=source_hashes,
                         semantics='Post-event public callback in CSV order. Windows (t-width,t], earlier ties included; '
                                   'no EOF extrapolation. Histories reset on invalid book or callback gap > max_gap_us. '
                                   'Counts/flow reflect partial windows until history_us >= width. '
                                   'Visible depth: 20 ticks per side. Prices ticks, volume lots, times integer microseconds.'))
    return dict(feed.counts)


def load_rules(path):
    rules = json.loads(Path(path).read_text())
    names = set()
    allowed = {'name', 'feature', 'direction', 'enter', 'exit', 'min_history_us',
               'max_active_us', 'cooldown_us', 'guard_feature', 'guard_min', 'action_hypothesis'}
    if not isinstance(rules, list) or not rules:
        raise ValueError('Rules must be a nonempty list')
    for r in rules:
        if not isinstance(r, dict) or set(r) - allowed:
            raise ValueError('Unknown rule field')
        if (not isinstance(r.get('name'), str) or not r['name']
                or r['name'] == '__control__' or r['name'] in names):
            raise ValueError('Each rule needs a unique nonempty name')
        names.add(r['name'])
        if r.get('feature') not in COLUMNS[5:] or r.get('direction') not in ('above', 'below'):
            raise ValueError('Rule needs a numeric public feature and direction above/below')
        for key in ('enter', 'exit'):
            if type(r.get(key)) not in (int, float) or not math.isfinite(r[key]):
                raise ValueError('Thresholds must be finite numbers')
        if (r['direction'] == 'above' and r['enter'] <= r['exit']) or (r['direction'] == 'below' and r['enter'] >= r['exit']):
            raise ValueError('Entry/exit thresholds must define strict hysteresis')
        for key, default in [('min_history_us', 0), ('max_active_us', 1_000_000), ('cooldown_us', 0)]:
            r.setdefault(key, default)
            if type(r[key]) is not int or r[key] < (1 if key == 'max_active_us' else 0):
                raise ValueError(f'Invalid {key}')
        if ('guard_feature' in r) != ('guard_min' in r):
            raise ValueError('Guard requires both guard_feature and guard_min')
        if 'guard_feature' in r and (r['guard_feature'] not in COLUMNS[5:] or
                type(r['guard_min']) not in (int, float) or not math.isfinite(r['guard_min'])):
            raise ValueError('Invalid guard')
        if not isinstance(r.get('action_hypothesis'), str) or not r['action_hypothesis']:
            raise ValueError('Rule needs an action_hypothesis')
    return rules


class Lifecycle:
    """Independent hysteresis detectors; no re-entry on an exit callback."""

    def __init__(self, rules, max_gap_us):
        self.rules, self.max_gap_us = rules, max_gap_us
        self.active = {}
        self.ready = {}
        self.episodes, self.transitions = [], []
        self.last = None
        self.next_id = 0

    def close(self, name, row, reason, censored):
        ep = self.active.pop(name)
        ep.update(end_event_index=int(row['event_index']), end_us=int(row['timestamp_us']),
                  end_value=finite(row[ep['feature']]), end_reason=reason, censored=censored)
        ep['duration_us'] = ep['end_us'] - ep['start_us']
        self.episodes.append(ep)
        self.transitions.append(dict(episode_id=ep['episode_id'], pattern=name, state='inactive',
                                     event_index=ep['end_event_index'], timestamp_us=ep['end_us'],
                                     reason=reason, value=ep['end_value'], censored=censored))
        return ep

    def step(self, row):
        t = int(row['timestamp_us'])
        valid = int(row['valid_book']) == 1
        discontinuity = self.last is not None and (
            t - int(self.last['timestamp_us']) > self.max_gap_us or
            (valid and int(self.last['valid_book']) == 1 and row['segment_id'] != self.last['segment_id']))
        for r in self.rules:
            name, feature = r['name'], r['feature']
            x = row[feature]
            above = r['direction'] == 'above'
            if name in self.active:
                ep = self.active[name]
                reason = ('invalid_book' if not valid else 'gap' if discontinuity else
                          'missing_feature' if not math.isfinite(x) else
                          'timeout' if t - ep['start_us'] >= r['max_active_us'] else
                          'recovered' if (x <= r['exit'] if above else x >= r['exit']) else None)
                if reason:
                    self.close(name, row, reason, reason != 'recovered' and reason != 'timeout')
                    self.ready[name] = t + r['cooldown_us']
                continue
            guard = row.get(r.get('guard_feature'), 0)
            if (valid and not discontinuity and math.isfinite(x) and t >= self.ready.get(name, 0)
                    and row['history_us'] >= r['min_history_us']
                    and ('guard_feature' not in r or guard >= r['guard_min'])
                    and (x >= r['enter'] if above else x <= r['enter'])):
                self.next_id += 1
                ep = dict(episode_id=self.next_id, pattern=name, feature=feature,
                          start_event_index=int(row['event_index']), start_us=t,
                          start_value=x, start_mid=row['mid'], segment_id=int(row['segment_id']),
                          deadline_us=t + r['max_active_us'], left_censored=self.last is None)
                self.active[name] = ep
                self.transitions.append(dict(episode_id=self.next_id, pattern=name, state='active',
                                             event_index=int(row['event_index']), timestamp_us=t,
                                             reason='entry', value=x, censored=False))
        self.last = row

    def finish(self):
        for name in list(self.active):
            self.close(name, self.last, 'end_of_observation', True)


def finite(x):
    return x if math.isfinite(x) else None


def numeric_rows(pack):
    with gzip.open(Path(pack) / 'features.csv.gz', 'rt', newline='') as stream:
        for row in csv.DictReader(stream):
            yield {k: int(v) if k in INTEGER_COLUMNS else float(v) for k, v in row.items()}


def scan(pack, rules_path, out):
    pack, manifest = verified(pack, 'tape-features')
    rules = load_rules(rules_path)
    machine = Lifecycle(rules, manifest['max_gap_us'])
    with staging(out) as stage:
        for row in numeric_rows(pack):
            machine.step(row)
        machine.finish()
        for name, records, columns in [
            ('episodes', machine.episodes, ['episode_id', 'pattern', 'feature', 'start_event_index', 'start_us',
             'start_value', 'start_mid', 'segment_id', 'deadline_us', 'left_censored', 'end_event_index', 'end_us',
             'end_value', 'end_reason', 'censored', 'duration_us']),
            ('transitions', machine.transitions, ['episode_id', 'pattern', 'state', 'event_index',
             'timestamp_us', 'reason', 'value', 'censored'])]:
            with gzip.open(stage / f'{name}.csv.gz', 'wt', newline='') as stream:
                writer = csv.DictWriter(stream, columns)
                writer.writeheader()
                writer.writerows(records)
        write_json(stage / 'rules.json', rules)
        summary = {}
        report = ['# Pattern lifecycle scan', '', 'Illustrative rules; responses are untested hypotheses. '
                  'Counts and durations describe train observations, not trading edge.', '']
        for r in rules:
            eps = [e for e in machine.episodes if e['pattern'] == r['name']]
            durations = [e['duration_us'] for e in eps if not e['censored']]
            summary[r['name']] = dict(episodes=len(eps), censored=sum(e['censored'] for e in eps),
                                     end_reasons=dict(Counter(e['end_reason'] for e in eps)),
                                     median_uncensored_duration_us=float(np.median(durations)) if durations else None)
            report += [f'## {r["name"]}', '',
                       f'Entry: `{r["feature"]}` {">=" if r["direction"] == "above" else "<="} {r["enter"]}; '
                       f'recovery: {"<=" if r["direction"] == "above" else ">="} {r["exit"]}.', '',
                       f'Candidate response: {r["action_hypothesis"]}', '',
                       f'Counts: `{json.dumps(summary[r["name"]], sort_keys=True)}`.', '',
                       'First three occurrences (chronological, no outcome selection):', '']
            report.extend(f'- Episode {e["episode_id"]}: {e["start_us"]} → {e["end_us"]} µs; '
                          f'{e["end_reason"]}; entry value {e["start_value"]}.' for e in eps[:3])
            report.append('')
        (stage / 'AGENT_REPORT.md').write_text('\n'.join(report) + '\n')
        write_json(stage / 'summary.json', summary)
        seal(stage, dict(format_version=1, kind='tape-patterns', feature_pack=str(pack),
                         feature_manifest_sha256=sha256(pack / 'manifest.json'), rules_sha256=sha256(Path(rules_path)),
                         dataset_id=manifest['dataset_id'], window_us=manifest['window_us'],
                         retrospective_fields=['episodes.end_*', 'episodes.duration_us', 'episodes.censored'],
                         semantics='Independent rules; recovery/timeout exits observed at callback time. '
                                   'Priority invalid book > gap > missing > timeout > recovery; no same-callback re-entry. '
                                   'EOF termination is censored, not a live transition. Guard is entry-only.'))
    return summary


def labels(pack, patterns, out, horizons_us=(5_000, 100_000, 1_000_000), max_age_us=100_000):
    """Separate retrospective as-of midpoint changes at episode entries; never PnL."""
    pack, manifest = verified(pack, 'tape-features')
    patterns, pm = verified(patterns, 'tape-patterns')
    if pm['feature_manifest_sha256'] != sha256(pack / 'manifest.json'):
        raise ValueError('Patterns belong to another feature pack')
    if (not horizons_us or any(type(h) is not int or h <= 0 for h in horizons_us)
            or type(max_age_us) is not int or max_age_us < 0):
        raise ValueError('Positive integer horizons and nonnegative max_age_us required')
    frame = pd.read_csv(pack / 'features.csv.gz', usecols=['event_index', 'timestamp_us', 'mid', 'segment_id', 'valid_book'])
    episodes = pd.read_csv(patterns / 'episodes.csv.gz')
    starts = episodes[['episode_id', 'pattern', 'start_event_index', 'start_us', 'start_mid', 'segment_id']].to_dict('records')
    # Fixed wall-time controls avoid choosing comparison times after seeing outcomes.
    controls = frame[frame.valid_book.eq(1)].groupby(frame.timestamp_us.floordiv(1_000_000), sort=False).head(1)
    starts.extend(dict(episode_id=None, pattern='__control__', start_event_index=int(r.event_index),
                       start_us=int(r.timestamp_us), start_mid=r.mid, segment_id=int(r.segment_id))
                  for r in controls.itertuples(index=False))
    times = frame.timestamp_us.to_numpy()
    records = []
    for e in starts:
        for h in horizons_us:
            target = e['start_us'] + h
            j = int(np.searchsorted(times, target, side='right')) - 1
            row = frame.iloc[j]
            reason = ('boundary' if target > times[-1] else
                      'invalid_or_gap' if not row.valid_book or row.segment_id != e['segment_id'] else
                      'stale_target' if target - row.timestamp_us > min(max_age_us, manifest['max_gap_us']) else None)
            records.append(dict(episode_id=e['episode_id'], pattern=e['pattern'],
                                start_us=e['start_us'], start_event_index=e['start_event_index'], horizon_us=h,
                                target_us=target, target_event_index=int(row.event_index),
                                target_age_us=int(target - row.timestamp_us), censor_reason=reason,
                                delta_mid_ticks=None if reason else float(row.mid - e['start_mid'])))
    with staging(out) as stage:
        columns = ['episode_id', 'pattern', 'start_us', 'start_event_index', 'horizon_us', 'target_us', 'target_event_index',
                   'target_age_us', 'censor_reason', 'delta_mid_ticks']
        outcomes = pd.DataFrame(records, columns=columns)
        outcomes.to_csv(stage / 'outcomes.csv.gz', index=False)
        grouped = outcomes.groupby(['pattern', 'horizon_us']).delta_mid_ticks
        summary = grouped.agg(['size', 'count', 'mean', 'median', 'min', 'max']).reset_index()
        summary.to_csv(stage / 'summary.csv', index=False)
        seal(stage, dict(format_version=1, kind='tape-outcomes', dataset_id=manifest['dataset_id'],
                         feature_manifest_sha256=sha256(pack / 'manifest.json'),
                         pattern_manifest_sha256=sha256(patterns / 'manifest.json'),
                         horizons_us=list(horizons_us), max_age_us=max_age_us,
                         controls='First valid callback in each nonempty integer second; unconditional, not matched. '
                                  'Compare within registered folds before claiming predictive value.',
                         retrospective_fields=columns, semantics='As-of last event <= entry+horizon; '
                         'includes all target-time ties. Censor beyond EOF, across invalid book/gaps, or stale targets. '
                         'Overlapping descriptive midpoint changes; no latency fill simulation or strategy PnL.'))
    return len(records)


def query(pack, start_us, end_us, limit=30, columns=QUERY_COLUMNS):
    if not 0 <= start_us < end_us or not 1 <= limit <= 1000:
        raise ValueError('Require 0 <= start < end and 1 <= limit <= 1000')
    pack, _ = verified(pack, 'tape-features')
    if not columns or set(columns) - set(COLUMNS):
        raise ValueError('Unknown or empty query columns')
    rows, matched = [], 0
    indices = []
    # shortcut: gzip queries scan from origin; add an index if interactive latency matters.
    # First matches are reproducible; keep scanning only to report the omitted count.
    for row in numeric_rows(pack):
        t = int(row['timestamp_us'])
        if t >= end_us:
            break
        if t >= start_us:
            matched += 1
            if len(rows) < limit:
                indices.append(row['event_index'])
                rows.append({k: finite(row[k]) for k in columns})
    if rows:
        by_index = dict(zip(indices, rows))
        with gzip.open(pack / 'events.csv.gz', 'rt', newline='') as stream:
            for event in csv.DictReader(stream):
                index = int(event['event_index'])
                if index in by_index:
                    by_index[index]['event'] = event
                if index >= indices[-1]:
                    break
    return dict(matched=matched, returned=len(rows), omitted=matched - len(rows), rows=rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('build')
    p.add_argument('--input', type=Path, default=ROOT / 'data/round3.csv.gz')
    p.add_argument('--dataset', type=Path, default=DATASET)
    p.add_argument('--end', default='3600', help='Exclusive train end in seconds')
    p.add_argument('--out-dir', type=Path, required=True)
    p.add_argument('--max-gap-us', type=int, default=1_000_000)
    for command in ('scan', 'labels', 'query'):
        p = sub.add_parser(command)
        p.add_argument('--pack', type=Path, required=True)
        if command != 'query':
            p.add_argument('--out-dir', type=Path, required=True)
        if command == 'scan':
            p.add_argument('--rules', type=Path, default=RULES)
        elif command == 'labels':
            p.add_argument('--patterns', type=Path, required=True)
            p.add_argument('--horizons-us', type=int, nargs='+', default=[5_000, 100_000, 1_000_000])
            p.add_argument('--max-age-us', type=int, default=100_000)
        else:
            p.add_argument('--start', required=True, help='Inclusive seconds')
            p.add_argument('--end', required=True, help='Exclusive seconds')
            p.add_argument('--limit', type=int, default=30)
            p.add_argument('--columns', nargs='+', default=QUERY_COLUMNS, help='Feature columns to print')
    args = parser.parse_args(argv)
    if args.command == 'build':
        result = build(args.input, args.out_dir, args.end, args.dataset, args.max_gap_us)
    elif args.command == 'scan':
        result = scan(args.pack, args.rules, args.out_dir)
    elif args.command == 'labels':
        result = {'outcomes': labels(args.pack, args.patterns, args.out_dir, args.horizons_us, args.max_age_us)}
    else:
        result = query(args.pack, time_us(args.start), time_us(args.end), args.limit, args.columns)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
