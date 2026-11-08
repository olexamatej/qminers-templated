#!/usr/bin/env python3
"""Measure what a one-callback mid jump is actually worth, using the exact BBO series the strategy sees.

Runs a4/base_a4.py (a byte-identical copy of base.py plus a REC flag; REC=0 reproduces the baseline
74175.05 on [0,900)) over the train window with REC=1, so we get (t_us, bid, ask) per callback as the
strategy observes them. Then for every callback where |dmid| >= N ticks:

  * raw mid drift forward at 2/5/10/20/50/100/200/500/1000 ms, follow vs fade,
  * executable per-lot PnL: 5 ms reaction latency, IOC at the touch on entry, unwind IOC at the
    opposite touch minus UNWIND_SLIP=1 at the end of the hold,
  * net of the flat over-band penalty (10 per ms, hold + one 5 ms unwind latency) for JS_EXTRA lots.

usage: uv run python experiments/.../a4/rec_edge.py [start_s end_s]
Writes a4/rec_edge.txt (+ a4/rec.npz with the recorded series for reuse).
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(ROOT))

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,  # noqa: E402
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig  # noqa: E402

A = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
B = float(sys.argv[2]) if len(sys.argv) > 2 else 3600.0
LAT = 5_000          # send/cancel latency before the IOC is live
UNW_LAT = 5_000      # send latency of the unwind IOC
UNW_SLIP = 1.0
LOTS = 100
PEN_MS = 10.0
H = [2_000, 5_000, 10_000, 20_000, 50_000, 100_000, 200_000, 500_000, 1_000_000]

npz = HERE / 'rec.npz'
if npz.exists():
    t, bid, ask = (np.load(npz)[k] for k in ('t', 'b', 'a'))
else:
    import tempfile
    import re
    src = (HERE / 'base_a4.py').read_text().replace('    REC = 0', '    REC = 1')
    with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False) as f:
        f.write(src)
        path = f.name
    cfg = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                           position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                           order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
    strat = load_strategy_from_file(path)
    sim = ExchangeSimulator(strategy=strat, config=cfg)
    sim.run(ROOT / 'data/round3.csv', start_us=int(A * 1e6) or None, end_us=int(B * 1e6))
    t = np.fromiter(strat.rec_t, dtype=np.int64)
    bid = np.fromiter(strat.rec_b, dtype=np.float64)
    ask = np.fromiter(strat.rec_a, dtype=np.float64)
    np.savez_compressed(npz, t=t, b=bid, a=ask)

live = (bid > 0) & (ask > 0) & (ask >= bid)
mid = (bid + ask) / 2.0
n = len(t)
d = np.zeros(n)
d[1:] = mid[1:] - mid[:-1]
d[~live] = 0.0

out = []
P = out.append
P(f'post-jump edge on the strategy callback tape: train [{A},{B}) s, {n} callbacks, '
  f'{live.sum()} with a valid touch, median spread {np.median((ask-bid)[live]):.1f} tick')
P(f'costs: {LAT/1000:.0f} ms reaction, entry IOC at touch, exit IOC at touch-{UNW_SLIP:.0f}, '
  f'{LOTS} lots, penalty {PEN_MS:.0f}/ms over band (hold + {UNW_LAT/1000:.0f} ms unwind)')
for J in (1, 2, 3, 5, 8, 12):
    ev = np.flatnonzero((np.abs(d[1:]) >= J) & live[1:]) + 1
    if len(ev) < 5:
        P(f'\n== jump >= {J} ticks: only {len(ev)} events, skipped')
        continue
    P(f'\n== jump >= {J} ticks in one callback: {len(ev)} events ({len(ev)/((B-A)/60):.2f}/min), '
      f'follow share {np.mean(np.sign(d[ev])):+.2f}')
    P(f"{'hold':>6} {'n':>6} {'mid_fol':>8} {'exe_fol':>8} {'exe_fade':>9} {'pen/ep':>7} "
      f"{'net_fol':>9} {'net_fade':>9}  raw_mid_from_jump")
    for h in H:
        ent = np.searchsorted(t, t[ev] + LAT)
        ok = (ent < n - 1) & live[ent]
        e, dn, tr = ent[ok], np.sign(d[ev][ok]), ev[ok]
        if len(e) < 5:
            continue
        ex = np.clip(np.searchsorted(t, t[e] + h), 0, n - 1)
        ok2 = live[ex] & (ex > e)
        e2, ex2, d2, tr2 = e[ok2], ex[ok2], dn[ok2], tr[ok2]
        if len(e2) < 5:
            continue
        entry = np.where(d2 > 0, ask[e2], bid[e2])
        exit_ = np.where(d2 > 0, bid[ex2] - UNW_SLIP, ask[ex2] + UNW_SLIP)
        exe = d2 * (exit_ - entry)
        ms = (h + LAT + UNW_LAT) / 1000.0
        pen = PEN_MS * ms
        net_f = LOTS * exe.mean() - pen
        net_r = -LOTS * exe.mean() - pen
        P(f'{h/1000:>6.0f} {len(e2):>6} {(d2*(mid[ex2]-mid[e2])).mean():>8.2f} {exe.mean():>8.2f} '
          f'{-exe.mean():>9.2f} {pen:>7.0f} {net_f:>9.0f} {net_r:>9.0f}  '
          f'{(d2*(mid[ex2]-mid[tr2])).mean():>7.2f} ticks')
txt = '\n'.join(out)
(HERE / 'rec_edge.txt').write_text(txt + '\n')
print(txt)
