"""Exclusive PnL attribution of continuous R3-train replays to jump windows.

uv run python research/r3_peaks_20261108/scripts/scorecard.py <catalog_dir> <out.json>
Uses 1 s pnl.csv curves (sample s covers (s-1, s]). Every increment belongs to at most one
event (nearest t0, earlier on tie) or to "outside", so in + out == total exactly.
Continuous train replays include the C003 fair-value fit prefix: diagnostic, not OOS.
"""
import csv, json, sys
from pathlib import Path
import numpy as np

RUNS = Path('sprint/runs')
MODELS = {  # label -> run dir (continuous native replay of R3 train)
    'C003': 'betC-baseline', 'r2-regime': 'base-r2regime', 'bo0036': 'base-bo0036',
    'joint6': 'base-joint6', 'ifj': 'base-ifj', 'oracle1s': 'betC-oracle1s',
    'C006': 'laneH-c006-before', 'laneH-P': 'laneH-P', 'laneH-T': 'laneH-T',
}
WINDOWS = {'core': (-2, 5), 'wide': (-5, 30)}


def curve(run):
    p = {int(float(r['elapsed_s'])): float(r['pnl']) for r in csv.DictReader(open(RUNS / run / 'pnl.csv'))}
    T = max(p)
    c = np.zeros(T + 1)
    last = 0.0
    for s in range(T + 1):
        last = p.get(s, last); c[s] = last
    return np.diff(c, prepend=0.0)  # inc[s] = pnl(s) - pnl(s-1), inc[0]=0


def assign(t0s, T, lo, hi):
    """owner[s] = event index owning increment s, or -1."""
    owner = np.full(T + 1, -1); best = np.full(T + 1, np.inf)
    for k, t0 in enumerate(t0s):
        a, b = int(np.floor(t0 + lo)) + 1, min(int(np.ceil(t0 + hi)), T)
        for s in range(max(a, 1), b + 1):
            dist = abs((s - 0.5) - t0)
            if dist < best[s]:  # strict: earlier event wins ties
                best[s] = dist; owner[s] = k
    return owner


def main(cat_dir, out):
    incs = {m: curve(r) for m, r in MODELS.items()}
    T = min(len(v) for v in incs.values()) - 1
    res = {}
    for K in (10, 15, 30):
        ev = json.loads((Path(cat_dir) / f'events_K{K}.json').read_text())
        t0s = [e['t0_s'] for e in ev]
        for wname, (lo, hi) in WINDOWS.items():
            owner = assign(t0s, T, lo, hi)
            inside = owner >= 0
            key = f'K{K}_{wname}'
            r = {'events': len(ev), 'seconds_inside': int(inside[1:].sum()), 'models': {}}
            for m, inc in incs.items():
                inc = inc[:T + 1]
                per = np.bincount(owner[inside], weights=inc[inside], minlength=len(ev))
                tot, ins = inc.sum(), inc[inside].sum()
                assert abs(ins + inc[~inside].sum() - tot) < 1e-6
                r['models'][m] = dict(total=round(tot), inside=round(ins), outside=round(tot - ins),
                                      inside_h1=round(per[[e['t0_s'] < 1800 for e in ev]].sum()),
                                      inside_h2=round(per[[e['t0_s'] >= 1800 for e in ev]].sum()),
                                      neg_events=int((per < 0).sum()), worst=round(per.min()),
                                      per_event=[round(x) for x in per])
            res[key] = r
    Path(out).write_text(json.dumps(res))
    for key, r in res.items():
        print(f"\n{key}: {r['events']} events, {r['seconds_inside']} s inside")
        print(f"{'model':10} {'total':>8} {'inside':>8} {'outside':>8} {'in_H1':>8} {'in_H2':>8} {'neg':>4} {'worst':>8}")
        for m, x in r['models'].items():
            print(f"{m:10} {x['total']:8} {x['inside']:8} {x['outside']:8} {x['inside_h1']:8} {x['inside_h2']:8} {x['neg_events']:4} {x['worst']:8}")


if __name__ == '__main__':
    main(*sys.argv[1:])
