"""Shadow classification of base (TSL0) passive fills at spread >= 2 (diagnostic; markout != PnL).

Usage: shadow.py <logprefix> <edge2_cf> <out.json>
For each passive fill whose last pre-fill public callback had market spread >= 2, uses the logged fair at that callback
(fair is inventory-independent: INV_SKEW = 0) to compute the counterfactual EDGE2=<edge2_cf> target for the same side,
and labels the fill: kept (same price), back1/back2 (cf target 1/2 ticks less aggressive), pulled (cf beyond MAX_DEPTH).
Also labels: placement aggressiveness vs fill-time touch (improve/touch/behind), side*pred class, which side of the
book moved since the last spread-1 state (own = our side's touch retreated, other = opposite touch retreated),
and whether an own take in the opposite direction happened within 2 s before the fill.
"""
import json, sys
from math import floor, ceil
from pathlib import Path
import numpy as np

H = (1_000_000, 5_000_000, 30_000_000)
prefix, e2, outp = sys.argv[1], float(sys.argv[2]), sys.argv[3]
res = {}
for k in range(1, 6):
    d = Path(f'{prefix}-f{k}')
    bf = np.load(d / 'bookfair.npy'); f = np.load(d / 'fills.npy')
    t = bf[:, 0]; b1 = bf[:, 1]; a1 = bf[:, 2]; fair = bf[:, 4]
    ok = (b1 > 0) & (a1 > b1)
    mid = np.where(ok, (a1 + b1) * 0.5, np.nan)
    # forward-fill mid over invalid callbacks
    idx = np.where(ok, np.arange(len(mid)), 0); np.maximum.accumulate(idx, out=idx); mid = mid[idx]
    nanfair = int(np.isnan(fair).sum())
    fi = np.where(~np.isnan(fair), np.arange(len(fair)), 0); np.maximum.accumulate(fi, out=fi); fair = fair[fi]  # last computed fair
    print(f'fold {k}: callbacks {len(fair)}, without fair (early return) {nanfair}', file=sys.stderr)
    sp = a1 - b1
    # index of last spread-1 callback at or before i
    s1i = np.where(ok & (sp == 1), np.arange(len(sp)), -1); np.maximum.accumulate(s1i, out=s1i)
    takes = f[f[:, 4] == 8]
    for row in f:
        ts, sign, price, qty, kind, invb, pred, fb1, fa1 = row
        if kind == 8 or kind == 9:
            continue
        i = np.searchsorted(t, ts, side='left') - 1  # last callback strictly before the fill (decision state)
        if i < 0 or not ok[i]:
            continue
        s = int(a1[i] - b1[i])
        if s < 2:
            continue
        fr = fair[i]
        if sign > 0:
            cf = min(a1[i] - 1, b1[i] + 1, floor(fr - e2)); cf = 0 if cf < b1[i] - 2 else cf
            agg_cf = None if cf == 0 else cf - price
            pos = 'improve' if price > b1[i] else ('touch' if price == b1[i] else 'behind')
        else:
            cf = max(b1[i] + 1, a1[i] - 1, ceil(fr + e2)); cf = 0 if cf > a1[i] + 2 else cf
            agg_cf = None if cf == 0 else price - cf
            pos = 'improve' if price < a1[i] else ('touch' if price == a1[i] else 'behind')
        lab = 'pulled' if agg_cf is None else ('kept' if agg_cf == 0 else ('back%d' % (-agg_cf) if agg_cf < 0 else 'fwd'))
        zp = sign * pred
        pc = 'pred<-0.5' if zp < -0.5 else ('pred-0.5..0' if zp < 0 else ('pred0..0.5' if zp < 0.5 else 'pred>=0.5'))
        j = s1i[i]
        if j < 0:
            mv = 'na'
        else:
            own = (b1[i] < b1[j]) if sign > 0 else (a1[i] > a1[j])
            oth = (a1[i] > a1[j]) if sign > 0 else (b1[i] < b1[j])
            mv = 'own' if own and not oth else ('other' if oth and not own else ('both' if own and oth else 'none'))
        rt = takes[(takes[:, 0] <= ts) & (takes[:, 0] > ts - 2_000_000)]
        tk = 'opp_take2s' if np.any(rt[:, 1] == -sign) else ('same_take2s' if len(rt) else 'no_take')
        m0 = (fa1 + fb1) * 0.5
        jj = i + 1
        while jj < len(mid) and mid[jj] == m0 and jj - i < 100000:
            jj += 1
        jump = sign * ((mid[jj] if jj < len(mid) else mid[-1]) - m0) * qty
        mos = []
        for h in H:
            ih = np.searchsorted(t, ts + h, side='right') - 1
            mos.append(sign * (mid[ih] - price) * qty)
        rec = [qty, sign * (m0 - price) * qty, jump] + mos
        for dim, lv in (('cf', lab), ('pos', pos), ('spr', 's2' if s == 2 else 's3p'), ('pred', pc), ('moved', mv),
                        ('take', tk), ('cf_x_pos', lab + '/' + pos), ('spr_x_pos', ('s2' if s == 2 else 's3p') + '/' + pos),
                        ('moved_x_pos', mv + '/' + pos), ('take_x_pos', tk + '/' + pos), ('take_x_spr', tk + '/' + ('s2' if s == 2 else 's3p')), ('take_x_pred', tk + '/' + pc), ('all', 'all')):
            e = res.setdefault(dim, {}).setdefault(lv, {}).setdefault(str(k), [0.0] * 7)
            e[0] += 1
            for q in range(6):
                e[q + 1] += rec[q]
Path(outp).write_text(json.dumps(res))
cols = ['n', 'lots', 'edge0', 'jump', 'mo1s', 'mo5s', 'mo30s']
for dim, lv in res.items():
    print(f'\n[{dim}] {"level":22s}' + ''.join(f'{c:>9s}' for c in cols) + '  per-lot: edge0 jump mo1s mo5s mo30s | lots by fold | mo5s by fold')
    for name, byk in sorted(lv.items()):
        tot = [sum(byk.get(str(k), [0] * 7)[q] for k in range(1, 6)) for q in range(7)]
        pl = [x / tot[1] for x in tot[2:]] if tot[1] else [0] * 5
        print(f'{"":5s}{name:22s}' + ''.join(f'{x:9.0f}' for x in tot) + '  ' + ' '.join(f'{x:5.2f}' for x in pl)
              + ' | ' + ' '.join(f'{byk.get(str(k), [0]*7)[1]:6.0f}' for k in range(1, 6))
              + ' | ' + ' '.join(f'{byk.get(str(k), [0]*7)[5]:7.0f}' for k in range(1, 6)))
