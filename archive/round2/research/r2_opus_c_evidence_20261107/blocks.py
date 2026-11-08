"""Paired time-block analysis of R2 refit WF runs from per-second pnl.csv (cumulative, net of penalty).

usage: python -I blocks.py <L>/experiments/runs
Blocks are NOT independent (inventory carries across blocks, regime persistence); CIs are indicative.
"""
import json, sys, pathlib
import numpy as np, pandas as pd

RUNS = pathlib.Path(sys.argv[1])
IDS = {
    "HB5": "20261107T183344112005Z-a7af836057c5",
    "TSL0": "20261107T200419379116Z-856547763c07",
    "VOL21": "20261107T200914766696Z-cacbe697918a",
    "VOL18": "20261107T201043727753Z-2581dacea96a",
    "VOL36": "20261107T201043749903Z-575900e47ab0",
    "RAND20": "20261107T201938388318Z-a4d861aef464",
    "RED": "20261107T202128285890Z-5d361cd5c752",
    "INC": "20261107T202128294173Z-35f0d29c0168",
    "TC": "20261107T200311672107Z-2b87775cc9c5",
    "CAL0": "20261107T200419369590Z-36bbfc3af02b",
    "E2": "20261107T202913430924Z-283e0ac760ad",        # rev 9 A: TSL0 + static EDGE2 1.5
    "E2VOL": "20261107T202913449699Z-f4362ab1a83e",     # rev 9 C: A + VOL21 all spreads
    "E2VOLS1": "20261107T202913449788Z-8c457a36963d",   # rev 9 B: A + VOL21 only at spread 1
}
rng = np.random.default_rng(20261107)


def load(name):
    out = {}
    for k in range(1, 6):
        p = pd.read_csv(RUNS / IDS[name] / "folds" / str(k) / "pnl.csv")
        inc = np.diff(p.pnl.to_numpy(), prepend=0.0)  # per-second increments; last row = fold end (terminal drain)
        out[k] = inc
    return out


S = {n: load(n) for n in IDS}
for n in S:
    assert all(len(S[n][k]) == len(S["TSL0"][k]) for k in range(1, 6)), n


def blocks(a, b, L):
    """list of (fold, block-sum of a-b) with L-second blocks inside each fold (last block partial, includes terminal)."""
    res = []
    for k in range(1, 6):
        d = S[a][k] - S[b][k]
        for i in range(0, len(d), L):
            res.append((k, d[i:i + L].sum()))
    return res


def stratified_boot(a, b, L, folds=(1, 2, 3, 4, 5), B=20000):
    bl = [(k, v) for k, v in blocks(a, b, L) if k in folds]
    byf = {k: np.array([v for kk, v in bl if kk == k]) for k in folds}
    tot = sum(x.sum() for x in byf.values())
    draws = np.zeros(B)
    for k, x in byf.items():
        idx = rng.integers(0, len(x), size=(B, len(x)))
        draws += x[idx].sum(1)
    return tot, np.percentile(draws, [2.5, 97.5]), (draws <= 0).mean()


def moving_block_boot(a, b, L, folds=(1, 2, 3, 4, 5), B=5000):
    """circular moving-block bootstrap of per-second paired diffs within each fold."""
    tot = 0.0
    draws = np.zeros(B)
    for k in folds:
        d = S[a][k] - S[b][k]
        n = len(d)
        tot += d.sum()
        dd = np.concatenate([d, d])
        nb = int(np.ceil(n / L))
        starts = rng.integers(0, n, size=(B, nb))
        cs = np.concatenate([[0.0], np.cumsum(dd)])
        sums = cs[np.minimum(starts + L, 2 * n)] - cs[starts]
        # trim last block to n seconds approx: scale by n/(nb*L)
        draws += sums.sum(1) * n / (nb * L)
    return tot, np.percentile(draws, [2.5, 97.5]), (draws <= 0).mean()


def sign(a, b, L, folds=(1, 2, 3, 4, 5)):
    v = np.array([x for k, x in blocks(a, b, L) if k in folds])
    from math import comb
    n = int((v != 0).sum()); w = int((v > 0).sum())
    p = sum(comb(n, i) for i in range(w, n + 1)) / 2 ** n  # one-sided
    ac1 = np.corrcoef(v[:-1], v[1:])[0, 1] if len(v) > 2 else np.nan
    return w, n, p, ac1


rows = []
pairs = [("VOL21", "TSL0"), ("VOL21", "RAND20"), ("RED", "TSL0"), ("VOL36", "TSL0"), ("VOL18", "TSL0"),
         ("INC", "TSL0"), ("RAND20", "TSL0"), ("TSL0", "HB5"), ("TC", "HB5"), ("CAL0", "HB5"), ("VOL21", "RED"),
         ("E2", "TSL0"), ("E2VOL", "E2"), ("E2VOL", "TSL0"), ("E2VOLS1", "E2"), ("E2VOL", "VOL21")]
scopes = {"F1-F5": (1, 2, 3, 4, 5), "F4-F5 (mimo discovery)": (4, 5), "F2-F3": (2, 3)}
for a, b in pairs:
    for sname, fs in scopes.items():
        for L in (30, 60, 150):
            tot, ci, p0 = stratified_boot(a, b, L, fs)
            _, ci_m, p0_m = moving_block_boot(a, b, L, fs)
            w, n, ps, ac1 = sign(a, b, L, fs)
            rows.append(dict(pair=f"{a}-{b}", scope=sname, L=L, delta=round(tot, 2),
                             ci_strat=f"[{ci[0]:.0f}, {ci[1]:.0f}]", p_le0_strat=round(p0, 4),
                             ci_mbb=f"[{ci_m[0]:.0f}, {ci_m[1]:.0f}]", p_le0_mbb=round(p0_m, 4),
                             blocks_pos=f"{w}/{n}", sign_p=round(ps, 4), ac1=round(ac1, 2)))
df = pd.DataFrame(rows)
pd.set_option("display.width", 250, "display.max_rows", 500)
print(df.to_string(index=False))
df.to_csv(pathlib.Path(__file__).with_name("blocks.csv"), index=False)

# per-fold totals and per-fold concentration of the VOL21-TSL0 difference
for a, b in [("VOL21", "TSL0"), ("VOL21", "RAND20"), ("RED", "TSL0"), ("E2VOL", "E2"), ("E2", "TSL0")]:
    pf = [round((S[a][k] - S[b][k]).sum(), 2) for k in range(1, 6)]
    v60 = np.array([x for k, x in blocks(a, b, 60)])
    srt = np.sort(v60)[::-1]
    print(f"{a}-{b} per fold {pf}; top-3 60s blocks {srt[:3].round(0)} = {srt[:3].sum() / v60.sum():.0%} of total; "
          f"top-5 = {srt[:5].sum() / v60.sum():.0%}; total without top-5 = {v60.sum() - srt[:5].sum():.0f}")
