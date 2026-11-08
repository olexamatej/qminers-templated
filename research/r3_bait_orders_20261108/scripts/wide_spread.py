"""R3 TRAIN, market-only book: how rare are wide-spread episodes and how often does a >=15-tick jump follow?"""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1])); j = pd.read_csv(sys.argv[2])
ok = (d['R_bb'] > 0) & (d['R_ba'] > 0); t = d['R_t'][ok]; sp = (d['R_ba'] - d['R_bb'])[ok]
dt = np.diff(t, append=t[-1])
for W in (3, 4, 5):
    m = sp >= W
    share = dt[m].sum() / dt.sum()
    starts = t[m & ~np.r_[False, m[:-1]]]                 # entries into spread >= W
    eps, last = [], -1e9
    for s in starts:
        if s - last > 3: eps.append(s)
        last = s
    eps = np.array(eps); on = j.onset.values
    hit = np.array([((on >= e) & (on <= e + 3)).any() for e in eps])
    cov = np.array([((eps >= o - 3) & (eps <= o)).any() for o in on])
    print(f'spread >= {W}: {share*100:5.2f}% of time; {len(eps)} episodes ({len(eps)/60:.1f}/min); followed by a >=15-tick jump within 3 s: {hit.sum()} ({hit.mean()*100:.1f}%); jumps preceded within 3 s: {cov.sum()}/{len(on)}')
