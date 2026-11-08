"""R3 TRAIN. Per-trade markouts by participant class at execution price (taker view for IOC classes, maker view for
LIMIT classes), to separate per-trade edge from the hour's trend carry. usage: class_markouts.py <inserts.npz> <bot_inv.npz>"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); cl = np.load(sys.argv[2], allow_pickle=True)['ins_cls']
ok = (d['R_bb'] > 0) & (d['R_ba'] > 0); Mt = d['R_t'][ok]; Mm = ((d['R_bb'] + d['R_ba']) / 2.0)[ok]
def mid_at(ts): return Mm[np.clip(np.searchsorted(Mt, ts, side='right') - 1, 0, len(Mm) - 1)]
Tt, Tp, Tq, Tk, Tm, Tb = d['T_t'], d['T_px'], d['T_q'], d['T_taker'], d['T_maker'], d['T_buy']
sg = np.where(Tb, 1, -1); H = (0.005, 1.0, 10.0, 60.0, 600.0)
end_mid = Mm[-1]
rows = []
for who, idx, s in (('taker', Tk, sg), ('maker', Tm, -sg)):
    for c in sorted(set(cl[idx]) - {''}):
        m = cl[idx] == c
        if not m.any(): continue
        q = Tq[m]; r = dict(cls=c, side=who, lots=int(q.sum()))
        for h in H:
            r[f'{h:g}s'] = round(float(np.average(s[m] * (mid_at(Tt[m] + h) - Tp[m]), weights=q)), 3)
        r['to_end'] = round(float(np.average(s[m] * (end_mid - Tp[m]), weights=q)), 3)
        rows.append(r)
pd.set_option('display.width', 220)
print('ticks per lot at execution price; + = the class earns. to_end = marked at the final train mid (includes trend carry)')
print(pd.DataFrame(rows).set_index('cls').to_string())
