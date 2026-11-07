"""Selection-risk summary: block-bootstrap SE/z for key paired deltas, Bonferroni/Sidak over K variants,
location of dominant 60 s blocks, and count of distinct variants evaluated on the identical R2 WF plan.
usage: python -I multtest.py <L>/experiments/runs   (run from this directory; imports blocks.py helpers)"""
import sys, json, pathlib, runpy
import numpy as np, pandas as pd
from scipy.stats import norm
here = pathlib.Path(__file__).parent
sys.argv = [str(here / "blocks.py"), sys.argv[1]]
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    G = runpy.run_path(str(here / "blocks.py"))
S, blocks, rng = G["S"], G["blocks"], np.random.default_rng(7)

rec = pd.read_json(here / "receipts.json")
r2 = rec[(rec.ds.astype(str).str.startswith("88ff641e")) & (rec.plan == "4f4e3444") & (rec.n == 5)]
distinct = r2.drop_duplicates(["strat_sha", "fit"])
print(f"registered WF runs on identical plan: {len(r2)}; distinct (strategy sha, fit): {len(distinct)} "
      f"(fixed {int((distinct.fit == 'fixed').sum())}, refit {int((distinct.fit == 'hb25-ols-v1').sum())})")

def boot_se(a, b, L=60, folds=(1, 2, 3, 4, 5), B=20000):
    bl = [(k, v) for k, v in blocks(a, b, L) if k in folds]
    byf = {k: np.array([v for kk, v in bl if kk == k]) for k in folds}
    draws = np.zeros(B)
    for k, x in byf.items():
        draws += x[rng.integers(0, len(x), size=(B, len(x)))].sum(1)
    return sum(x.sum() for x in byf.values()), draws.std()

for (a, b) in [("VOL21", "TSL0"), ("VOL36", "TSL0"), ("RED", "TSL0"), ("VOL21", "RAND20"), ("TSL0", "HB5")]:
    for folds, tag in [((1, 2, 3, 4, 5), "F1-F5"), ((4, 5), "F4-F5")]:
        d, se = boot_se(a, b, folds=folds)
        z = d / se
        p = 1 - norm.cdf(z)
        out = [f"{a}-{b} {tag}: delta {d:9.0f} SE60 {se:7.0f} z {z:5.2f} p1 {p:.4f}"]
        for K in (10, 25, 35, 50):
            out.append(f"Bonf K={K}: {min(1, K * p):.3f}")
        print("  ".join(out))

v = [(k, i, x) for i, (k, x) in enumerate(blocks("VOL21", "TSL0", 60))]
v.sort(key=lambda t: -t[2])
print("top 60 s blocks VOL21-TSL0 (fold, block-start s within fold, delta):",
      [(k, (i - sum(1 for kk, _, _ in v if kk < k and False)) , round(x)) for k, i, x in v[:6]])
# block start within fold
per = {}
for k in range(1, 6):
    bl = [x for kk, x in blocks("VOL21", "TSL0", 60) if kk == k]
    per[k] = bl
for k, bl in per.items():
    print(f"F{k} 60s-block deltas VOL21-TSL0:", [int(round(x)) for x in bl])
