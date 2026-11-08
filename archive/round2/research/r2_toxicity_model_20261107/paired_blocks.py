"""Paired block analysis of fold PnL curves (runner pnl.csv, 1 s samples).

Usage: python paired_blocks.py <cand_run> <base_run> [block_s ...]
Per fold, PnL increments over non-overlapping blocks are differenced (cand - base);
reports block concentration and a fold-stratified moving/circular block bootstrap of the total.
Descriptive only: blocks inside a fold are autocorrelated (inventory carries over).
"""
import csv, json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]

def curve(run, fold):
    with open(ROOT / 'experiments/runs' / run / 'folds' / str(fold) / 'pnl.csv') as f:
        r = list(csv.reader(f))[1:]
    t = np.array([int(x[0]) for x in r]); p = np.array([float(x[1]) for x in r])
    return t, p

def blocks(run, fold, bs):
    t, p = curve(run, fold)
    rel = (t - t[0]) / 1e6
    edges = np.arange(0, rel[-1] + bs, bs)
    idx = np.searchsorted(rel, edges, side='right') - 1
    idx = np.clip(idx, 0, len(p) - 1)
    vals = p[idx]
    vals[-1] = p[-1]
    return np.diff(np.concatenate([[0.0], vals[1:]])) if False else np.diff(vals), p[-1]

def main():
    cand, base = sys.argv[1], sys.argv[2]
    sizes = [int(x) for x in sys.argv[3:]] or [30, 60]
    rng = np.random.default_rng(0)
    out = {'cand': cand, 'base': base, 'by_block': {}}
    for bs in sizes:
        per_fold = []
        for f in range(1, 6):
            dc, fc = blocks(cand, f, bs); db, fb = blocks(base, f, bs)
            n = min(len(dc), len(db))
            d = dc[:n] - db[:n]
            # residual (last partial sample) so the sum reconciles with fold PnL delta
            per_fold.append({'fold': f, 'd': d, 'final_delta': fc - fb, 'resid': (fc - fb) - d.sum()})
        alld = np.concatenate([x['d'] for x in per_fold])
        tot = sum(x['final_delta'] for x in per_fold)
        srt = np.sort(alld)[::-1]
        cum = np.cumsum(srt)
        k_half = int(np.searchsorted(cum, 0.5 * tot) + 1) if tot > 0 else None
        k_all = int(np.searchsorted(cum, tot) + 1) if tot > 0 else None
        # fold-stratified circular block bootstrap of total delta (blocks of L consecutive blocks)
        L = max(1, int(round(60 / bs)))
        boots = []
        for _ in range(5000):
            s = 0.0
            for x in per_fold:
                d = x['d']; m = len(d)
                nb = int(np.ceil(m / L))
                starts = rng.integers(0, m, nb)
                ii = (starts[:, None] + np.arange(L)[None, :]).ravel()[:m] % m
                s += d[ii].sum()
            boots.append(s)
        boots = np.array(boots)
        # leave-one-fold-out totals
        lofo = [tot - x['final_delta'] for x in per_fold]
        out['by_block'][bs] = {
            'n_blocks': int(len(alld)), 'total_delta': tot,
            'fold_deltas': [round(x['final_delta'], 2) for x in per_fold],
            'fold_resid': [round(x['resid'], 2) for x in per_fold],
            'pos_blocks': int((alld > 0).sum()), 'neg_blocks': int((alld < 0).sum()), 'zero_blocks': int((alld == 0).sum()),
            'top_blocks_for_50pct': k_half, 'top_blocks_for_100pct': k_all,
            'top5_sum': float(srt[:5].sum()), 'bottom5_sum': float(srt[-5:].sum()),
            'per_fold_pos_share': [round(float((x['d'] > 0).mean()), 3) for x in per_fold],
            'per_fold_t_naive': [round(float(x['d'].mean() / (x['d'].std(ddof=1) / np.sqrt(len(x['d']))) if x['d'].std() > 0 else 0), 2) for x in per_fold],
            'boot_L_blocks': L, 'boot_p05': float(np.percentile(boots, 5)), 'boot_p50': float(np.percentile(boots, 50)),
            'boot_p95': float(np.percentile(boots, 95)), 'boot_frac_le0': float((boots <= 0).mean()),
            'leave_one_fold_out_totals': [round(v, 2) for v in lofo],
            'trimmed_total_drop_top5': float(tot - srt[:5].sum()),
        }
    print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
