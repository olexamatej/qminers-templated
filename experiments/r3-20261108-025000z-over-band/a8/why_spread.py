"""Why sweep-follow loses: post-event spread vs continuation, from an a8 probe dump.

usage: uv run python experiments/.../a8/why_spread.py a8/probe_L4v200_full.pkl

Probe rows: (dt_us, sign, mid, b1, a1, entry_px, seq), dt relative to the event.
`sign` is the aggressor direction; following means trading in that direction, so a
+1 event buys at the ask and exits at the bid, a -1 event sells at the bid and
exits at the ask. Break-even therefore needs signed continuation to exceed the
spread crossed at entry plus penalty_ms * 10 / lots.
"""
import pickle
import statistics
import sys

d = pickle.load(open(sys.argv[1], 'rb'))
evs = {}
for dt, sign, mid, b1, a1, px, seq in d['probe']:
    evs.setdefault(seq, []).append((dt, sign, mid, b1, a1))
events = [(k, sorted(v)) for k, v in sorted(evs.items())]
spr0 = [r[0][4] - r[0][3] for _k, r in events]
print(f'events={len(events)}  spread at event (ticks): mean={statistics.mean(spr0):.2f} '
      f'median={statistics.median(spr0):.1f} min={min(spr0)} max={max(spr0)}')

print(f"\n{'t':>7} {'spread@t':>9} {'d_mid':>7} {'taker_rt':>9} {'need@600l':>10} {'net@600l':>9}")
print('  taker_rt = follow round trip in ticks/lot (buy ask@0 -> sell bid@t, mirror for -1);')
print('  need@600l = penalty for one ~35 ms over-band episode (350) converted to ticks/lot at 600 lots,')
print('  plus the 5 ms send delay is already inside the measured path.')
for H in (5, 10, 20, 30, 50, 100, 200, 300):
    n = spr = dm = rt = 0.0
    for _seq, rws in events:
        dt0, sgn, m0, b0, a0 = rws[0]
        sel = [x for x in rws if x[0] <= H * 1000]
        if len(sel) < 2:
            continue
        _dt, _s, mH, bH, aH = sel[-1]
        n += 1
        spr += aH - bH
        dm += sgn * (mH - m0)
        rt += (bH - a0) if sgn > 0 else (b0 - aH)
    if n:
        net = rt / n * 600 - 350
        print(f"{H:5.0f}ms {spr/n:9.2f} {dm/n:7.2f} {rt/n:9.2f} {350/600:10.2f} {net:9.0f}")
