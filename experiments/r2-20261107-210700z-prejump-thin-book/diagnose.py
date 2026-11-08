"""Preregistered market-only, train-only thin-book jump diagnostic; no orders."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

END = 3_600_000_000
EDGES = [67, 1_350_000_041, 1_800_000_032, 2_250_000_024,
         2_700_000_016, 3_150_000_008, END]
MARKET_HASH = '7eb40e6868d569f6a64ca53638256e194dcc00abe59a19cdf6d09f4a9838a665'
RULES = ([(q, 0, 0) for q in (5, 10, 25, 50, 100)]
         + [(0, n, 0) for n in (1, 2, 3)]
         + [(0, 0, d) for d in (25, 50, 100, 250, 500)]
         + [(10, 1, 50), (25, 1, 100), (50, 1, 250), (25, 2, 100), (50, 2, 250)])


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def signals(d):
    """State after each callback; invalid books preserve the last valid vol mid."""
    t = d[:, 0]
    valid = (d[:, 1] > 0) & (d[:, 2] > d[:, 1])
    ix = np.flatnonzero(valid)
    mid = (d[ix, 1] + d[ix, 2]) / 2
    sq = np.zeros(len(t))
    sq[ix[1:]] = np.diff(mid) ** 2
    cumulative = np.r_[0., np.cumsum(sq)]
    cut = np.searchsorted(t, t - 10_000_000, side='right')
    variance = (cumulative[1:] - cumulative[cut]) / 10
    return valid, variance > 1.5 ** 2


def thin(d, rule):
    q, n, depth = rule
    result = np.zeros((len(d), 2), dtype=bool)
    for enabled, columns in ((q, (3, 4)), (n, (5, 6)), (depth, (7, 8))):
        if enabled:
            result |= d[:, columns] <= enabled
    return result


def antecedents(t, event_indices, lead_us=5000):
    return np.searchsorted(t, t[event_indices] - lead_us, side='right') - 1


def measure(d, rule, threshold, start, end):
    t = d[:, 0]
    valid, vol_gate = signals(d)
    active = thin(d, rule)
    next_t = np.r_[t[1:], END]
    weights = np.maximum(0, np.minimum(next_t, end) - np.maximum(t, start)) * valid
    valid_us = int(weights.sum())
    shares = ((active * weights[:, None]).sum(axis=0) / valid_us
              if valid_us else np.zeros(2))
    transition = valid & np.r_[False, valid[:-1]]
    transition &= (t >= start) & (t < end)
    jumps = (np.r_[0, -np.diff(d[:, 1])] >= threshold,
             np.r_[0, np.diff(d[:, 2])] >= threshold)
    counts = []
    for side in range(2):
        event = np.flatnonzero(transition & jumps[side])
        past = antecedents(t, event)
        eligible = past >= 0
        eligible[eligible] &= valid[past[eligible]]
        hit = np.zeros(len(event), dtype=bool)
        hit[eligible] = active[past[eligible], side]
        off = np.zeros(len(event), dtype=bool)
        off[eligible] = ~vol_gate[past[eligible]]
        counts.append(dict(side=('bid', 'ask')[side], jumps=len(event),
                           eligible_antecedents=int(eligible.sum()), captured=int(hit.sum()),
                           captured_vol_off=int((hit & off).sum())))
    total = sum(c['jumps'] for c in counts)
    hits = sum(c['captured'] for c in counts)
    off_hits = sum(c['captured_vol_off'] for c in counts)
    recall = hits / total if total else 0.
    pooled = float(np.mean(shares))
    return dict(start_us=start, end_us=end, threshold=threshold, sides=counts,
                valid_two_sided_seconds=valid_us / 1e6,
                side_time_shares=shares.tolist(), pooled_side_time_share=pooled,
                jumps=total, captured=hits, captured_vol_off=off_hits,
                recall=recall, lift=recall / pooled if pooled else None,
                captured_vol_off_fraction=off_hits / hits if hits else 0.,
                passes=bool(total and hits and recall >= .3 and max(shares) <= .1
                            and pooled > 0 and recall / pooled >= 3 and off_hits / hits >= .3))


def analyze(d):
    if d.ndim != 2 or d.shape[1] != 16 or len(d) < 2:
        raise ValueError('Expected the verified 16-column market extraction')
    if d[0, 0] < 67 or d[-1, 0] >= END or np.any(np.diff(d[:, 0]) < 0):
        raise ValueError('Input must be chronological and entirely inside locked Round 2 train')
    rows = []
    for rule in RULES:
        full = [measure(d, rule, j, 67, END) for j in (3, 5, 10)]
        scored = measure(d, rule, 5, EDGES[1], END)
        folds = [measure(d, rule, 5, a, b) for a, b in zip(EDGES[1:-1], EDGES[2:])]
        rows.append(dict(rule=dict(zip(('q', 'n', 'depth5'), rule)),
                         full_train=full, scored_train=scored, scored_folds=folds))
    passing = [r['rule'] for r in rows if r['full_train'][1]['passes']]
    return dict(rows=len(d), first_us=int(d[0, 0]), last_us=int(d[-1, 0]),
                lead_us=5000, model='gpt-6.1-sol', effort='high',
                decision='proceed_to_trading' if passing else 'archive_stage1_failure',
                passing_rules=passing, rules=rows,
                limitations=['Market-only diagnostic, no user-order book perturbation.',
                             'Counts include repeated jumps, not independent episodes.',
                             'Train-only threshold screening is development evidence, not PnL.'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--market', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    actual = digest(args.market)
    if actual != MARKET_HASH:
        raise ValueError('Extraction hash differs from preregistered input')
    result = analyze(np.load(args.market, mmap_mode='r'))
    result.update(market_sha256=actual, diagnostic_sha256=digest(__file__))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps({k: result[k] for k in ('rows', 'decision', 'passing_rules')}))


if __name__ == '__main__':
    main()
