"""Early/late volatile-episode robustness check over recorded segment grids.

usage: split_check.py <split_us> <jsonl> [<jsonl> ...]
For every config: volatile-segment PnL sum over segments starting before split_us (early) and at/after (late),
fine-segment sum and FULL. Prints configs ranked by early, and the late rank of the early-selected config
(and vice versa). Only configs present on all segments of the first file's segment set are compared.
"""
import json
import sys
from collections import defaultdict

split = int(sys.argv[1])
agg = defaultdict(lambda: defaultdict(float))
cnt = defaultdict(int)
for f in sys.argv[2:]:
    for line in open(f):
        r = json.loads(line)
        if 'error' in r:
            continue
        c = (f.rsplit('/', 1)[-1], r['config'])
        if r['kind'] == 'volatile':
            agg[c]['early' if r['start_us'] < split else 'late'] += r['pnl']
            cnt[c] += 1
        elif r['kind'] == 'fine':
            agg[c]['fine'] += r['pnl']
        else:
            agg[c]['full'] += r['pnl']
cfgs = [c for c in agg if cnt[c] == max(cnt.values())]
by_e = sorted(cfgs, key=lambda c: -agg[c]['early'])
by_l = sorted(cfgs, key=lambda c: -agg[c]['late'])
rank_l = {c: i + 1 for i, c in enumerate(by_l)}
rank_e = {c: i + 1 for i, c in enumerate(by_e)}
print(f'{len(cfgs)} configs; split at {split / 1e6:.0f} s')
print(f"{'config':48s} {'early':>9s} {'late':>9s} {'fine':>9s} {'full':>9s}  rank_e rank_l")
for c in by_e[:15]:
    g = agg[c]
    print(f"{c[1][:48]:48s} {g['early']:9.0f} {g['late']:9.0f} {g['fine']:9.0f} {g['full']:9.0f}  {rank_e[c]:6d} {rank_l[c]:6d}")
print('early-selected:', by_e[0][1], 'late rank', rank_l[by_e[0]], '| late-selected:', by_l[0][1], 'early rank', rank_e[by_l[0]])
