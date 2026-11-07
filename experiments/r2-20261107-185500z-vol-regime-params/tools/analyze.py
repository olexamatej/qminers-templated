"""Analyze an instrumented replay npz: market profile, PnL attribution, inventory, fill markouts, forecast fit.

usage: analyze.py <run.npz> [block_s=600]
"""
import sys

import numpy as np

d = np.load(sys.argv[1])
B = int(sys.argv[2]) if len(sys.argv) > 2 else 600
S = d['samples']  # t, b1, a1, bq, aq, inv, pred, cal_r
F = d['fills']    # ts, sign, price, qty, ahead, pred, inv, kind, b1, a1
P = d['pnl']      # t, pnl
t0 = S[0, 0]
ts = (S[:, 0] - t0) / 1e6
ok = (S[:, 1] > 0) & (S[:, 2] > 0)
mid = np.where(ok, (S[:, 1] + S[:, 2]) / 2, np.nan)
mid = np.array(mid)
# forward fill
for i in range(1, len(mid)):
    if np.isnan(mid[i]):
        mid[i] = mid[i - 1]
spread = S[:, 2] - S[:, 1]
inv = S[:, 5]
pred = S[:, 6]


def mid_at(t_abs):
    i = np.searchsorted(S[:, 0], t_abs, side='right') - 1
    i = np.clip(i, 0, len(mid) - 1)
    out = mid[i]
    out[t_abs > S[-1, 0]] = np.nan
    return out


pt = (P[:, 0] - t0) / 1e6
pv = P[:, 1]
nb = int(np.ceil(ts[-1] / B))
print(f'samples={len(S)} fills={len(F)} span={ts[-1]:.0f}s final_pnl={pv[-1]:.0f}')
print()
print('blk  t0-t1      mid0    mid1   dMid  range  sd1s  spr  touchQ  |inv|mean  %|inv|>=95  invLong%  dPnL   fills  vol')
# 1s mid changes
sec = np.searchsorted(ts, np.arange(0, ts[-1], 1.0))
m1 = mid[sec]
dm1 = np.diff(m1)
for b in range(nb):
    lo, hi = b * B, (b + 1) * B
    m = (ts >= lo) & (ts < hi)
    if not m.any():
        continue
    mm = mid[m]
    k = (np.arange(len(dm1)) >= lo) & (np.arange(len(dm1)) < hi - 1)
    pm = (pt >= lo) & (pt < hi)
    p0 = np.interp(lo, pt, pv)
    p1 = np.interp(min(hi, pt[-1]), pt, pv)
    fm = ((F[:, 0] - t0) / 1e6 >= lo) & ((F[:, 0] - t0) / 1e6 < hi)
    print(f'{b:3d} {lo:5.0f}-{hi:5.0f} {mm[0]:7.1f} {mm[-1]:7.1f} {mm[-1]-mm[0]:+6.1f} {mm.max()-mm.min():5.1f} '
          f'{dm1[k].std():5.2f} {spread[m].mean():4.2f} {(S[m,3]+S[m,4]).mean()/2:7.0f} '
          f'{np.abs(inv[m]).mean():8.1f} {100*(np.abs(inv[m])>=95).mean():9.1f} {100*(inv[m]>0).mean():8.1f} '
          f'{p1-p0:+8.0f} {fm.sum():6d} {F[fm,3].sum():7.0f}')

# PnL decomposition per block: inventory carry (inv * dmid) vs. rest (spread capture / adverse)
print()
print('Carry = sum inv(t) * dmid over 100ms samples (mid-marked inventory PnL); trade = dPnL - carry')
carry = inv[:-1] * np.diff(mid)
for b in range(nb):
    lo, hi = b * B, (b + 1) * B
    m = (ts[:-1] >= lo) & (ts[:-1] < hi)
    p0 = np.interp(lo, pt, pv)
    p1 = np.interp(min(hi, pt[-1]), pt, pv)
    c = carry[m].sum()
    print(f'{b:3d} carry={c:+9.0f} trade+edge={p1-p0-c:+9.0f}')
print(f'ALL carry={carry.sum():+9.0f} total={pv[-1]:+9.0f} trade+edge={pv[-1]-carry.sum():+9.0f}')

# fill markouts by kind
print()
kind = F[:, 7]
kname = np.where(kind == 8, 'take', np.where(kind == 9, 'unwind', 'passive'))
for h in (0.1, 1.0, 5.0, 30.0):
    fm = mid_at(F[:, 0] + h * 1e6)
    edge = F[:, 1] * (fm - F[:, 2])  # per lot, signed in our favour
    for kn in ('passive', 'take', 'unwind'):
        m = (kname == kn) & ~np.isnan(edge)
        if m.sum():
            w = F[m, 3]
            print(f'markout h={h:5.1f}s {kn:8s} n={m.sum():6d} lots={w.sum():8.0f} '
                  f'mean/lot={np.average(edge[m], weights=w):+.3f} total={np.sum(edge[m]*w):+9.0f}')
# instantaneous edge vs mid at fill
m0 = (F[:, 8] + F[:, 9]) / 2
e0 = F[:, 1] * (m0 - F[:, 2])
for kn in ('passive', 'take', 'unwind'):
    m = kname == kn
    if m.sum():
        print(f'edge vs mid at fill {kn:8s} mean/lot={np.average(e0[m], weights=F[m,3]):+.3f}')

# forecast calibration per block: realized mid move from t+5ms to t+1.005s vs pred
print()
fwd = mid_at(S[:, 0] + 1_005_000) - mid_at(S[:, 0] + 5_000)
good = ~np.isnan(fwd) & ok
print('blk  corr(pred,fwd1s)  slope  mean|pred|  sd(pred)  sd(fwd)  tail(|p|>.6) hit  tail slope')
for b in list(range(nb)) + [-1]:
    m = good if b < 0 else good & (ts >= b * B) & (ts < (b + 1) * B)
    x, y = pred[m], fwd[m]
    c = np.corrcoef(x, y)[0, 1]
    sl = np.sum((x - x.mean()) * (y - y.mean())) / np.sum((x - x.mean()) ** 2)
    tl = np.abs(x) > 0.6
    hit = np.mean(np.sign(y[tl]) == np.sign(x[tl])) if tl.sum() else np.nan
    tsl = np.sum(np.abs(x[tl]) * np.sign(x[tl]) * y[tl]) / np.sum(x[tl] ** 2) if tl.sum() else np.nan
    print(f'{"ALL" if b < 0 else b:>3} {c:16.3f} {sl:6.3f} {np.abs(x).mean():10.3f} {x.std():9.3f} {y.std():8.3f} '
          f'{tl.sum():6d} {hit:5.2f} {tsl:6.3f}')
