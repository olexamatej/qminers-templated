"""Summarize actual simulator receipts and paired, nonoverlapping 60 s blocks."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name):
    root = HERE / "runs" / name
    result = json.loads((root / "result.json").read_text())
    with (root / "pnl.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    times = np.array([float(r["elapsed_s"]) for r in rows])
    pnl = np.array([float(r["pnl"]) for r in rows])
    assert abs(pnl[-1] - result["pnl"]) < 1e-6

    def at(boundaries):
        indices = np.searchsorted(times, boundaries, side="right") - 1
        return pnl[np.maximum(indices, 0)]

    blocks = np.diff(at(np.arange(0, 6001, 60)))
    segments = np.diff(at(np.arange(0, 6001, 1200)))
    halves = np.diff(at([0, 3000, 6000]))
    dd = float(np.max(np.maximum.accumulate(pnl) - pnl))
    return result, blocks, segments, halves, dd


base, base_blocks, base_segments, base_halves, base_dd = load("off")
expected = json.loads((HERE.parent / "r4-20261108-074000z-visible-gap-edge" /
                       "recorder-result.json").read_text())
assert base == expected, "OFF must reproduce B in every result field"
report = {}
for name in ("off", "on", "placebo"):
    result, blocks, segments, halves, dd = load(name)
    delta_blocks = blocks - base_blocks
    se = float(np.std(delta_blocks, ddof=1) * np.sqrt(len(blocks)))
    delta = result["pnl"] - base["pnl"]
    t = delta / se if se else 0.0
    row = dict(pnl=result["pnl"], delta=delta, paired_t=t, block_se=se,
               delta_segments=(segments-base_segments).tolist(),
               delta_halves=(halves-base_halves).tolist(),
               penalty=result["breach_penalty"], penalty_delta=result["breach_penalty"]-base["breach_penalty"],
               fills=result["fills"], volume=result["traded_volume"], sampled_drawdown=dd,
               gap_to_target=1_500_000-result["pnl"],
               source_sha256=hashlib.sha256((HERE/f"{name}.py").read_bytes()).hexdigest(),
               largest_block_deltas=sorted(delta_blocks.tolist())[-5:],
               delta_excluding_top2=float(delta-np.sort(delta_blocks)[-2:].sum()))
    report[name] = row
    print(name, json.dumps(row))
(HERE / "measurement.json").write_text(json.dumps(report, indent=2) + "\n")
