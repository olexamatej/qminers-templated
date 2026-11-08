"""Flip (cross-zero) vs pure-reduce vs increase passive fill events, per lot markouts by VOL21 regime (diagnostic).

Event = passive fills of one sign at one timestamp (one market row can sweep several of our orders).
inv0 = inventory before the event. reduce part = min(q, |inv0|) if the event reduces; flip excess = q - |inv0|.
Markouts on market-only callback mids, same alignment as decomp.py (mid_pre = strategy's last callback mid).
"""
import json, sys
from pathlib import Path
import numpy as np
from decomp import VOL_WIN, VOL_HI

HS = (0, 1_000_000, 5_000_000, 30_000_000)


def run(d):
    d = Path(d)
    b = np.loadtxt(d / 'book.csv', delimiter=',', skiprows=1)
    f = np.loadtxt(d / 'fills.csv', delimiter=',', skiprows=1)
    t, b1, a1 = b[:, 0], b[:, 1], b[:, 2]
    ok = (b1 > 0) & (a1 > b1); t, b1, a1 = t[ok], b1[ok], a1[ok]
    mid = (b1 + a1) / 2
    dm = np.abs(np.r_[0.0, np.diff(mid)]); cum = np.cumsum(dm)
    lo = np.searchsorted(t, t - VOL_WIN, side='right'); vol = (cum - np.r_[0.0, cum][lo]) > VOL_HI + 1e-9
    f = f[f[:, 4] < 8]  # passive only
    # group events
    key = np.r_[True, (np.diff(f[:, 0]) != 0) | (np.diff(f[:, 1]) != 0)]
    gid = np.cumsum(key) - 1
    n = gid[-1] + 1
    et = f[key, 0]; es = f[key, 1]; inv0 = f[key, 5]; pre = (f[key, 7] + f[key, 8]) / 2
    q = np.bincount(gid, f[:, 3], n); pq = np.bincount(gid, f[:, 3] * f[:, 2], n); vwap = pq / q
    ipre = np.searchsorted(t, et, side='left') - 1
    inx = np.minimum(np.searchsorted(t, et, side='left'), len(t) - 1)
    same = (t[inx] == et) & (mid[ipre] != pre) & (mid[inx] == pre)
    ipre = np.where(same, inx, ipre); inx = np.where(same, np.minimum(inx + 1, len(t) - 1), inx)
    assert np.all(mid[ipre] == pre)
    red = es * inv0 < 0
    flip = red & (q > np.abs(inv0))
    cls = np.where(~red, 'inc', np.where(flip, 'flip', 'pure_red'))
    reg = np.where(vol[ipre], 'hi', 'lo')
    mo = {}
    mo['edge'] = es * (pre - vwap)
    mo['jump'] = es * (mid[inx] - pre)
    for H in HS[1:]:
        ih = np.minimum(np.searchsorted(t, et + H, side='right') - 1, len(t) - 1)
        mo[f'post{H//1000000}s'] = es * (mid[ih] - mid[inx])
    out = {}
    for c in ('inc', 'pure_red', 'flip'):
        for g in ('hi', 'lo'):
            m = (cls == c) & (reg == g)
            lots = q[m].sum()
            exc = (q - np.abs(inv0))[m & flip].sum() if c == 'flip' else 0
            row = {'events': int(m.sum()), 'lots': float(lots), 'flip_excess_lots': float(exc),
                   'mean_q': float(q[m].mean()) if m.any() else 0}
            for k, v in mo.items():
                row[k] = float((v[m] * q[m]).sum() / lots) if lots else 0.0
            # PnL attributable to the flip excess at 30 s (edge+jump+post30s per lot x excess lots)
            if c == 'flip':
                row['excess_pnl_30s'] = float(((mo['edge'] + mo['jump'] + mo['post30s']) * (q - np.abs(inv0)))[m].sum())
                row['excess_pnl_5s'] = float(((mo['edge'] + mo['jump'] + mo['post5s']) * (q - np.abs(inv0)))[m].sum())
            out[f'{c}/{g}'] = row
    return out


if __name__ == '__main__':
    res = {Path(d).name: run(d) for d in sys.argv[1:]}
    print(json.dumps(res, indent=1))
