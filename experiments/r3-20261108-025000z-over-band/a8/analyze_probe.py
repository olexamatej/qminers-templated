"""Analyse a8 probe dump: post-sweep-event touch/mid path, follow vs fade economics.

usage: uv run python experiments/r3-20261108-025000z-over-band/a8/analyze_probe.py a8/probe_L4v200.pkl
"""
import pickle
import statistics
import sys

d = pickle.load(open(sys.argv[1], 'rb'))
rows = d['probe']
LOTS = int(sys.argv[2]) if len(sys.argv) > 2 else 300
evs = {}
for dt, sign, mid, b1, a1, px, seq in rows:
    evs.setdefault((seq, px, sign), []).append((dt, mid, b1, a1))
print(f'events={len(evs)} lots={LOTS}')

# reference at t=0 of each event: mid, bid, ask
info = []
for (seq, px, sign), rws in sorted(evs.items()):
    rws.sort()
    dt0, mid0, b0, a0 = rws[0]
    info.append((seq, sign, mid0, b0, a0, px, rws))

def show(name, series_fn):
    print(f'--- {name} (ticks per lot, favourable exit-touch move net of entry) ---')
    for hi in (5, 10, 20, 30, 50, 100, 200, 300):
        vals = []
        for (seq, sign, mid0, b0, a0, px, rws) in info:
            seg = [series_fn(x, mid0, b0, a0, sign) for x in rws if x[0] <= hi * 1000]
            if seg:
                vals.append(min(seg))          # best excursion achieved within the window
        if vals:
            print(f'  <= {hi:3d}ms n={len(vals):3d} best_exc mean={statistics.fmean(vals):+.2f} '
                  f'med={statistics.median(vals):+.1f} win%={100 * sum(v > 0 for v in vals) / len(vals):.0f}')

def show_mid(name):
    print(f'--- {name} (signed mid change, ticks) ---')
    for hi in (5, 10, 20, 30, 50, 100, 200, 300):
        vals, worst = [], []
        for (seq, sign, mid0, b0, a0, px, rws) in info:
            seg = [sign * (x[1] - mid0) for x in rws if x[0] <= hi * 1000]
            if seg:
                vals.append(statistics.fmean(seg))
                worst.append(min(seg))
        if vals:
            print(f'  <= {hi:3d}ms n={len(vals):3d} mean_dmid(follow)={statistics.fmean(vals):+.3f} '
                  f'fade_mean={-statistics.fmean(vals):+.3f} worst_follow={statistics.fmean(worst):+.2f}')

show('FOLLOW: best exit-touch gain vs ask-entry', lambda x, m0, b0, a0, s: (x[2] if s > 0 else x[3]) - (a0 if s > 0 else b0))
show('FADE: best exit-touch gain vs bid-entry', lambda x, m0, b0, a0, s: (x[3] if s > 0 else x[2]) - (b0 if s > 0 else a0))
show_mid('MID continuation by event direction')

print('--- per-event net PnL (edge*lots - 10/ms penalty), follow vs fade ---')
for name, lots_hold in (('FOLLOW', LOTS), ('FADE', LOTS)):
    for hold in (10, 20, 30, 50, 100):
        nets = []
        for (seq, sign, mid0, b0, a0, px, rws) in info:
            seg = [(x[0], (x[2] if sign > 0 else x[3])) for x in rws if x[0] <= hold * 1000]
            if not seg:
                continue
            sgn = 1 if name == 'FOLLOW' else -1
            entry = a0 if sgn * sign > 0 else b0
            # exit at the best touch within the window, else at the window end
            gains = [sgn * sign * (t - entry) for _, t in seg]
            nets.append(max(gains) * lots_hold - 10 * hold)
        if nets:
            print(f'  {name} hold={hold:3d}ms n={len(nets):3d} mean_net={statistics.fmean(nets):+8.1f} '
                  f'sum={sum(nets):+9.1f} win%={100 * sum(v > 0 for v in nets) / len(nets):.0f}')
