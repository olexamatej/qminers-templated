"""Prefix-only renewal hazard screen; never an economic replay."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

STEP = 5_000
WIDTH = 20_000
CUTOFF = 1_350_000_000
FIT = 900_000_000


def sample_clock(changes, start, stop):
    """As-of ages and event label strictly after 5ms, through 25ms."""
    t = np.arange(max(start, int(changes[0])), stop - 25_000, STEP, dtype=np.int64)
    last = np.searchsorted(changes, t, side='right') - 1
    age = t - changes[last]
    # Count events in (activation, horizon]; price can change and return.
    y = np.searchsorted(changes, t + 25_000, side='right') > np.searchsorted(changes, t + 5_000, side='right')
    return t, np.minimum(age // WIDTH, 50), y


def table(bins, y):
    n = np.bincount(bins, minlength=51)
    hits = np.bincount(bins, weights=y, minlength=51)
    rate = np.divide(hits, n, out=np.zeros(51), where=n > 0)
    return n, hits, rate


def evaluate(changes_by_side):
    fit = [sample_clock(c, 0, FIT) for c in changes_by_side]
    test = [sample_clock(c, FIT, CUTOFF) for c in changes_by_side]
    ft, fb, fy = [np.concatenate([s[i] for s in fit]) for i in range(3)]
    tt, tb, ty = [np.concatenate([s[i] for s in test]) for i in range(3)]
    n, hits, rate = table(fb, fy)
    peak = int(np.argmax(np.where(n >= 500, rate, -1)))
    blocks = []
    for k in range(3):
        m = (ft >= k * 300_000_000) & (ft + 25_000 < (k + 1) * 300_000_000)
        bn, bh, br = table(fb[m], fy[m])
        bp = int(np.argmax(np.where(bn >= 500, br, -1)))
        blocks.append({'peak_bin': bp, 'peak_age_ms': bp * 20, 'rate': float(br[bp]), 'n': int(bn[bp])})
    tn, th, tr = table(tb, ty)
    # Broken phase is evaluated separately within each side, no fitted values.
    broken_bins = np.concatenate([np.roll(s[1], 10_000_000 // STEP) for s in test])
    cn, ch, cr = table(broken_bins, ty)
    base = float(ty.mean())
    lift = float(tr[peak] / base) if base else 0.
    control_lift = float(tr[peak] / cr[peak]) if cr[peak] else None
    checks = {'interior_peak': 0 < peak < 50,
              'test_count': bool(tn[peak] >= 200),
              'test_lift_ge_1_5': lift >= 1.5,
              'broken_phase_lift_ge_1_5': bool(tr[peak] > 0 and tr[peak] >= 1.5 * cr[peak]),
              'three_blocks_stable': all(abs(b['peak_bin'] - peak) <= 1 for b in blocks)}
    return {'peak_bin': peak, 'peak_age_ms': [peak*20,(peak+1)*20],
            'fit_count': int(n[peak]), 'fit_rate': float(rate[peak]),
            'test_count': int(tn[peak]), 'test_rate': float(tr[peak]),
            'test_unconditional_rate': base, 'test_lift': lift,
            'broken_phase_rate': float(cr[peak]), 'broken_phase_lift': control_lift,
            'fit_blocks': blocks, 'checks': checks, 'pass': all(checks.values()),
            'hazard_table': [{'age_ms': i*20, 'fit_n': int(n[i]), 'fit_hits': int(hits[i]), 'test_n': int(tn[i]), 'test_hits': int(th[i])} for i in range(51)]}


def tests():
    c = np.array([0, 5_000, 25_000, 30_000, 60_000], dtype=np.int64)
    t, b, y = sample_clock(c, 0, 60_000)
    assert t[-1] + 25_000 < 60_000
    assert y[0] and not y[t == 30_000][0]
    _, _, at_activation = sample_clock(np.array([0, 5_000, 100_000]), 0, 60_000)
    assert not at_activation[0]
    # Future suffix cannot change ages or matured labels in the prefix.
    c2 = np.r_[c[c < 30_000], 35_000, 60_000]
    t2, b2, y2 = sample_clock(c2, 0, 30_000)
    m = t + 25_000 < 30_000
    assert np.array_equal(b[m], b2) and np.array_equal(y[m], y2)
    # 173ms deterministic renewal avoids aliasing the 10-second phase control.
    periodic = np.arange(0, CUTOFF, 173_000, dtype=np.int64)
    positive = evaluate([periodic, periodic + 1_000])
    assert positive['pass'], positive['checks']
    rng = np.random.default_rng(181377)
    memoryless = np.cumsum(rng.exponential(173_000, 30_000)).astype(np.int64)
    memoryless = np.r_[0, memoryless[memoryless < CUTOFF]]
    negative = evaluate([memoryless, memoryless + 1_000])
    assert not negative['pass']
    return {'assertions': 6, 'periodic_pass': positive['pass'], 'periodic_lift': positive['test_lift'],
            'memoryless_pass': negative['pass'], 'memoryless_lift': negative['test_lift']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--market', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    checks = tests()
    a = np.load(args.market, mmap_mode='r')
    end = np.searchsorted(a[:, 0], CUTOFF, side='left')
    prefix = np.array(a[:end, :3])
    changes = []
    for col in (1,2):
        changed = np.r_[True, prefix[1:, col] != prefix[:-1, col]]
        changes.append(prefix[changed, 0])
    result = evaluate(changes)
    result.update(synthetic_checks=checks, prefix_rows=len(prefix),
                  prefix_max_us=int(prefix[-1,0]), side_changes=[len(c) for c in changes],
                  prefix_ts_bid_ask_sha256=hashlib.sha256(prefix.tobytes()).hexdigest(),
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  scope='market-only no-action diagnostic, first 1350 seconds only')
    Path(args.output).write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'hazard_table'}, indent=2))

if __name__ == '__main__':
    main()
