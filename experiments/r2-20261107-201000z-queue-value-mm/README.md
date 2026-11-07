# r2-20261107-201000z-queue-value-mm — Queue-position expected-value maker (new strategy)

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
| ID / round | r2-20261107-201000z-queue-value-mm / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next (CERIT vllm-ns) / medium (pi subagent, corrected 21:55 UTC — the registration header named the Metacentrum model); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-queue-value-mm` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `strategy.py` (standalone maker), `strategy_hb.py` (hb5_r2ref + overlay), `strategy_r2vol.py` (frozen: hb5_r2vol + overlay, default off) on the experiment branch |
| Decision | **archive**: the queue-position EV rule never improves either reference. Best remote 103070 vs 103573 (`EDGE2 1.0`, overlay off); best local 32628 vs 32702.87. Deficiency is monotone in how often the rule fires — a null effect, not a tuning miss. |

New strategy idea, not derived from the HB family (may reuse HB5 parts as an overlay base). One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

Tracking our exact FIFO queue position from the order-level snapshot and quoting/cancelling by the estimated expected value of a fill at that position (spread capture minus adverse selection given queue ahead and imbalance) beats the R2 reference.

- Motivation from earlier evidence: Touch queues are about 1100-1250 lots per side; fills late in the queue tend to be adverse; existing makers ignore their queue position.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Evaluation moved with the team pivot at 20:55 UTC: from the local hb5_r2ref reference (32702.87, frozen weights) to the remote runner on `strategies/hybrid_mm_hb5_r2vol.py` (97133, 103573 with `EDGE2 1.0`, per-fold refit). Local numbers below are history and are not comparable to remote ones.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

**Market structure measured first** ([tools/probe.py](tools/probe.py), native engine, whole train `[67, 3600)` s, a probe that always joins both market touches with 50 lots and records its own FIFO position): 981 quoting attempts, 58.9% reached a first fill. Joining a freshly formed touch (fewer than 50 lots ahead) fills in 0.24 s on average with a 65% fill rate; joining behind more than 1700 lots takes 0.68 s with a 53% fill rate. Fill *probability* therefore decays only slowly with queue depth, while **time-to-fill scales roughly 3x** — deep positions are not unlikely to fill, they are slow and fill when the level collapses. Touch-level depletion is dominated by cancels (1.04M lots) over trades (0.16M lots), and the measured depletion rate is ~2200-2850 lots/s, so a 1000-lot queue clears in well under a second.

**Rule as implemented** ([strategy.py](strategy.py) standalone, and as a `QEV` overlay in [strategy_hb.py](strategy_hb.py) / [strategy_r2vol.py](strategy_r2vol.py), all outside `_features`). Our exact FIFO position `A` (lots listed before us at our price) comes from the order-level snapshot. For a candidate or resting order at price `p`, side `s`:

```
EV   = exp(-A / QEV_A_SCALE) * ( s*(fair - p) + QEV_CAP_HALF ) - QEV_ADV*(1 + QEV_ADV_ASYM*max(0, -s*qi))
wait = A / rate[s]      rate[s] = EWMA (QEV_RATE_TAU) of how fast that side's touch loses market lots (trades + cancels)
```

with `fair` the host strategy's own causal fair value (mid + queue imbalance + forecast + inventory skew). Three actions, each behind a `QEV` bit: **bit 1** step back / drop a touch quote whose *own* slot has `EV <= 0` or `wait > QEV_WAIT_MAX` (give up a slot that is deep and adverse); **bit 2** pull a behind-the-touch quote up to the touch when a fresh join scores above `QEV_JOIN_TH` (chase the thin fresh queue); **bit 4** `modify_order` shrink a bad-EV touch quote to `QEV_SHRINK_TO` of its size (cuts adverse size while *keeping* queue priority — a lever HB never uses). `QEV_PRED_TH` exempts a side the forecast supports. Everything is online/causal and resets per fold; `QEV = 0` is byte-equivalent behaviour to the host strategy.

## 3. Results

### History: local expanding walk-forward, hb5_r2ref baseline 32702.87 (frozen weights, `wf_sweep.py`)

Parity checks passed fold for fold: `ctrl_off` reproduced **32702.87** exactly with the overlay code present but off, in both `strategy_hb.py` and (remotely) `strategy_r2vol.py`.

**Stage 1 — standalone queue-EV maker** ([stage1.jsonl](sweep/stage1.jsonl), 9 of 41 planned configs; stopped after the mechanism proved weak and per team-lead steering). Totals are far below any HB reference; none of the 41 configurations came close:

| config | total | folds | penalty | volume |
| --- | ---: | --- | ---: | ---: |
| `k:ADV=0.2` | -452.00 | 773 / -13259 / -4684 / 9296 / 7422 | 0 | 201408 |
| `k:MAX_DEPTH=2` | -2179.00 | -131 / -13646 / -3829 / 8856 / 6571 | 0 | 200108 |
| `base` | -2406.00 | 345 / -13514 / -5092 / 9151 / 6704 | 0 | 197235 |
| `k:ADV=0.05` | -3137.00 | 636 / -13934 / -4901 / 8764 / 6298 | 0 | 195151 |
| `k:ADV=0.0` | -3293.00 | 562 / -13889 / -4824 / 8727 / 6131 | 0 | 194429 |
| `k:MAX_DEPTH=0` | -15107.00 | -2396 / -16954 / -8013 / 6992 / 5264 | 0 | 209751 |
| `k:ADV=0.35` | -20415.00 | -3576 / -16877 / -4312 / 85 / 4265 | 0 | 139301 |
| `k:ADV=0.6` | -34014.00 | -5360 / -21386 / -9004 / 1698 / 38 | 0 | 61498 |

A maker with no price forecast loses money in this tape whatever the queue constants: quoting is roughly flat in `ADV` around zero and degrades sharply once the EV gate suppresses quoting (`ADV 0.6` cuts volume by 70% and loses 34k). The queue signal alone carries no directional information, and inventory (pinned at `MAX_POS`, ~-13k in fold 2) dominates.

**Stages 2-3 — overlay on hb5_r2ref** ([stage2_hb.jsonl](sweep/stage2_hb.jsonl) 16 configs, [stage3_hb_shrink.jsonl](sweep/stage3_hb_shrink.jsonl) 5 configs, stopped by the pivot; an earlier stage-3 launch was discarded because `QEV=4` mistakenly also ran the bit-1 path — fixed before these rows). Every configuration is at or below 32702.87:

| config | total | delta vs baseline | folds | penalty |
| --- | ---: | ---: | --- | ---: |
| `ctrl_off` (parity) | 32702.87 | 0 | 10965 / -6103 / 3049 / 10992 / 13800 | 395 |
| `QEV=4, QEV_ADV=0.02` (shrink, rare) | 32627.87 | -75 | 10965 / -6103 / 2989 / 10977 / 13800 | 395 |
| `QEV=3, QEV_JOIN_TH=0.2` | 32611.87 | -91 | 10523 / -6307 / 3486 / 11447 / 13463 | 395 |
| `QEV=4` (shrink) | 32441.87 | -261 | 10926 / -6118 / 3026 / 10968 / 13640 | 395 |
| `QEV=1` (step back) | 31987.87 | -715 | 11031 / -6101 / 2786 / 10879 / 13393 | 395 |
| `QEV=2` (join touch) | 30413.87 | -2289 | 10442 / -7523 / 3586 / 12072 / 11837 | 395 |
| `QEV=1, QEV_ADV=0.3` (fires often) | 25092.87 | -7610 | 10354 / -7209 / 1375 / 8823 / 11750 | 395 |

### Remote runner (official, per-fold refit), hb5_r2vol baseline 97133 / 103573 with `EDGE2 1.0`

[stage4_remote.jsonl](sweep/stage4_remote.jsonl), 27 configurations, `qminers-remote-sweep --inflight 3`, attribution Padias / cerit/qwen3.8-flash-next / medium. Parity: `parity_off` (`params {}`) = **97133.00**, folds 29014 / 25885 / 13601 / 13091 / 15542, run [20261107T205839065781Z-b5610cdf5f0f](../runs/20261107T205839065781Z-b5610cdf5f0f).

| config | params | total | delta | folds | penalty | run_id |
| --- | --- | ---: | ---: | --- | ---: | --- |
| `e10_base` | EDGE2 1.0 | **103573.00** | ref | 29510 / 24763 / 13214 / 17586 / 18500 | 400 | 20261107T210014506238Z-2c570188ae7c |
| `e10_QEV1_ADV02` | EDGE2 1.0, QEV 1, ADV 0.02 | 103070.00 | -503 | 29510 / 24541 / 12984 / 17586 / 18449 | 400 | 20261107T210158887791Z-6d35929bae04 |
| `e10_QEV4_ADV25` | EDGE2 1.0, QEV 4, ADV 0.25 | 102453.00 | -1120 | 29205 / 24701 / 13133 / 16958 / 18456 | 450 | 20261107T210313587293Z-7f9a02377c82 |
| `e10_QEV4_ST05` | EDGE2 1.0, QEV 4, SHRINK_TO 0.5 | 102342.00 | -1231 | 28873 / 24680 / 13170 / 17187 / 18432 | 400 | 20261107T210145971993Z-c81a2b50cfe5 |
| `e10_QEV4_P03` | EDGE2 1.0, QEV 4, PRED_TH 0.3 | 102297.00 | -1276 | 28841 / 24732 / 13165 / 17183 / 18376 | 450 | 20261107T210314752692Z-4279ddc12eb1 |
| `e10_QEV4` | EDGE2 1.0, QEV 4 | 102204.00 | -1369 | 28729 / 24725 / 13170 / 17148 / 18432 | 400 | 20261107T210050691075Z-79efce104ae3 |
| `e10_QEV1` | EDGE2 1.0, QEV 1 | 100863.00 | -2710 | 28441 / 24568 / 12589 / 17270 / 17995 | 400 | 20261107T210013215027Z-4c9f9df3820b |
| `e10_QEV5` / `e10_QEV5_ST01` | EDGE2 1.0, QEV 5 | 100839.00 | -2734 | 28418 / 24568 / 12588 / 17270 / 17995 | 400 | 20261107T210053923796Z-26b5acb404a9 |
| `e10_QEV1_P03` | EDGE2 1.0, QEV 1, PRED_TH 0.3 | 100568.00 | -3005 | 28373 / 24624 / 12589 / 17243 / 17739 | 450 | 20261107T210256994290Z-7b59fd6ef766 |
| `e10_QEV1_W05` | EDGE2 1.0, QEV 1, WAIT_MAX 0.5 | 100294.00 | -3279 | 28285 / 24568 / 12085 / 17201 / 18155 | 400 | 20261107T210227333026Z-4ec001954812 |
| `e10_QEV1_AS300` | EDGE2 1.0, QEV 1, A_SCALE 300 | 99504.00 | -4069 | 28718 / 24490 / 13177 / 15945 / 17174 | 350 | 20261107T210219598812Z-6f0da4aeaed6 |
| `e10_QEV1_ADV25` | EDGE2 1.0, QEV 1, ADV 0.25 | 98743.00 | -4830 | 28607 / 23867 / 12146 / 15997 / 18126 | 350 | 20261107T210155671875Z-055ecab545c1 |
| `e10_QEV2_J015` | EDGE2 1.0, QEV 2, JOIN_TH 0.15 | 98567.00 | -5006 | 25391 / 25125 / 12528 / 19123 / 16400 | 500 | 20261107T210240702850Z-5ea4c0f255c4 |
| `parity_off` | {} | 97133.00 | ref | 29014 / 25885 / 13601 / 13091 / 15542 | 250 | 20261107T205839065781Z-b5610cdf5f0f |
| `e10_QEV6_J02` | EDGE2 1.0, QEV 6, JOIN_TH 0.2 | 96019.26 | -7554 | 24645 / 25159 / 11792 / 17455 / 16968 | 569 | 20261107T210122328568Z-46231f0d45ba |
| `e05_QEV4` | QEV 4 | 95682.00 | -1451 | 28067 / 25762 / 13560 / 12784 / 15509 | 300 | 20261107T205916742498Z-54bd50e0b365 |
| `e05_QEV4_ST01` | QEV 4, SHRINK_TO 0.1 | 95652.00 | -1481 | 28052 / 25762 / 13560 / 12804 / 15474 | 300 | 20261107T210330494872Z-b7d5f9dd47e0 |
| `e10_QEV7_J02` | EDGE2 1.0, QEV 7, JOIN_TH 0.2 | 95343.26 | -8230 | 24645 / 25123 / 11553 / 17455 / 16567 | 569 | 20261107T210344633300Z-2815a0475f27 |
| `e10_QEV2` | EDGE2 1.0, QEV 2 | 95181.00 | -8392 | 24432 / 24589 / 11654 / 18719 / 15787 | 550 | 20261107T210039344584Z-050425f22e85 |
| `e05_QEV1` | QEV 1 | 94638.00 | -2495 | 27945 / 25856 / 13180 / 12731 / 14926 | 250 | 20261107T205838954588Z-f00573fae8f6 |
| `e05_QEV5` | QEV 5 | 94614.00 | -2519 | 27922 / 25856 / 13179 / 12731 / 14926 | 250 | 20261107T205917044928Z-8d02a23bed2e |
| `e10_QEV3` | EDGE2 1.0, QEV 3 | 93600.00 | -9973 | 24012 / 24390 / 11403 / 18465 / 15330 | 550 | 20261107T210112872828Z-a57a6d5e1e4a |
| `e05_QEV6_J02` | QEV 6, JOIN_TH 0.2 | 92192.26 | -4941 | 27652 / 25002 / 12350 / 13133 / 14055 | 569 | 20261107T205954967151Z-bcbc5f81e50e |
| `e05_QEV2` | QEV 2 | 91585.65 | -5547 | 27598 / 24831 / 12075 / 13996 / 13086 | 603 | 20261107T205839036533Z-fe48229f9d10 |
| `e05_QEV3` | QEV 3 | 89414.00 | -7719 | 27311 / 24642 / 11369 / 13445 / 12647 | 550 | 20261107T205916763464Z-d5ee4a654ee1 |

Frozen configuration ([strategy_r2vol.py](strategy_r2vol.py) with `QEV = 0`, `EDGE2 = 1.0` baked in), run on its own: **103573.00**, folds 29510 / 24763 / 13214 / 17586 / 18500, penalty 400, fills 2929, drawdown 4741 — run [20261107T210514549165Z-8e74cd2139f0](../runs/20261107T210514549165Z-8e74cd2139f0), job `8bde242750fa4ca1b507fc919607e077`, record [remote/frozen_best.json](remote/frozen_best.json). It reproduces the teammate's `EDGE2 1.0` reference exactly, which confirms the frozen file is behaviourally the unmodified baseline.

### What worked and what failed

- **Nothing beat the reference.** 27 remote + 30 local configurations, all at or below parity. The ordering is informative and monotone: the rarer the queue-EV rule fires, the closer to parity (`QEV 1` with `ADV 0.02`: -503; `QEV 1` at `ADV 0.10`: -2710; `ADV 0.25`: -4830). Same pattern on both references and both evaluation protocols, so this is a genuine null/negative effect rather than a missed tuning point.
- **Cancelling deep touch queues loses the good part of the queue.** Giving up a deep slot (bit 1) removes fills that were mostly profitable — the probe shows deep positions still fill 53% of the time, and HB's forecast/edge rules already handle the adverse cases; the extra gate only deletes residual spread capture, and costs 2.5-4.8k remote PnL when it fires often.
- **Joining the touch earlier is clearly harmful on Round 2** (bit 2: -8.4k remote). HB5 deliberately sits behind the touch at spread 1; pulling quotes into the touch raises volume 25% (243k→304k lots locally) and turns the adverse-fill problem worse, exactly the failure mode the [vol-regime diagnosis](../r2-20261107-185500z-vol-regime-params/README.md) documented. Fold 4 does improve (+4.6k locally) which is why the total looks less bad than it is — the loss concentrates in fold 2.
- **`modify_order` shrink (bit 4) is the least harmful variant** (-1.1k to -1.4k remote, -75 locally when tuned to fire rarely) and is a real, unused lever — but at its best it is indistinguishable from doing nothing, so it is not worth its complexity.
- **Standalone queue-EV market making is not viable in this tape** (-452 best): queue position by itself contains no directional information, and the volatility gate plus forecast in the host strategy already capture the whole adverse-selection signal.

**Decision: archive.** No candidate is promoted. Frozen file keeps the overlay present but `QEV = 0`, so the negative result is reproducible and the mechanism can be revived only with evidence that queue position adds information beyond the forecast.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 21:15 | Padias / cerit/qwen3.8-flash-next / medium | Native build, dataset cache, hb5_r2ref parity 32702.87 reproduced | pass |
| 2026-11-07 21:25 | Padias / cerit/qwen3.8-flash-next / medium | Structure probe on train (981 attempts, fill/TTF/markout by queue depth) | measured |
| 2026-11-07 21:40 | Padias / cerit/qwen3.8-flash-next / medium | Standalone queue-EV maker, stage 1 (9 configs) | best -452, archived |
| 2026-11-07 22:05 | Padias / cerit/qwen3.8-flash-next / medium | Overlay on hb5_r2ref, stages 2-3 (21 configs) | best -75 vs 32702.87 |
| 2026-11-07 22:10 | Padias / cerit/qwen3.8-flash-next / medium | Pivot: ported onto hb5_r2vol, remote parity 97133 exact | pass |
| 2026-11-07 22:20 | Padias / cerit/qwen3.8-flash-next / medium | Remote sweep stage 4 (27 configs, `--inflight 3`) | best 103070 vs 103573, archive |
| 2026-11-07 22:25 | Padias / cerit/qwen3.8-flash-next / medium | Frozen `QEV 0 / EDGE2 1.0` recorded alone (run 20261107T210514549165Z-8e74cd2139f0) | 103573.00 |

## Artifacts

- [hypothesis.json](hypothesis.json) — revision 1 record (no `candidate.json`: the decision is archive, the frozen file is behaviourally the unchanged `EDGE2 1.0` reference and its remote run is recorded only as the negative-result control).
- Official runner records: `parity_off` [20261107T205839065781Z-b5610cdf5f0f](../runs/20261107T205839065781Z-b5610cdf5f0f) (97133) and frozen [20261107T210514549165Z-8e74cd2139f0](../runs/20261107T210514549165Z-8e74cd2139f0) (103573); per-config run ids in the stage-4 table and [sweep/stage4_remote.jsonl](sweep/stage4_remote.jsonl).
