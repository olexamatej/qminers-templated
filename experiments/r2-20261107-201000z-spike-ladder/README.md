# r2-20261107-201000z-spike-ladder — Deep ladder that catches overshoots (new strategy)

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-201000z-spike-ladder / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-spike-ladder` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-spike-ladder/strategy.py` (local history) and `strategy_r2vol.py` (remote port) on the experiment branch |
| Decision | rejected — ladder overlay never beats `hybrid_mm_hb5_r2vol.py` + EDGE2 1.0 (best ladder-on 97 881 vs 103 573 remote). Ships default-off with exact parity (run_id [20261107T212835166652Z-d8da0feef280](../runs/20261107T212835166652Z-d8da0feef280/outcome.json): 97 133) |

New strategy idea, not derived from the HB family (may reuse HB5 parts as an overlay base). One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

Small passive orders resting several ticks behind the touch, placed and removed by trailing volatility, catch sweep overshoots that partially revert and are exited quickly near mid, earning positive PnL standalone or as an overlay on the R2 reference.

- Motivation from earlier evidence: R2 has frequent large sweeps; 30 s reversal is stronger than in R1; deep orders keep queue priority.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Implemented and measured (not just proposed). Two carriers:

1. `strategy.py` — deep-ladder overlay on `hb5_r2ref.py` (local history, old baseline): passive LIMIT entries `LADDER_DEPTH` ticks behind the touch on both sides, own per-side budget `LADDER_BUDGET`, exits at entry ∓ `LADDER_EXIT_TICKS` (passive, mean-reversion), time stop converts to marketable IOC, optional trailing-vol and 3 s-trend entry gates, `NO_MAKER` switch to measure the ladder standalone.
2. `strategy_r2vol.py` — the same overlay ported onto the team baseline `hybrid_mm_hb5_r2vol.py` (per PIVOT). Default OFF ⇒ byte-exact parity; band-safe: all ladder orders and the maker share one worst-case band accounting (`_side`/`_take`/`_guard` subtract open ladder quantity). During the volatility gate — when the baseline pulls all its passive quotes — the ladder is the only resting player (`LADDER_GATE_ONLY`).

Failure mode found by fill-level diagnostics (`tools/diag_run.py`): ladder round trips are asymmetric — passive exits win +1 tick when the sweep overshoots, but the losers are continuation runs where the exit never fills and the timeout IOC dumps −10…−28 ticks. Net negative at every depth (3/5/8/12), size, budget, exit target and time stop, standalone and overlayed, with and without EDGE2, gate-only and always-on. High-vol-only operation (gate-only) is worse than always-on, confirming the lead’s adverse-selection warning: a fill deep in the book during Round 2 vol is a knife catch, not an overshoot gift.

## 3. Results

### 3.1 Local history (vs old hb5_r2ref baseline 32 702.87, `--fit fixed`)

`sweep/s1.jsonl`, `sweep/s2.jsonl` (wf_sweep, `--workers 1`): ladder overlay on hb5_r2ref lost monotonically with ladder activity — best overlay 30 316 (d5 s10) vs 32 703 baseline; standalone ladder −1 698 (vol-gate 2.0) … −8 015 across 15 gate/depth/exit variants. Kept as history; superseded by the remote evaluation below.

### 3.2 Remote walk-forward (team baseline; refit per fold; `sweep/r1b_remote.jsonl`, `sweep/r2_remote.jsonl`)

| Config (on strategy_r2vol.py) | total | folds | penalty |
| --- | ---: | --- | ---: |
| `e2` = EDGE2 1.0 (team best reference) | **103 573** | 29510 / 24763 / 13214 / 17586 / 18500 | 400 |
| `parity` = ladder off (= r2vol baseline) | 97 133 | 29014 / 25885 / 13601 / 13091 / 15542 | 250 |
| `L-d5-s10-b25` (best ladder-on, any variant) | 97 881 | 28288 / 22696 / 12396 / 16835 / 17666 | 250 |
| `L-d5-s25-b50` (+ room30, x2, x3, t5, t30 — all identical) | 88 282 | 26166 / 19093 / 10950 / 15648 / 16425 | 400 |
| `L-d8-s25-b50` | 88 659 | 26441 / 19265 / 11072 / 15291 / 16590 | 400 |
| `L-d3-s25-b50` | 87 987 | 27367 / 18853 / 9863 / 15498 / 16406 | 400 |
| `L-d5-e0` / `L-d5-e0-ao` (no EDGE2) | 82 561 / 73 727 | — | 200 / 150 |
| `L-d5-s25-b50-ao` (always-on entries) | 79 288 | 21074 / 18690 / 10263 / 15022 / 14239 | 300 |
| `L-d5-s50-b100` | 72 224 | 21460 / 13301 / 10253 / 12785 / 14425 | 250 |
| `L-d12-s10-b25-t30` | 97 363 | 28398 / 22878 / 12475 / 16835 / 16777 | 250 |
| `L-d5-s10-b25` with t30 / t120 / x2 (exit params inert at s10) | 97 881 | identical to `L-d5-s10-b25` | 250 |

19 ladder-on configs measured, none above `parity`, let alone `e2`. Ladder fills cluster inside gate windows precisely where the baseline deliberately goes flat — every ladder-on fold loses 1–5 k vs the same config without the ladder.

### 3.3 Reusable finding: cancel-vs-fill tracking discipline

First r1 batch showed 1 M-scale penalties (`sweep/r1_remote.jsonl`, superseded): removing an order from strategy bookkeeping at cancel-send instead of at its terminal event lets a fill that wins the race become an untracked engine fill ⇒ permanent inventory divergence (23 lots) ⇒ unbounded |inv| beyond MAX_POS with zero unwinds. Fix (keep orders until `_CANCELED`/`_FILLED`): zero divergence, zero penalty. Any overlay on the HB family must mirror the maker’s event-driven removal.

### 3.4 Decision

Rejected as a money-maker; `strategy_r2vol.py` ships with `LADDER_ON = False` and exactly reproduces the team baseline (97 133, run_id above). The overlay code remains available for future gate-time activity ideas, but “rest deep and catch sweeps” is dead in this tape: overshoot reverts are not large or frequent enough relative to continuation losses at 5–12 ticks deep.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:10–20:35 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Local overlay + standalone ladder sweeps on hb5_r2ref (s1, s2; 30 configs, workers 1) | all below 32 703 baseline; mechanism negative standalone |
| 2026-11-07 20:35–20:55 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Fill-level diagnostics: round-trip asymmetry +1 vs −10…−28 | root cause of the loss |
| 2026-11-07 20:55–21:10 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | PIVOT: port overlay to hybrid_mm_hb5_r2vol + EDGE2, remote sweep r1 (15 configs) | band-tracking bug found & fixed (see 3.3) |
| 2026-11-07 21:10–21:35 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Remote r1b (15) + r2 (4) with fixed port | best ladder-on 97 881 < e2 103 573 → rejected |
| 2026-11-07 21:30 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Frozen default-off parity run | 97 133, run_id 20261107T212835166652Z-d8da0feef280 |
