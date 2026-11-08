# r2-20261107-235600z-delfini-scouting — Public leader mechanism scouting

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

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

**Not run beyond the disclosed leaderboard read and repository/native-environment checks.** No new tape analysis, feature fit, candidate backtest or submission has occurred under this experiment.

### Environment and known baselines

- Current canonical data manifest: [88ff641e…](../datasets/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.json).
- Native backend check in the starting checkout: `simulator._engine_native`.
- `experiment.py doctor` found the active Python/native/data requirements available, but reported one unrelated historical `dd4e00…` snapshot cache missing; current `88ff641e…` is present.
- Existing joint6 values are inherited evidence, not a fresh paired baseline.
- Current full public tape verification: not run.
- Current curve attribution: not run.
- Candidate WF / full / private results: not run.

### Decision

`pending`. No model promotion, active-registry change, submission or private-performance claim.

### Progress

| UTC / attempt | Member / model / effort | Work | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T23:47Z / public scouting before registration | LufyCZ / `kimi` / `xhigh` | Read the authenticated public Round 2 leaderboard and summarized all 59 teams | Delfini identified: 811307.09 at 6000 s and 1875116.37 at 12000 s; competitor implementation not identified |
| 2026-11-07T23:56Z / registration | LufyCZ / `kimi` / `xhigh` | Freeze hypothesis, source baseline, verification and promotion gates | Registered before new tape or strategy measurement |
