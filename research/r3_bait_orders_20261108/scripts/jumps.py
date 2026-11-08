"""R3 TRAIN. For every jump (|mid move| >= TH ticks within 1 s of onset), position of two replays just before onset and
the net lots each received from passive fills in the 3 s before. usage: jumps.py <inserts.npz> <dirA> <dirB> [TH=15]"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); A, B = sys.argv[2], sys.argv[3]; TH = float(sys.argv[4]) if len(sys.argv) > 4 else 15
ok = (d['R_bb'] > 0) & (d['R_ba'] > 0); Rt = d['R_t'][ok]; mid = ((d['R_bb'] + d['R_ba']) / 2.0)[ok]; spr = (d['R_ba'] - d['R_bb'])[ok]
def mid_at(ts): return mid[np.clip(np.searchsorted(Rt, ts, side='right') - 1, 0, len(mid) - 1)]
# onsets: first row where mid has moved >= 5 ticks vs 100 ms earlier and the move reaches TH within 1 s
cand = np.nonzero(np.abs(mid - mid_at(Rt - 0.1)) >= 5)[0]
jumps, last = [], -1e9
for i in cand:
    t = Rt[i]
    if t - last < 3: continue
    m0 = mid_at(t - 0.1); w = (Rt >= t) & (Rt < t + 1); ext = mid[w]
    mv = ext[np.argmax(np.abs(ext - m0))] - m0
    if abs(mv) >= TH:
        jumps.append((t, mv, m0)); last = t
def load(dr):
    tr = pd.read_csv(f'{dr}/trades.csv', dtype={'taker_order_id': str, 'maker_order_id': str})
    u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy(); u['t'] = u.timestamp_us / 1e6
    u['sgn'] = np.where(u.maker_owner == 'user', np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
    u['inv'] = (u.sgn * u.quantity).cumsum(); u['passive'] = u.maker_owner == 'user'
    p = pd.read_csv(f'{dr}/pnl.csv') if __import__('os').path.exists(f'{dr}/pnl.csv') else None
    return u, p
uA, pA = load(A); uB, pB = load(B)
def inv_at(u, ts):
    x = u[u.t < ts]; return int(x.inv.iloc[-1]) if len(x) else 0
def pas_net(u, lo, hi):
    x = u[(u.t >= lo) & (u.t < hi) & u.passive]; return int((x.sgn * x.quantity).sum()), int(x.quantity.sum())
rows = []
for t, mv, m0 in jumps:
    s = np.sign(mv)
    ia, ib = inv_at(uA, t - 0.005), inv_at(uB, t - 0.005)
    na, va = pas_net(uA, t - 3, t); nb, vb = pas_net(uB, t - 3, t)
    sp = spr[(Rt >= t - 3) & (Rt < t)]
    rows.append(dict(onset=round(t, 3), move=mv, invA=ia, invB=ib, withA=int(s * ia), withB=int(s * ib),
                     est_dPnL=round((ib - ia) * mv), pasA_net3s=na, pasA_vol3s=va, pasB_net3s=nb, pasB_vol3s=vb,
                     max_spread3s=int(sp.max()) if len(sp) else -1, pasA_with=int(np.sign(na) * s) if na else 0))
df = pd.DataFrame(rows); pd.set_option('display.width', 250)
print(f'jumps >= {TH} ticks (onset = first 5-tick move vs 100 ms earlier):'); print(df.to_string(index=False))
print(f"\nA positioned WITH the jump {int((df.withA > 0).sum())}, AGAINST {int((df.withA < 0).sum())}, flat {int((df.withA == 0).sum())};"
      f"  B with {int((df.withB > 0).sum())}, against {int((df.withB < 0).sum())}")
print(f"A's net passive fills in the 3 s before point WITH the jump {int((df.pasA_with > 0).sum())}, AGAINST {int((df.pasA_with < 0).sum())}")
print(f"sum of position-based estimate (B - A): {df.est_dPnL.sum():+.0f}")
df.to_csv(sys.stdout if False else '/tmp/r3bait/jumps_table.csv', index=False)
