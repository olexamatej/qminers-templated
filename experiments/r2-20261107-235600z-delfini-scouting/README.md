# r2-20261107-235600z-delfini-scouting — Public leader mechanism scouting

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · kimi · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T023601454964Z-c2d6b2df1034](../runs/20261108T023601454964Z-c2d6b2df1034/outcome.json) | r2-20261107-235600z-delfini-scouting-joint6-B001 | LufyCZ · kimi · xhigh | 88ff641e / train | Dokončeno | 182304 | 3512 | 331.36 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36460.7 | 4861.43 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 36220.29; F2: 54513.0; F3: 45514.0; F4: 22792.35; F5: 23264.0 |
| [20261108T023623431510Z-f1ef18d641e5](../runs/20261108T023623431510Z-f1ef18d641e5/outcome.json) | r2-20261107-235600z-delfini-scouting-band200-C001 | LufyCZ · kimi · xhigh | 88ff641e / train | Dokončeno | -1.30581e+07 | 2.83387e+06 | 1.33418e+07 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2.61161e+06 | -348215 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -2550439.489999992; F2: -2833870.4900000575; F3: -2604275.019999993; F4: -2553547.490000008; F5: -2515934.159999979 |
| [20261108T024548543359Z-6334e94a9554](../runs/20261108T024548543359Z-6334e94a9554/outcome.json) | r2-20261107-235600z-delfini-scouting-jump-bidirectional-C002 | LufyCZ · kimi · xhigh | 88ff641e / train | Dokončeno | 171500 | 3512 | 5784.52 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34300.1 | 4573.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 33737.08; F2: 50106.200000000004; F3: 43871.85; F4: 22880.35; F5: 20905.0 |
| [20261108T024554388207Z-b35c1c5a56a7](../runs/20261108T024554388207Z-b35c1c5a56a7/outcome.json) | r2-20261107-235600z-delfini-scouting-jump-short-C003 | LufyCZ · kimi · xhigh | 88ff641e / train | Dokončeno | 172730 | 3512 | 3627.3 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34545.9 | 4606.13 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 32809.29; F2: 52263.21; F3: 43871.85; F4: 22880.35; F5: 20905.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-235600z-delfini-scouting / 2 |
| Team member / AI model / reasoning effort | LufyCZ / `kimi` / `xhigh` |
| Branch | `experiments/r2-20261107-235600z-delfini-scouting` |
| Created | 2026-11-07T23:56Z, after the public leaderboard observation below and before any new market-tape or strategy measurement |
| Parent evidence | [Round 7 regime IFJ selection](../r2-20261107-211600z-regime-switch/README.md#round-7-user-request-2304-utc-5-more-minutes), [full public runner comparison](../../archive/round2/experiments/r2-20261107-222600z-leaderboard-top100/README.md), [IFJ research limits](../../archive/round2/research/ifj_deep_research_20261107/REPORT.cs.md) |
| Economic baseline | [regime_ifj_joint6.py](../r2-20261107-211600z-regime-switch/final/regime_ifj_joint6.py), recorded SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`; existing full 100-minute public replay 495302.83 and WF 182304; fresh identical-protocol baseline required before any candidate comparison |
| Experimental / promoted code | `strategy.py` on the experiment branch after registration / none |

## Prior access and the observed score

Before registration, the user reported a rival at approximately 800k. An authenticated read of `GET /api/rounds/a717d948-0703-4a36-b0ce-c6c6b1660da6/leaderboard` at about 23:47 UTC showed 59 teams and identified the likely reference unambiguously:

| Public team | PnL at 6000 s | PnL at 12000 s | 25-second curve points |
| --- | ---: | ---: | ---: |
| Delfini | 811307.09 | 1875116.37 | 481 |
| Olexa namichej | 472182.00 | 1176398.49 | 481 |

Delfini therefore led by 339125.09 at 6000 s and 698717.88 at 12000 s. The second-place team at 12000 s was Codehorses with 1302830.98. These are public leaderboard observations, not raw competitor orders, fills, inventory or source. Competitor code, exact fills and private/evaluator internals are unavailable. No claim below may turn curve similarity into a fact about their implementation.

The Arena submission deadline had passed when this experiment was registered. This is research for mechanism understanding and later use, not submission authorization.

## 1. Hypothesis

**If the public leader-minus-baseline curve is aligned with a verified public event tape, then its concentration around directional moves, jumps and ordinary intervals can select a falsifiable causal improvement over joint6; no specific Delfini mechanism will be asserted unless a public observation identifies it.**

- Prediction target and horizon: first descriptive 25-second PnL differences and their relation to public market price/liquidity variation; any later predictive label, horizon and causal fit must be specified separately before fitting.
- Main comparison: Delfini versus the public Olexa namichej curve and the frozen joint6 economic baseline.
- Data already seen: all canonical Round 2 100-minute data were previously exposed, including the old validation/test partitions; the public leaderboard summary above was seen before registration. No untouched holdout is claimed.
- New input to verify before analysis: the organizer's authenticated `publicBacktestFileUrl` for the current 200-minute public Round 2 backtest. Do not persist the signed URL or token. Download losslessly outside the canonical runner archives, compute SHA-256, row/event counts, field ranges, timestamp ordering and duplicates, and join its first 100 minutes to canonical `88ff641e…` by exact event identity. Verify any newly identified public data folders independently before using them. Never overwrite or relabel the locked canonical tape.
- Raw public leaderboard fields will be frozen under this experiment's `evidence/`, separate from canonical runner results. Derived scouting metrics will not be added to canonical runner archives.
- Protocol for later strategy measurement: the unchanged default five expanding folds, initial train fraction 0.375, wholly inside canonical Round 2 train `[67,3600000000)` µs. Accounts reset, market history is reconstructed from each prefix, pending actions drain, and source/data/settings are matched. Validation/test do not authorize a tuning loop.
- Candidate promotion gate: fresh joint6 baseline on identical conditions; at least +2% aggregate net PnL, at least 4/5 paired fold wins, penalty no greater than baseline +250, maximum sampled drawdown no greater than 1.10× baseline, official latency/matching/risk rules and bounded runtime. A continuous unpenalized efficacy score is not an objective.
- Falsification: if the tape identity is rejected, if the curves cannot be aligned reliably, or if a proposed signal fails causal and economic controls, archive that mechanism rather than inventing a rival story or increasing the search until something wins.

## 2. Proposed method — not yet verified

1. Freeze only the public leaderboard payload and public metadata, excluding credentials and signed URLs. Record retrieval time, endpoint, round ID and a content hash.
2. Independently verify the organizer public 200-minute CSV: exact schema, row order, timestamp conversion and identity; document whether it extends, differs from or duplicates the canonical first 100 minutes. Reject a mismatched input for curve attribution.
3. Decompose the 25-second public curves into level, increment, jump/carry and ordinary intervals. Compare leader and baseline on the same complete 481-point set, not only large intervals or all-team-to-universe regressions that competitors no longer identify.
4. Align public price-path and visible LOB summaries to those same intervals. Distinguish direct public observations (curve increments, tape events and derived market states) from inference about latent inventory. In particular, PnL changes may include cash, executable markout and penalty; without fills, a price/PnL correlation does not identify inventory, order type or trading intensity.
5. Explicitly test availability of the market data per public sample interval and whether apparent clusters can be artifacts of boundary misalignment. Compare visible first/last event windows and inspect large discrepancies individually.
6. Translate only supported observations into one causal policy hypothesis at a time. A candidate must use only information available at decision time, reserve pending and same-side resting quantities, handle cancels/rejections/partial fills, respect ±100 penalty-free inventory and the 1000 potential-position hard limit, and account for FIFO and 5 ms activation.
7. Keep ablations for participation/sizing, directional forecasting and execution separate. An aggregate PnL/lot improvement alone is not mechanism discovery; retain fill attribution and a no-action or matched control where relevant.

## 3. Results after running

### Verified inputs and accounting

- The organizer `publicBacktestFileUrl` returned exactly the canonical 100-minute public tape: **78,512,311 bytes, SHA-256 `88ff641e…`, 2,193,064 events**. It is not a new 200-minute extension. Header/range/order/identity checks passed; there are no decreasing timestamps, invalid rows or duplicate insert order IDs. [Verification](evidence/download-verification-v3.json).
- The leaderboard uses **PRIVATE** evaluation `691bf87c-7735-4a5e-9404-b1f319517c08`, linked by `sourceEvaluationId` to joint6's public evaluation. It has exactly joint6's SHA-256 and its PnL reproduces the public Olexa namichej series at **all 481 points with maximum absolute error 0.0**. [Raw private-evaluation receipt](evidence/evaluation-691bf87c/evaluation.safe.json), [archive receipt](evidence/evaluation-691bf87c/archive-verification.json).
- [Corrected private verification](evidence/evaluation-691bf87c/private-chain-verification-v3.json) uses `absolute_time_us = 5369 + elapsed_s * 1e6`, exact first/last timestamps and first-grid inclusion. It validates 4,478,069 book deltas, 4,161,451 ordered events and 409,687 trades. Independent trade accounting exactly recovers final inventory **−100**, cash **2163917**, traded volume **2341238** and **22672** distinct filled order IDs. Execution settings are 5 ms, ±100 free inventory, potential 1000, breach 10000/s.
- Market-owner depth includes liquidity consumed by this run. It is the realized own-policy private book, not an unperturbed competitor book. Delfini's fills, inventory, order IDs and code remain unavailable.
- A separate frozen public joint6 observation reproduced **495302.83** exactly: 11736 fills, 1196210 lots and 21051 private fill matches, each with parent/observer inventory reconciliation. [Replay receipt](evidence/replay-verification.json).
- Five boundary tests pass in `test_pipeline.py`: integer microseconds, valid Cancel blanks/invalid payload rejection, first-event origin, next-grid trade attribution and no cross-window trade leakage.

### High-confidence observations about the curve

These are facts about Delfini's public curve on the same PRIVATE evaluation chain, tied to the same-policy joint6 record, not assumptions about its hidden implementation.

- Net leader-minus-joint6 gap: **339125.09 at 6000 s** and **698717.88 at 12000 s**. Of the 480 intervals, **394 have positive gap increments**. Positive and negative gap increments sum to **781350.28 / −82632.40**. The five largest positive intervals contribute 37.2% of positive increments, so the result is broad rather than a single lucky print.
- Full-sample Delfini PnL increment against realized private midpoint change has slope **−87.76**, \(R^2=0.0874\); joint6 has slope **+1.27**, \(R^2=0.00015\). The gap slope is **−89.02**, \(R^2=0.1098\).
- The relation is regime-dependent. In the first half the gap slope is **−200.08**, \(R^2=0.3322\); in the second half it is **+0.59**, \(R^2≈0.00001\). Delfini's own slopes are −178.87 / −13.87. A fixed persistent hidden short across all regimes is therefore not supported.
- Two large fast down-moves have similar amplification. At 2925 s, midpoint changes −187 ticks, Delfini gains 148463.41 and joint6 gains 17698.00: gap 130765.41, a descriptive ratio of **699 lots per tick**. At 8600 s, midpoint changes −92 ticks, Delfini gains 77136.40 and joint6 gains 10432.00: gap 66704.40, ratio **725**. These are at least two independent signed-move observations, not environmental price-level clusters. They make short/fade and short-lived over-band exposure plausible, not proven.
- Not every large positive-gap interval is down: 11725 s has +189.5-tick midpoint change and +24898 gap, and 9550 s has +103-tick change and +24686 gap. A deterministic always-short rule cannot explain all outcomes.
- Joint6 traded in 479/479 valid intervals; there are only zero no-own-fill intervals usable for a clean passive price-response control. Its known inventory exposure alone has \(R^2=0.0045\), warning against converting price/PnL slopes into competitor inventory. The elementary multi-factor public associations and all complete blocks are retained in [private-curve-analysis-v2](evidence/private-curve-analysis-v2.json), [block attribution](evidence/private-block-gap-v2.csv), and [signed episodes](evidence/private-top-gap-episodes-v2.csv).

### Supported hypotheses and candidate gate

1. **Persistent directional capacity:** the early fade slope admits an enlarged directional band as a candidate explanation. Before any economic run, the isolated test is exactly joint6 except `MAX_POS = 200`; everything else—including model literals, forecast, IOC gates, execution and risk settings—is unchanged. This is a band-capacity test, not a claim that Delfini uses `MAX_POS=200`.
2. **Short-lived fast-move extension:** the two 699×/725× observations motivate a separately preregistered jump-confirmed extension later. The penalty outside ±100 can be rational for a brief large move, but only after sizing, fills and unwind cost are measured. No such variant is implemented yet.
3. Existing evidence explicitly warns against naive escalation: prior fixed over-band jump orders and general `CAP_EXTRA` variants underperformed, with large penalties ([stage 9](../r2-20261107-205200z-insert-fair-jump-mm/results/stage9.jsonl)). This experiment does not rerun that K/gap/quantity grid.

Economic promotion remains gated on a fresh identical-protocol joint6 baseline: **≥2% aggregate net PnL, ≥4/5 paired fold wins, penalty ≤ baseline +250, maximum sampled drawdown ≤1.10× baseline**, official execution/risk rules and bounded runtime. Default five expanding folds and initial fraction 0.375 on canonical Round 2 train only. Full/private tapes are scouting evidence, not an unseen holdout or tuning authorization.

### Economic attempt 1 — persistent capacity, completed

| Run | Policy change | PnL | Penalty | Max sampled drawdown | Decision |
| --- | --- | ---: | ---: | ---: | --- |
| Baseline [`c2d6b2df1034`](../runs/20261108T023601454964Z-c2d6b2df1034/outcome.json) | exact joint6 | 182303.64 | 331.36 | 3512.00 | control reproduced inherited value exactly |
| Candidate [`f1ef18d641e5`](../runs/20261108T023623431510Z-f1ef18d641e5/outcome.json) | only `MAX_POS=200` | **−13058066.65** | **13341807.65** | 2833870.49 | **reject persistent over-band capacity** |

The delta is −13240370.29 and all five folds lose. Penalty exceeds net loss by 283740.99. This is raw cost-model proof that larger directional amplitude is not automatically an improvement. No private or newer-round submission is authorized.

### Economic attempt 2 — preregistered 50 ms side-selectivity AB before measurement

The remaining test is constrained to one rare-event family rather than another parameter grid. Both variants use joint6 unchanged except `IMPJ_K=4`, `IMPJ_MAXD=300`, `IMPJ_QTY=100`, `IMPJ_HOLD_US=50_000`, `IMPJ_SLIP=3`, plus one new boolean:

- C002 `jump_bidirectional.py`: `IMPJ_SHORT_ONLY=0`, allowing +100 extra lots on either confirmed jump side.
- C003 `jump_short.py`: identical except `IMPJ_SHORT_ONLY=1`; long confirmed jumps revert to baseline size while sell/short jumps keep the +100 extension.

C002 is the execution-control needed to separate the side filter from size. The existing unwind, same-side reservation and 950-lot room calculation remain unchanged, below the official hard potential limit 1000. Seven focused tests verify Cancel handling, grids, no cross-window leakage, 100-lot extension, sell-only behavior, IOC type/price and the 50 ms expiry. **Exactly these two variants plus the already measured shared control ran; no additional K/gap/quantity search was allowed regardless of result.** Promotion gates were unchanged.

### Economic attempt 2 — completed formal comparisons

| Run / fold deltas | Aggregate PnL | Δ vs joint6 | Penalty | Max sampled DD | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| Exact joint6 [`c2d6b2df1034`](../runs/20261108T023601454964Z-c2d6b2df1034/outcome.json) | 182303.64 | 0 | 331.36 | 3512 | retain control |
| C002 bidirectional [`6334e94a9554`](../runs/20261108T024548543359Z-6334e94a9554/outcome.json) | 171500.48 | −10803.16 | 5784.52 | 3512 | **archive** |
| C003 sell-only [`b35c1c5a56a7`](../runs/20261108T024554388207Z-b35c1c5a56a7/outcome.json) | 172729.70 | −9573.94 | 3627.30 | 3512 | **archive** |

Against exact joint6, both have only fold 4 positive (+88); folds 1/2/3/5 lose. C003 minus C002 is **+1229.22 PnL and −2157.22 penalty** (C002→C003 deltas −927.79 / +2157.01 / 0 / 0 / 0). Thus the side filter works modestly within its family but does not recover the extension cost elsewhere and does not beat doing nothing. This closes both capacity mechanisms; the original joint6 remains the measured best.

**Next distinct experiment if authorized later:** value an individual fast decision by continuing the entire existing policy from an identical checkpoint, including fills, inventory, future orders and executable markout. Do not continue any size-threshold grid in this experiment.

### Rejected alignments and failed diagnostics

The initial public-tape leader-curve association was wrong and is quarantined: the downloaded public tape differs from the private evaluator chain. Public `A@10001` at 67µs is not private `B@9999` at 5369µs. Do not use `curve-analysis.json`, `block-gap.csv`, `top-gap-episodes.csv`, `market-25s.csv`, `private-grid-25s-v2.csv`, `private-chain-verification-v2.json`, `private-curve-analysis.json`, or the 50ms files before their latest version for mechanism conclusions. The explicit rejection record is [alignment-rejection.json](evidence/alignment-rejection.json).

Additional failed implementation attempts are retained honestly: an early verifier wrongly populated integer fields on Cancel rows; the first exclusive-end check was off by 1µs; the initial private grid omitted the 5369µs elapsed origin; the initial trade binning credited the preceding grid and caused lookahead; and two 50ms viewers had disjoint-window or one-interval indexing errors. The next-grid correction regenerates flow/inventory derivatives rather than silently editing old conclusions.

### Decision

`archive`. Both preregistered capacity mechanisms failed on identical walk-forward data. Keep joint6 as the measured control. No promoted model, active-registry change, new submission or claim of private performance. Prior public/private evidence remains fully exposed; no holdout label is used.

### Progress

| UTC / attempt | Member / model / effort | Work | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T23:47Z / public scouting before registration | LufyCZ / `kimi` / `xhigh` | Read the authenticated public Round 2 leaderboard and summarized all 59 teams | Delfini identified: 811307.09 at 6000 s and 1875116.37 at 12000 s; competitor implementation not identified |
| 2026-11-07T23:56Z / registration | LufyCZ / `kimi` / `xhigh` | Freeze hypothesis, source baseline, verification and promotion gates | Registered before new tape or strategy measurement |
| 2026-11-08T00:13Z / public input | LufyCZ / `kimi` / `xhigh` | Download and independently verify organizer input | Exact canonical hash/row/order identity; no 200-minute extension |
| 2026-11-08T00:43Z / evaluation identity | LufyCZ / `kimi` / `xhigh` | Fetch own public/private evaluations; reject wrong chain alignment | PRIVATE joint6 archive found and CRC verified; public-tape associations quarantined |
| 2026-11-08T01:10Z / replay and private accounting | LufyCZ / `kimi` / `xhigh` | Native public joint6 observation; private book/trade/event reconstruction | Exact frozen PnL and final accounts; all 481 public points match; private origin/trade-bin fixes required |
| 2026-11-08T01:16Z / mechanism checkpoint | LufyCZ / `kimi` / `xhigh` | Corrected private curve/episode analysis and five boundary tests | Regime-dependent fade plus two fast-move amplifications; isolated MAX_POS 200 candidate selected before economic measurement |
| 2026-11-08T02:36Z / persistent capacity | LufyCZ / `kimi` / `xhigh` | Fresh joint6 control and MAX_POS 200 on identical five folds | Control 182303.64; candidate −13058066.65 with 13341807.65 penalty; reject persistent capacity |
| 2026-11-08T02:48Z / short-lived jump AB | LufyCZ / `kimi` / `xhigh` | Preregistered 50 ms bidirectional and sell-only extension, seven boundary tests and formal comparisons | 171500.48 / 172729.70 versus joint6 182303.64; sell-only helps +1229.22 within family but both archive |
