"""Independent receipt check: scalar jump lookup and direct trailing-window sums."""
import argparse
from bisect import bisect_right
import hashlib
import json
from pathlib import Path

import numpy as np


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verify(market, receipt):
    d = np.load(market, mmap_mode='r')
    saved = json.loads(Path(receipt).read_text())
    assert digest(market) == saved['market_sha256']
    times = d[:, 0]
    good = (d[:, 1] != 0) & (d[:, 2] > d[:, 1])
    good_rows = np.where(good)[0]
    good_times = times[good_rows]
    mid = (d[good_rows, 1] + d[good_rows, 2]) / 2
    jump_records = []
    for side, col, direction in ((0, 1, -1), (1, 2, 1)):
        candidates = np.where((direction * np.diff(d[:, col]) >= 3) & good[1:] & good[:-1])[0] + 1
        for row in candidates:
            p = bisect_right(times, int(times[row]) - 5000) - 1
            eligible = p >= 0 and bool(good[p])
            off = False
            if eligible:
                last = bisect_right(good_times, times[p])
                first_change = max(1, bisect_right(good_times, int(times[p]) - 10_000_000))
                squares = [(mid[i] - mid[i - 1]) ** 2 for i in range(first_change, last)]
                off = sum(squares) <= 22.5
            jump_records.append((int(times[row]), side, int(direction * (d[row, col] - d[row-1, col])), p, eligible, off))
    comparisons = 0
    for rule in saved['rules']:
        q, n, depth = (rule['rule'][k] for k in ('q', 'n', 'depth5'))
        # Integrate each side independently; no call to the diagnostic's helpers.
        masks = []
        for side in (0, 1):
            mask = np.zeros(len(d), dtype=bool)
            for threshold, column in ((q, 3+side), (n, 5+side), (depth, 7+side)):
                if threshold != 0:
                    mask = np.logical_or(mask, d[:, column] <= threshold)
            masks.append(mask)
        for r in rule['full_train'] + [rule['scored_train']] + rule['scored_folds']:
            a, b, j = r['start_us'], r['end_us'], r['threshold']
            lengths = np.clip(np.minimum(np.r_[times[1:], 3_600_000_000], b) - np.maximum(times, a), 0, None)
            valid_lengths = lengths[good]
            for side in (0, 1):
                events = [x for x in jump_records if a <= x[0] < b and x[1] == side and x[2] >= j]
                captured = [x for x in events if x[4] and masks[side][x[3]]]
                count = r['sides'][side]
                assert count['jumps'] == len(events)
                assert count['eligible_antecedents'] == sum(x[4] for x in events)
                assert count['captured'] == len(captured)
                assert count['captured_vol_off'] == sum(x[5] for x in captured)
                share = float(valid_lengths[masks[side][good]].sum() / valid_lengths.sum())
                assert abs(r['side_time_shares'][side] - share) < 1e-12
            hits = sum(x['captured'] for x in r['sides'])
            total = sum(x['jumps'] for x in r['sides'])
            off = sum(x['captured_vol_off'] for x in r['sides'])
            share = sum(r['side_time_shares']) / 2
            passes = (hits > 0 and total > 0 and hits/total >= .3
                      and max(r['side_time_shares']) <= .1 and share > 0
                      and (hits/total)/share >= 3 and off/hits >= .3)
            assert r['passes'] == passes
            comparisons += 1
    assert saved['passing_rules'] == [r['rule'] for r in saved['rules'] if r['full_train'][1]['passes']]
    assert saved['decision'] == ('proceed_to_trading' if saved['passing_rules'] else 'archive_stage1_failure')
    return dict(status='passed', independent_rows_checked=comparisons,
                market_sha256=digest(market), receipt_sha256=digest(receipt),
                verification_sha256=digest(__file__))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--market', required=True)
    p.add_argument('--receipt', required=True)
    args = p.parse_args()
    print(json.dumps(verify(args.market, args.receipt), indent=2))
