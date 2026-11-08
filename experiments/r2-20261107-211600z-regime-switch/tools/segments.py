"""Retrospective fine/volatile segmentation of the full tape (labels only; never a strategy input).

usage: segments.py <market.npz> <out.json> [--level 2.5] [--pad-s 60] [--merge-s 30] [--min-s 3] [--min-fine-s 60]

Volatile label: centred 10 s realised RMS of market-mid changes (ticks/sqrt(s)) > level, evaluated on a 100 ms grid.
Episodes separated by < merge-s are merged; episodes shorter than min-s are dropped. Volatile segment = episode
+- pad-s (overlaps merged, clipped to the tape). Fine segments are the gaps between volatile segments that are at
least min-fine-s long. Output JSON holds the parameters, episodes and segments (start_us/end_us, kind, core).
"""
import argparse
import json

import numpy as np

T0 = 67
T_END = 5_999_996_014


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('market')
    ap.add_argument('out')
    ap.add_argument('--level', type=float, default=2.5)
    ap.add_argument('--pad-s', type=float, default=60.0)
    ap.add_argument('--merge-s', type=float, default=30.0)
    ap.add_argument('--min-s', type=float, default=3.0)
    ap.add_argument('--min-fine-s', type=float, default=60.0)
    a = ap.parse_args()
    d = np.load(a.market)
    ok = (d['b1'] > 0) & (d['a1'] > 0) & (d['a1'] > d['b1'])
    t = d['t'][ok]
    mid = (d['b1'][ok] + d['a1'][ok]) / 2.0
    dm = np.diff(mid, prepend=mid[0])
    cs = np.concatenate([[0.0], np.cumsum(dm * dm)])
    g = np.arange(0, 6_000_000_000, 100_000)
    lo = np.searchsorted(t, g - 5_000_000, 'left')
    hi = np.searchsorted(t, g + 5_000_000, 'right')
    rvc = np.sqrt((cs[hi] - cs[lo]) / 10.0)
    lab = (rvc > a.level).astype(int)
    dx = np.diff(np.concatenate([[0], lab, [0]]))
    st = np.where(dx == 1)[0]
    en = np.where(dx == -1)[0]
    eps = []
    for s, e in zip(st, en):
        if eps and s - eps[-1][1] < a.merge_s * 10:
            eps[-1][1] = e
        else:
            eps.append([int(s), int(e)])
    eps = [e for e in eps if e[1] - e[0] >= a.min_s * 10]
    episodes = []
    for s, e in eps:
        i0 = np.searchsorted(t, g[s], 'right') - 1
        i1 = np.searchsorted(t, g[e - 1], 'right') - 1
        seg = mid[max(i0, 0):i1 + 1]
        episodes.append({'start_us': int(g[s]), 'end_us': int(g[e - 1] + 100_000),
                         'net_move': float(mid[i1] - mid[max(i0, 0)]), 'range': float(seg.max() - seg.min())})
    pad = int(a.pad_s * 1e6)
    vol = []
    for ep in episodes:
        s = max(T0, ep['start_us'] - pad)
        e = min(T_END, ep['end_us'] + pad)
        if vol and s <= vol[-1]['end_us']:
            vol[-1]['end_us'] = max(vol[-1]['end_us'], e)
            vol[-1]['core'].append([ep['start_us'], ep['end_us']])
        else:
            vol.append({'start_us': s, 'end_us': e, 'kind': 'volatile', 'core': [[ep['start_us'], ep['end_us']]]})
    fine = []
    prev = T0
    for v in vol + [{'start_us': T_END}]:
        if v['start_us'] - prev >= a.min_fine_s * 1e6:
            fine.append({'start_us': int(prev), 'end_us': int(v['start_us']), 'kind': 'fine', 'core': []})
        prev = v.get('end_us', T_END)
    segs = sorted(vol + fine, key=lambda x: x['start_us'])
    for i, s in enumerate(segs):
        s['name'] = f"{s['kind'][0]}{i:02d}_{s['start_us'] // 1_000_000}"
    out = {'params': vars(a), 'episodes': episodes, 'segments': segs,
           'volatile_s': sum((s['end_us'] - s['start_us']) for s in vol) / 1e6,
           'fine_s': sum((s['end_us'] - s['start_us']) for s in fine) / 1e6}
    with open(a.out, 'w') as f:
        json.dump(out, f, indent=1)
    print(f"{len(episodes)} episodes; {len(vol)} volatile segments ({out['volatile_s']:.0f} s), "
          f"{len(fine)} fine segments ({out['fine_s']:.0f} s)")


if __name__ == '__main__':
    main()
