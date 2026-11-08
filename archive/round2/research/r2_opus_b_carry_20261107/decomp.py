"""Exact per-fill PnL decomposition of HB5-family replay logs (diagnostic, not a benchmark).

PnL = edge + jump + young_H + old_H + terminal - penalty, where for each fill f (sign s, qty q, price p):
  edge   = s q (mid_pre - p)                 mid_pre = market-only mid of the last callback before the fill
  jump   = s q (mid_next - mid_pre)          mid_next = first callback with t >= t_f (same-row callback for passive)
  young_H= s q (mid(t_f+H) - mid_next)       drift attributable to the fill's own first H seconds
  old_H  = s q (mid_last - mid(t_f+H))       carry of inventory older than H (sum == net aged inventory x dmid)
  MTM    = young_H + old_H                   == sum inv_k (mid_{k+1}-mid_k) on callback mids (checked)
  terminal = final_inv (mark - mid_last)     residual reported separately
Regime: VOL flag = trailing 10 s sum |dmid| (over callback mid changes, t in (now-10s, now]) > 21 at mid_pre callback.
"""
import json, sys
from pathlib import Path
import numpy as np

HS = (1_000_000, 5_000_000, 30_000_000, 300_000_000)
VOL_WIN, VOL_HI = 10_000_000, 21.0


def load(d):
    d = Path(d)
    b = np.loadtxt(d / 'book.csv', delimiter=',', skiprows=1)
    f = np.loadtxt(d / 'fills.csv', delimiter=',', skiprows=1, ndmin=2)
    s = json.loads((d / 'summary.json').read_text())
    return b, f, s


def decompose(d):
    b, f, s = load(d)
    t, b1, a1, inv = b[:, 0], b[:, 1], b[:, 2], b[:, 3]
    ok = (b1 > 0) & (a1 > b1)
    t, b1, a1, inv = t[ok], b1[ok], a1[ok], inv[ok]
    mid = (b1 + a1) / 2
    # vol state per callback
    chg = np.r_[False, np.diff(mid) != 0]
    dm = np.abs(np.r_[0.0, np.diff(mid)])
    cum = np.cumsum(dm * chg)
    lo = np.searchsorted(t, t - VOL_WIN, side='right')  # first callback with t > now - win
    vsum = cum - np.r_[0.0, cum][lo]
    vol = vsum > VOL_HI + 1e-9
    ft, fs, fp, fq, fk, finv = f[:, 0], f[:, 1], f[:, 2], f[:, 3], f[:, 4], f[:, 5]
    fpre = (f[:, 7] + f[:, 8]) / 2
    ipre = np.searchsorted(t, ft, side='left') - 1          # last callback strictly before fill
    inx = np.minimum(np.searchsorted(t, ft, side='left'), len(t) - 1)  # first callback t >= t_f
    # deferred activation (order submitted from a private callback inside an activation batch, simulator.py
    # L967-974 is single-pass): it executes at the NEXT row's activation step but is stamped with the previous
    # row's time, i.e. after the callback with t == t_f. Detect by the strategy's recorded mid_pre.
    same = (inx < len(t)) & (t[inx] == ft) & (mid[ipre] != fpre) & (mid[inx] == fpre)
    ipre = np.where(same, inx, ipre)
    inx = np.where(same, np.minimum(inx + 1, len(t) - 1), inx)
    n_deferred = int(same.sum())
    assert np.all(mid[ipre] == fpre), 'mid_pre mismatch'
    mnext = mid[inx]
    sq = fs * fq
    edge = sq * (fpre - fp)
    jump = sq * (mnext - fpre)
    mlast = mid[-1]
    mtm_total = float(np.sum(inv[:-1] * np.diff(mid)))
    mtm_fill = float(np.sum(sq * (mlast - mnext)))
    young = {}
    for H in HS:
        ih = np.minimum(np.searchsorted(t, ft + H, side='right') - 1, len(t) - 1)
        young[H] = sq * (mid[ih] - mnext)
    pnl, pen = s['pnl'], s['penalty']
    fin = s['decomp']['final_inventory']; mark = s['decomp']['mark_price']
    term = fin * (mark - mlast)
    resid = pnl + pen - (edge.sum() + jump.sum() + mtm_total + term)
    cat = np.where(fk == 8, 'take', np.where(fk == 9, 'unwind', np.where(sq * finv >= 0, 'p_inc', 'p_red')))
    reg = np.where(vol[ipre], 'hi', 'lo')
    out = {'dir': str(d), 'pnl': pnl, 'penalty': pen, 'lots': float(fq.sum()), 'n_fill_events': int(len(ft)), 'n_deferred': n_deferred,
           'edge': float(edge.sum()), 'jump': float(jump.sum()), 'mtm': mtm_total, 'mtm_from_fills': mtm_fill,
           'terminal': term, 'resid': float(resid),
           'young': {f'{H//1000000}s': float(young[H].sum()) for H in HS},
           'old': {f'{H//1000000}s': float(mtm_fill - young[H].sum()) for H in HS},
           'time_hi_frac': float(np.sum(np.diff(np.r_[t, t[-1]])[vol]) / (t[-1] - t[0])),
           'mean_abs_inv': float(np.sum(np.abs(inv[:-1]) * np.diff(t)) / (t[-1] - t[0])),
           'mean_abs_inv_hi': float(np.sum((np.abs(inv[:-1]) * np.diff(t))[vol[:-1]]) / max(1, np.sum(np.diff(t)[vol[:-1]]))),
           'mean_abs_inv_lo': float(np.sum((np.abs(inv[:-1]) * np.diff(t))[~vol[:-1]]) / max(1, np.sum(np.diff(t)[~vol[:-1]]))),
           'by': {}}
    # MTM split by regime of the interval (inventory carried through hi-vol vs lo-vol intervals)
    dmid = np.diff(mid)
    out['mtm_hi'] = float(np.sum((inv[:-1] * dmid)[vol[:-1]]))
    out['mtm_lo'] = float(np.sum((inv[:-1] * dmid)[~vol[:-1]]))
    for c in ('p_inc', 'p_red', 'take', 'unwind', 'all'):
        for r in ('hi', 'lo', 'all'):
            m = np.ones(len(ft), bool)
            if c != 'all': m &= cat == c
            if r != 'all': m &= reg == r
            q = fq[m].sum()
            row = {'n': int(m.sum()), 'lots': float(q), 'edge': float(edge[m].sum()), 'jump': float(jump[m].sum())}
            for H in HS:
                row[f'y{H//1000000}s'] = float(young[H][m].sum())
            out['by'][f'{c}/{r}'] = row
    return out


if __name__ == '__main__':
    res = [decompose(d) for d in sys.argv[1:]]
    print(json.dumps(res, indent=1))
