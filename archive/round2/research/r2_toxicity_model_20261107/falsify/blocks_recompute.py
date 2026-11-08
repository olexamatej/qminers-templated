"""Independent recomputation of VOL21 - TSL0 paired block statistics from raw runner records.

Reads experiments/runs/<run>/folds/<k>/pnl.csv (1 s marked-PnL samples) and result.json directly.
Blocks are anchored on absolute fold-start timestamps and checked to share an identical time grid.
Usage: python blocks_recompute.py <cand_run> <base_run> [block_s ...]  -> JSON on stdout
"""
import csv, json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RUNS = ROOT / 'experiments' / 'runs'


def load(run, fold):
    d = RUNS / run / 'folds' / str(fold)
    rows = list(csv.reader(open(d / 'pnl.csv')))[1:]
    t = np.array([int(r[0]) for r in rows], dtype=np.int64)
    p = np.array([float(r[1]) for r in rows])
    res = json.load(open(d / 'result.json'))
    val = json.load(open(d / 'request.json'))['fold']['validation']
    assert abs(p[-1] - res['pnl']) < 1e-6, (run, fold, p[-1], res['pnl'])
    return t, p, res, val


def block_increments(t, p, v0, bs):
    # PnL at absolute edges v0 + k*bs (last sample <= edge); first edge value is p[0] (flat start)
    end = t[-1]
    edges = list(range(v0, end, int(bs * 1e6))) + [end + 1]
    idx = np.searchsorted(t, edges, side='right') - 1
    vals = np.where(idx >= 0, p[np.clip(idx, 0, None)], 0.0)
    return np.diff(vals), edges


def main():
    cand, base = sys.argv[1], sys.argv[2]
    sizes = [int(x) for x in sys.argv[3:]] or [30, 60]
    ev_c = json.load(open(RUNS / cand / 'evaluation_result.json'))['metrics']['pnl']
    ev_b = json.load(open(RUNS / base / 'evaluation_result.json'))['metrics']['pnl']
    out = {'cand': cand, 'base': base, 'eval_total_delta': round(ev_c - ev_b, 2), 'folds': [], 'blocks': {}}
    per = {}
    for f in range(1, 6):
        tc, pc, rc, vc = load(cand, f)
        tb, pb, rb, vb = load(base, f)
        assert vc == vb and np.array_equal(tc, tb), f'grid mismatch fold {f}'
        per[f] = (tc, pc, pb, vc[0])
        dd = pc - pb
        first_div = int(np.argmax(dd != 0)) if (dd != 0).any() else None
        out['folds'].append({'fold': f, 'cand': rc['pnl'], 'base': rb['pnl'], 'delta': round(rc['pnl'] - rb['pnl'], 2),
                             'pen_c': round(rc['breach_penalty'], 2), 'pen_b': round(rb['breach_penalty'], 2),
                             'first_divergence_s': first_div,
                             'seconds_identical_pnl_increment': int((np.diff(dd) == 0).sum()), 'n_seconds': len(dd) - 1})
    tot = sum(x['delta'] for x in out['folds'])
    assert abs(tot - out['eval_total_delta']) < 0.05
    for bs in sizes:
        allv = []
        for f in range(1, 6):
            t, pc, pb, v0 = per[f]
            ic, edges = block_increments(t, pc, v0, bs)
            ib, _ = block_increments(t, pb, v0, bs)
            d = ic - ib
            assert abs(d.sum() - (pc[-1] - pb[-1])) < 1e-6
            for k, x in enumerate(d):
                allv.append((float(x), f, k, (edges[k] - v0) / 1e6))
        vals = np.array([a[0] for a in allv])
        srt = np.argsort(-vals)
        cum = np.cumsum(vals[srt])
        k50 = int(np.searchsorted(cum, 0.5 * tot) + 1)
        sym = {k: float(np.sort(vals)[k:len(vals) - k].sum()) for k in (1, 2, 3, 5)}
        top = {k: float(tot - vals[srt[:k]].sum()) for k in (1, 2, 3, 5)}
        out['blocks'][bs] = {
            'n': len(vals), 'pos': int((vals > 0).sum()), 'neg': int((vals < 0).sum()), 'zero': int((vals == 0).sum()),
            'top_k_for_50pct': k50, 'total_minus_topk': top, 'symmetric_trim_k_each_side': sym,
            'top10': [{'delta': round(allv[i][0], 2), 'fold': allv[i][1], 'block': allv[i][2], 'start_s_in_fold': allv[i][3]} for i in srt[:10]],
            'bottom5': [{'delta': round(allv[i][0], 2), 'fold': allv[i][1], 'block': allv[i][2], 'start_s_in_fold': allv[i][3]} for i in srt[-5:]],
        }
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
