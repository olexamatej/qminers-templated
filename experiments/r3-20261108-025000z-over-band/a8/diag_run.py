"""a8 diagnostic replay: like local_run.py but keeps the strategy's fill log (diag) and analyses
over-band episodes (entry price/qty, exit, over-band ms, penalty) instead of only aggregate pnl.

usage: uv run python experiments/r3-20261108-025000z-over-band/a8/diag_run.py '<params json>' [start end] [dump.json]
"""
import json
import pickle
import re
import sys
import tempfile
from pathlib import Path

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig

args = sys.argv[1:]
base = Path('experiments/r3-20261108-025000z-over-band/a8/base_a8.py')
if '--base' in args:
    i = args.index('--base')
    base = Path(args[i + 1])
    del args[i:i + 2]
params = json.loads(args[0]) if args else {}
a, b = (float(args[1]), float(args[2])) if len(args) >= 3 else (0.0, 900.0)
dump = args[3] if len(args) > 3 else ''
src = base.read_text()
for k, v in params.items():
    pat = re.compile(rf'^    {k} = .*$', re.M)
    assert len(pat.findall(src)) == 1, f'constant {k} not found exactly once'
    src = pat.sub(f'    {k} = {v!r}', src, count=1)
with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False) as f:
    f.write(src)
strat = load_strategy_from_file(f.name)
strat.diag = []
cfg = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
r = ExchangeSimulator(strategy=strat, config=cfg).run(Path('data/round3.csv'), start_us=int(a * 1e6) or None,
                                                       end_us=int(b * 1e6)).model_dump(mode='json')
diag = strat.diag
probe = getattr(strat, 'probe_rows', [])
if dump:
    with open(dump, 'wb') as f:
        pickle.dump({'result': r, 'params': params, 'diag': diag, 'probe': probe,
                     'stats': strat.stats()}, f)
if probe:
    # post-event path: favourable touch move vs the event entry price, bucketed by elapsed time
    import statistics
    evs = {}
    for dt, sign, mid, b1, a1, px, seq in probe:
        evs.setdefault((seq, px), []).append((dt, sign, b1, a1))
    buck = (0, 5_000, 10_000, 20_000, 30_000, 50_000, 100_000, 200_000, 300_000)
    print(f'probe events={len(evs)}')
    for lo, hi in zip(buck, buck[1:]):
        faves, adves = [], []
        for (seq, px), rows in evs.items():
            sign = rows[0][1]
            seg = [x for x in rows if lo <= x[0] < hi]
            if not seg: continue
            fav = min(sign * ((x[2] if sign > 0 else x[3]) - px) for x in seg)  # exit-touch gain, ticks
            adv = -max(sign * ((x[2] if sign > 0 else x[3]) - px) for x in seg)
            faves.append(fav)
            adves.append(adv)
        if faves:
            print(f'  {lo/1000:6.0f}-{hi/1000:6.0f}ms n={len(faves):3d} '
                  f'best_fav mean={statistics.fmean(faves):+.2f} med={statistics.median(faves):+.1f} '
                  f'worst_adv mean={statistics.fmean(adves):+.2f}')

print(json.dumps({'params': params, 'pnl': r['pnl'], 'penalty': round(r['breach_penalty'], 1),
                  'fills_n': len(diag), 'stats': strat.stats()}))

# episode analysis: walk fills in time order, track inventory, group contiguous |inv|>100 stretches
JS, UNW, TAKE = 12, 9, 8
rows = []
inv = 0
ep = None
for (ts, sign, px, qty, ahead, pred, inv_before, kind, b1, a1) in diag:
    prev_inv = inv
    inv += sign * qty
    if max(abs(prev_inv), abs(inv)) > 100:
        if ep is None:
            ep = {'t0': ts, 'sign': 1 if inv > 0 else -1, 'entries': [], 'exits': [], 'peak': 0}
        ep['peak'] = max(ep['peak'], abs(prev_inv), abs(inv))
        rec = {'ts': ts, 'sign': sign, 'px': px, 'qty': qty, 'kind': kind, 'inv': inv,
               'b1': b1, 'a1': a1, 'pred': pred}
        (ep['entries'] if abs(inv) > abs(prev_inv) else ep['exits']).append(rec)
    elif ep is not None:
        ep['t1'] = ts
        rows.append(ep)
        ep = None
if ep is not None:
    ep['t1'] = diag[-1][0] if diag else 0
    rows.append(ep)

PEN = POSITION_BREACH_PENALTY_PER_SECOND / 1e6  # per microsecond
print(f'episodes={len(rows)}')
tot_pen = tot_edge = 0.0
for e in rows:
    # penalty accrues on |inv|>100; reconstruct from the time-ordered fill records of the episode
    ms = 0.0
    pen = 0.0
    evs = sorted(e['entries'] + e['exits'], key=lambda r_: r_['ts'])
    cur = 0
    tcur = e['t0']
    for r_ in evs:
        excess = abs(cur) - 100
        if excess > 0:
            dur = r_['ts'] - tcur
            ms += dur / 1000.0
            pen += dur * PEN
        tcur = r_['ts']
        cur = r_['inv']
    entry = [r_ for r_ in evs if r_['kind'] == JS]
    entry_px = entry[0]['px'] if entry else 0
    # realized: average exit price of the inventory above the band vs entry price
    over_qty = sum(r_['qty'] for r_ in e['entries'])
    exit_pv = sum(r_['qty'] * r_['px'] for r_ in e['exits'])
    exit_qty = sum(r_['qty'] for r_ in e['exits'])
    edge = 0.0
    if entry_px and exit_qty:
        edge = e['sign'] * (exit_pv / exit_qty - entry_px) * min(over_qty, exit_qty)
    tot_pen += pen
    tot_edge += edge
    print(f"  t={e['t0']/1e6:9.3f}s dir={e['sign']:+d} peak={e['peak']:4d} ms={ms:7.1f} pen={pen:8.1f} "
          f"entry={entry_px:6d} js={len(entry)} in={over_qty:4d} out={exit_qty:4d} edge={edge:9.1f}")
print(f'total over-band penalty (approx) {tot_pen:.1f}, approx realized edge {tot_edge:.1f}')
