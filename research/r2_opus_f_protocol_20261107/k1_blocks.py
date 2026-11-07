"""60 s paired block deltas for K1 and its components vs TSL0 (refit expanding WF, train folds only).

Usage: python3 -I k1_blocks.py <repo>/experiments/runs
Blocks are not independent (inventory and regimes persist); numbers are descriptive.
"""
import csv
import pathlib
import sys

RUNS = pathlib.Path(sys.argv[1])
IDS = {"TSL0": "20261107T200419379116Z-856547763c07", "K1": "20261107T203857195521Z-9384d1d9921f",
       "NOIMP": "20261107T203420243873Z-54d732f88709", "NOFLIP": "20261107T203702510241Z-f76ae8ee306f"}


def blocks(run, fold, width=60):
    rows = list(csv.DictReader(open(RUNS / run / "folds" / str(fold) / "pnl.csv")))
    t0 = int(rows[0]["timestamp_us"])
    cum = {}
    for r in rows:
        cum[(int(r["timestamp_us"]) - t0) // (width * 1_000_000)] = float(r["pnl"])
    out, prev = [], 0.0
    for b in sorted(cum):
        out.append(cum[b] - prev)
        prev = cum[b]
    return out


for name in ("K1", "NOIMP", "NOFLIP"):
    allb = []
    print(f"== {name} - TSL0, 60 s blocks")
    for k in range(1, 6):
        a, b = blocks(IDS[name], k), blocks(IDS["TSL0"], k)
        d = [round(x - y) for x, y in zip(a, b)]
        allb += [(k, i, x) for i, x in enumerate(d)]
        print(f"  F{k}: sum {sum(d):+} blocks {d}")
    tot = sum(x for _, _, x in allb)
    top = sorted(allb, key=lambda z: -z[2])[:5]
    nz = [x for _, _, x in allb if x != 0]
    print(f"  total {tot:+}; top5 {top} = {100 * sum(z[2] for z in top) / tot:.0f}% of total; "
          f"positive blocks {sum(x > 0 for x in nz)}/{len(nz)}")
    f45 = [x for k, _, x in allb if k in (4, 5) and x != 0]
    print(f"  F4-F5: sum {sum(f45):+}; positive {sum(x > 0 for x in f45)}/{len(f45)}")
