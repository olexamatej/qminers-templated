# Queue-aware market maker: experiment report (2026-11-07)

Submission candidate: [`strategy.py`](strategy.py),
sha256 `ecc3087c6b9841e1ea6b4eefa577628ab1f152413f3ee6c7b85e3072a7ad1e84`.
Research version with every tested knob: [`research/qmm.py`](research/qmm.py).
Every trial (433 rows, none failed): [`research/trial_ledger.csv`](research/trial_ledger.csv); checkpoint JSONL in [`research/checkpoints/`](research/checkpoints/).
Method and decisions: [my-quant wiki page](https://github.com/olexamatej/my-quant/blob/arena-learning-lab/wiki/analyses/arena-queue-market-maker.md). Czech summary and team-protocol disclosure: [README.md](README.md).

## Engine, data and protocol

* **Engine.** Official starter simulator (`qminers-templated` commit `3414b72`, `simulator/`
  identical to the organizer's initial commit `d13139d`), Python reference (`QMINERS_PYTHON=1`),
  CLI competition settings: 5 ms latency, penalty 10,000/s strictly above |100|, rejection above
  potential |1000|, 20-tick depth. The sibling checkout was being edited by another session
  during this work, so every headline number was re-run on a pristine `git archive 3414b72 simulator`
  extraction and reproduced exactly (`research/checkpoints/pristine-engine-rerun.jsonl`).
* **Data.** `sample_v2.csv` (sha256 `dd4e00e2…1d08`, 2,000,000 rows, 0–5749.9 s; identical to the
  team repo's current `data/sample.csv.gz`). Round 1 public tape `round1.csv` (sha256
  `362e8208…5940`, 4,411,336 rows, 0–12,000 s), copied from the team checkout after it appeared.
* **Windows.** A window is a prefix CSV ending at the window end; the strategy sees the whole
  prefix (book and features rebuilt causally) but may only send orders from the window start
  (`TRADE_START_US`). PnL = engine PnL at the prefix end (terminal markout included), zero
  starting inventory. Blocks are 287.5 s.

| Window | Rows | Role |
|---|---|---|
| sample_v2 0–3450 s | 1.2 M | train (all sweeps s01–s10) |
| sample_v2 3450–4600 s | | validation (checkpoints cp1–cp3) |
| sample_v2 4600–5749.9 s | | test: first access with the edge-0.4 freeze; reused once for the final |
| round1 0–7200 s | 2.6 M | train after the frozen Round 1 check (r1s01, joint01–02) |
| round1 7200–9600 s | | validation (cp3) |
| round1 9600–12000 s | | final test, single windowed access |

**Holdout honesty.** The full Round 1 tape was first run once with the edge-0.4 freeze and four
references (`research/checkpoints/round1-frozen.jsonl`). That run showed the sample_v2-tuned edge was too conservative
on Round 1, after which Round 1 was split and used for development. The final edge (0.2) was chosen
using validation evidence. Only the Round 1 9600–12000 s window was untouched by selection, and
even it was part of the aggregate frozen full-tape run. Both tapes come from the same Arena
replay mechanics, so neither tests different market rules.

## What the data look like

| | sample_v2 (train) | Round 1 (train) |
|---|---|---|
| Spread 1 / 2 ticks (time) | 41% / 58% | 93% / 7% |
| Market best-level depth (median) | ~770 lots | ~900 lots |
| Aggressive (IOC) flow | 5.9 trades/s, ~550 lots/s | 7.9 trades/s, ~1125 lots/s |
| Limit order size | uniform 20–40 | 1 … 900+ (median 14) |
| Limit order life | median 0.5 s | |
| 1 s mid std | 0.50 ticks | 0.93 ticks |
| Variance ratio 60 s | 1.18 (slight momentum) | 0.90 (slight reversion) |

Queue imbalance at the best prices predicts the next mid move strongly (sample_v2, spread 1:
P(up) 0.17 at qi < −0.8, 0.83 at qi > 0.8). Taker impact is transient (≈ +0.26 ticks after 1 s,
≈ 0 after 5 s); taker signs are uncorrelated. Fitted fair tilt (1 s horizon, sample_v2 train):
`0.096 qi + 0.296 qi³` at spread 1, `0.521 qi − 0.222 qi³` at spread ≥ 2.

## Experiments (train window unless noted)

| Sweep | Question | Result |
|---|---|---|
| s01 (48) | One quote per side: edge / hysteresis / QI scale | All below the baseline (≤137k vs 139k); keeping an order the market has left is bad |
| s02 (24) | Order size 100 vs 200 | 200 better: capacity is the constraint |
| s03 (36) | Several orders per side, wait-for-cancel, min size | **MAX_ORDERS ≥ 3: 172k (+24% vs baseline)**; QI tilt adds ~+7% |
| s04 (18) | Price skew (linear + cubic in inventory) | **Every skew loses** (best skewed 149k vs 172k) |
| fill markouts | Which fills pay | All fill kinds and states positive at 0.1–30 s; joins ~+0.6–0.75, improve-inside lowest |
| s05 (18) | Keep orders behind the touch for queue priority | Strongly negative (ties capacity) |
| pinned diag | Time at the limit | \|inv\| = 100 for 63% of time; reducing order at queue front only 1.5% of that |
| s06 (8) | Replace without waiting for cancel ack + unwind | +0.8%, one 50 penalty |
| s07 / s09 (90) | 1 s momentum, sizes, order count | Flat plateau (±1%) |
| s08 (32) | Separate edge for spread 1 / ≥2 | Flat; no hysteresis best |
| s10 (10) | Edge-threshold inventory skew | **Also loses**, monotonically |
| Round 1 r1s01 (24) | Same structure on Round 1 | Edge 0.4 far too picky (1-tick market); 0.2–0.25 best |
| joint01 (48) | Joint grid on both train sets | Pre-declared max-min ratio vs sibling v2 picks edge 0.25 (+8.8% both) |
| joint02 (16) | Cancel same-side excess on each fill | Removes nearly all race penalties, slight gain |

## Results (official engine, 5 ms unless noted)

| Strategy | sample_v2 train | sample_v2 val | sample_v2 test† | Round 1 train | Round 1 val | **Round 1 test** |
|---|---:|---:|---:|---:|---:|---:|
| no trade | | | 0 | | | 0 |
| baseline_imm (original sibling maker) | 138,849 | 44,418 | 42,663 | | 57,790 | 57,193 |
| baseline_imm_v2 (sibling, later copy) | 159,717 | 50,878 | 50,833 | 245,851 | 88,384 | 88,060 |
| **queue_mm (final)** | 171,726‡ | 54,588 | 55,554 | 274,712‡ | 91,022 | **89,543** |

† reused holdout. ‡ from `qmm.py` with identical parameters (the frozen file differs by ≤ 0.1%).
Final-strategy penalties at 5 ms: 0 on every sample_v2 window; 50 / 209 / 50 on Round 1
train / val / test (rare replace-before-ack races, unwound at once). Every 287.5 s block of every
strategy in this table is positive.

Paired per-block comparison of the final strategy with the sibling's later maker: sample_v2 val
wins 4/4 (t ≈ 10), Round 1 train 25/26 (t ≈ 7), Round 1 val 5/9 (t ≈ 0.7). **On Round 1 the two
are statistically tied; on sample_v2 the final strategy is clearly ahead.** Both are far ahead of
the original baseline.

Latency stress (Round 1 test): 10 ms 85,929 (penalty 100); 25 ms 75,844 (penalty 2,500). The
replace-before-ack trick becomes costly if the deployed latency is much larger than 5 ms; set
`OVERSUB = False` in that case (no penalties at any tested latency, ≈ 3–4% less PnL on Round 1).

Full sample_v2 tape through the official CLI wrapper (`arena.run`, includes training data):
287,302 for the edge-0.4 freeze; the original baseline reports 223,010 on the same tape.

## Reproduce (from the repository root)

```bash
# prefix CSVs for windows (ignored data dir; QMM_DATA overrides the location)
mkdir -p data/qmm-windows && cd data/qmm-windows
awk -F, 'NR==1 || $1<7200' ../round1.csv > r1_train.csv
awk -F, 'NR==1 || $1<9600' ../round1.csv > r1_upto9600.csv
ln -s ../round1.csv round1.csv   # the r1test window replays the whole file (team rules: do not open test)
# sample_v2 windows: v2_train.csv (<3450), v2_upto4600.csv (<4600), sample_v2.csv
cd ../..
export QMINERS_PYTHON=1 PYTHONPATH=experiments/r1-20261107-130600z-queue-mm/research:.
.venv/bin/python -m harness --strategy experiments/r1-20261107-130600z-queue-mm/strategy.py --window r1train
.venv/bin/python -m sweep --name <fresh> --strategy experiments/r1-20261107-130600z-queue-mm/research/qmm.py --grid '{"EDGE": [0.2, 0.25]}' --window r1train
.venv/bin/python -m unittest discover -s experiments/r1-20261107-130600z-queue-mm/research -p 'test_*.py'
```

Sweep JSONL from the original work stays local; the ledger CSV keeps every row. `qmm.py` gained
knobs during the work, each defaulting to the earlier behavior, so older sweep rows reproduce with
their recorded parameters. Baseline copies `research/baseline_imm*.py` add only a `TRADE_START_US`
gate to the team makers (original `5641a49c…`, later copy taken ~12:00 UTC).
