"""Attribute every aggressive lot at the touch to: filled by us / we had no order there because the band is full /
we had stepped back / we were queued behind market orders. One fold, HB3-equivalent probe strategy.

    .venv/bin/python .../missed_volume.py f2 OUT.npz
"""
import json, sys
from pathlib import Path
import numpy as np
HB = Path(__file__).resolve().parents[2] / 'r1-20261107-135000z-hybrid-mm' / 'research'
sys.path.insert(0, str(HB))
from harness import DATA, WINDOWS  # noqa: E402
from simulator import main as cli  # noqa: E402
from simulator.simulator import ExchangeSimulator, SimulationConfig  # noqa: E402

win, out = sys.argv[1], sys.argv[2]
k = int(win[1])
v3 = json.load(open(HB / 'cv' / f'v3_coef_cv_f{k}.json'))
st = cli.load_strategy_from_file(Path(__file__).resolve().parents[1] / 'strategy.py')
st.COEF = v3['coef']; st.INTERCEPT = v3['intercept']; st.TRACK_AHEAD = True
rows = []
orig = st.on_order_book_change
prev = {'b1': 0, 'a1': 0, 'st': None}


def state(sign, touch):
    """0 = no order of ours at touch (band full), 1 = no order at touch (stepped back / elsewhere), 2 = at touch."""
    room = st.MAX_POS - sign * st.inv
    best = None
    for oid, o in st.orders.items():
        if o[0] == sign and o[1] == touch and o[3] != 2 and o[4] not in (9, 8):
            a = st.ahead.get(oid)
            if a is not None and (best is None or a < best):
                best = a
    if best is not None:
        return 2, best, room
    return (0 if room <= 0 else 1), -1, room


def hook(snapshot, trades):
    # trades since last callback hit the touch we saw at the previous callback
    ps = prev['st']
    if ps is not None and trades:
        bb = sb = 0; ub = us = 0
        for t in trades:
            if t.book_side == 'ask' and t.price == prev['a1']:
                if t.maker_owner == 'user':
                    us += t.quantity
                else:
                    sb += t.quantity
            elif t.book_side == 'bid' and t.price == prev['b1']:
                if t.maker_owner == 'user':
                    ub += t.quantity
                else:
                    bb += t.quantity
        (bst, bah, broom), (sst, sah, sroom) = ps
        if bb or ub:
            rows.append((snapshot.timestamp_us, 1, bst, bah, broom, ub, bb, st.inv))
        if sb or us:
            rows.append((snapshot.timestamp_us, -1, sst, sah, sroom, us, sb, st.inv))
    orig(snapshot, trades)
    b1 = a1 = 0
    for o in snapshot.bids:
        if o.owner == 'market':
            b1 = o.price; break
    for o in snapshot.asks:
        if o.owner == 'market':
            a1 = o.price; break
    prev['b1'], prev['a1'] = b1, a1
    prev['st'] = (state(1, b1), state(-1, a1)) if b1 and a1 else None


st.on_order_book_change = hook
s, e = WINDOWS[win]
res = ExchangeSimulator(strategy=st, config=SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                        position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)).run(DATA, start_us=s or None, end_us=e)
R = np.array(rows, dtype=np.int64)
np.save(out, R)
print('pnl', res.pnl, 'vol', res.traded_volume, 'rows', R.shape)
our = R[:, 5].sum(); mkt = R[:, 6].sum()
print(f'touch aggressive volume: ours {our} market {mkt}  our share {our / (our + mkt):.3f}')
for code, name in ((0, 'band full (pinned)'), (1, 'no order at touch, room>0 (stepped back)'), (2, 'order at touch')):
    m = R[:, 2] == code
    print(f'{name:<44} events {m.sum():6d}  market lots {R[m, 6].sum():9d}  our lots {R[m, 5].sum():8d}')
m = R[:, 2] == 2
ah = R[m, 3]; ml = R[m, 6]; ul = R[m, 5]
for lo, hi in ((0, 1), (1, 100), (100, 300), (300, 600), (600, 10**9)):
    s_ = (ah >= lo) & (ah < hi)
    print(f'  at touch, market lots ahead [{lo},{hi}): events {s_.sum():6d}  market lots {ml[s_].sum():9d}  our lots {ul[s_].sum():8d}')
