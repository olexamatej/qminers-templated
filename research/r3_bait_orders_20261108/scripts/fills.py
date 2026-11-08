"""Classify a strategy's fills (from a full-log train replay) by what the counterparty market order would have done
without us (no-us book from build.py). Markouts use the no-us market mid. R3 TRAIN ONLY."""
import sys, numpy as np, pandas as pd
D = dict(np.load(sys.argv[1]))           # /tmp/r3bait/inserts.npz
tr = pd.read_csv(sys.argv[2])            # <log-dir>/trades.csv
idx = pd.Series(np.arange(len(D['I_id'])), index=D['I_id'])
Rt = D['R_t']; mid = (D['R_bb'] + D['R_ba']) / 2.0
ok = (D['R_bb'] > 0) & (D['R_ba'] > 0)
Rt = Rt[ok]; mid = mid[ok]
def mid_at(ts):  # last mid at or before ts (seconds)
    j = np.searchsorted(Rt, ts, side='right') - 1
    return mid[np.clip(j, 0, len(mid) - 1)]
u = tr[(tr.taker_owner == 'user') | (tr.maker_owner == 'user')].copy()
u['t'] = u.timestamp_us / 1e6
u['passive'] = u.maker_owner == 'user'
# our side: +1 buy
u['sgn'] = np.where(u.passive, np.where(u.taker_side == 'A', 1, -1), np.where(u.taker_side == 'B', 1, -1))
mk = np.where(u.passive, u.taker_order_id, u.maker_order_id).astype(np.int64)
u['rec'] = idx.reindex(mk).values
# with-us total traded per market taker id (all makers) -> compare to counterfactual taken
tot_by_taker = tr[tr.taker_owner == 'market'].groupby('taker_order_id').quantity.sum()
user_by_taker = tr[(tr.taker_owner == 'market') & (tr.maker_owner == 'user')].groupby('taker_order_id').quantity.sum()
def cls_passive(r):
    rec = int(r.rec); tid = int(r.taker_order_id)
    cf = D['I_taken'][rec]; v = D['I_vol'][rec]; ioc = D['I_ioc'][rec]
    tot = tot_by_taker.get(tid, 0); us = user_by_taker.get(tid, 0)
    if cf == 0: return 'P0 hidden: taker trades nothing without us' + (' (IOC)' if ioc else ' (LIMIT would rest)')
    if tot > cf: return 'P1 extra: taker trades more with us (absorbed residual)'
    return 'P2 displaced: taker volume unchanged, we stood in front'
def cls_aggr(r):
    rec = int(r.rec)
    if D['I_fm'][rec] == 0: return 'A0 maker never filled without us'
    return 'A1 maker filled without us too'
u['cls'] = [cls_passive(r) if r.passive else cls_aggr(r) for r in u.itertuples()]
H = [0.0, 0.005, 0.05, 0.25, 1.0, 5.0, 30.0]
for h in H:
    u[f'm{h}'] = u.sgn * (mid_at(u.t.values + h) - u.price) * u.quantity
u['lots'] = u.quantity
g = u.groupby('cls')
out = g.agg(fills=('lots', 'size'), lots=('lots', 'sum'), **{f'pnl@{h}s': (f'm{h}', 'sum') for h in H})
for h in H: out[f'tk/lot@{h}s'] = out[f'pnl@{h}s'] / out.lots
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
print(out[['fills', 'lots'] + [f'tk/lot@{h}s' for h in H] + ['pnl@1.0s', 'pnl@30.0s']].round(3).to_string())
print('\nall user lots', u.lots.sum(), ' passive', u[u.passive].lots.sum(), ' aggressive', u[~u.passive].lots.sum())
u.to_pickle(sys.argv[3] if len(sys.argv) > 3 else '/tmp/r3bait/user_fills.pkl')
