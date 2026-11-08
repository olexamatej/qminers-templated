# r3-20261108-001100z-top-three — Round 2 leaders on Round 3 train

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T001041033288Z-47baf789107a](../runs/20261108T001041033288Z-47baf789107a/outcome.json) | r3-top-three-ifj-filltox | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 160363 | 7197 | 452.28 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 32072.5 | 4276.34 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12202.72; F2: 36052.0; F3: 61893.0; F4: 17435.0; F5: 32780.0 |
| [20261108T001041080566Z-d788842a8ded](../runs/20261108T001041080566Z-d788842a8ded/outcome.json) | r3-top-three-regime-ifj-joint5 | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 163952 | 6785 | 550 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 32790.4 | 4372.05 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13559.0; F2: 31893.0; F3: 62366.0; F4: 18843.0; F5: 37291.0 |
| [20261108T001041609363Z-408918c3879a](../runs/20261108T001041609363Z-408918c3879a/outcome.json) | r3-top-three-regime-ifj-joint6 | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Round / branch | 3 / `experiments/r3-20261108-001100z-top-three` |
| Member / exact AI model / reasoning effort | LufyCZ / gpt-6.1-sol / high |
| Registered | 2026-11-08 UTC, before strategy measurement |
| Parent reports | [regime IFJ](../r2-20261107-211600z-regime-switch/README.md), [full-tape ranking](../../archive/round2/experiments/r2-20261107-222600z-leaderboard-top100/README.md) |
| Baseline | frozen `regime-ifj-joint6`, SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780` |
| Source identities / selection | [selection.json](selection.json) |

## 1. Hypothesis

The three leading distinct frozen Round 2 full-tape strategies retain positive net PnL on Round 3 train. User explicitly chose full-tape PnL as the selection metric. Select joint6 (495302.83), filltox (494288.05), joint5 (493117.83) from retained candidates; exclude oracle/hindsight and unretained grid points. No Round 3 outcomes informed selection.

Fixed screening budget: exactly three sources, one five-fold evaluation each, no parameter tuning or refitting. Per-model transfer criterion: aggregate net PnL > 0, at least 3/5 positive folds, total penalty <= 1000, maximum sampled fold drawdown <= 10000, completion within 900 seconds. Rank every completed model by aggregate net PnL even if it fails the criterion. No automatic promotion.

Dataset [1021586b…](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json): only locked Round 3 train [1095,3600000000) us. Five expanding schedule windows, initial fraction 0.375, extra embargo 0. Fixed existing weights, available before R3 tape start (`--fit fixed --model-available-us 1`); no new coefficient OOS or prefix-fit claim. Historical R2 weight provenance limitations remain. Validation/test remain closed. This session inspected integrity metadata and prior reports only before registration.

## 2. What works and how

Mechanisms are carried-over hypotheses pending measurement on this round. IFJ predicts 0.5s mid changes from order insert prices, flow, imbalance and recent movement; it skews/pulls passive quotes and sends IOC takes with volatility-dependent thresholds. Joint5/joint6 add a gated historical HB25 forecast trigger and wild-volatility state; joint6 lowers PULL_TH from 0.6 to 0.5. Filltox retains its exact post-fill toxicity policy. All constants and weights remain byte-identical to their retained sources.

Each scored fold reconstructs market book/FIFO from the original prefix without strategy callbacks, then starts a fresh flat account, strategy features, online calibration and orders. Preserve standard EOF pending-action drain. No offline fit/scaler/feature selection is performed. The frozen filltox policy retains causal within-fold online RLS from matured 200ms passive-fill markouts (500-label warm-up, forgetting 0.999, ridge 1); its online weights/state reset each fold. No new offline label training intervals exist. Standard native settings: public depth 20 ticks, latency 5ms, penalty-free inventory ±100, potential limit 1000, penalty 10000/second, no fees. Seed 0, no constructor overrides. Preserve all runner source/request/fit/outcome/PnL records; no full fill logs or new forecast diagnostics.

This is a transfer comparison, not a mechanism ablation. Differences may reflect the entire execution policy. Round 2 selection used already-explored public data; Round 3 train is development evidence. Fold sums are five reset accounts, not continuous full-tape PnL or private competition results.

## 3. Results after running

Completed 2026-11-08 00:11 UTC: **3/3 models and 15/15 native folds successful**. All 15 folds have positive net PnL; all three models pass the preregistered transfer/risk screen. [Paired runner comparison](comparison.json), [readable comparison](comparison.txt), [compact results](results.json), [integrity checks](verification.json).

| Rank | Model / outcome | Net PnL (sum of 5 accounts) | Penalty | Max sampled fold drawdown | Fills / lots | Runtime s |
| ---: | --- | ---: | ---: | ---: | --- | ---: |
| 1 | [regime-ifj-joint6](../runs/20261108T001041609363Z-408918c3879a/outcome.json) | 165590.00 | 500.00 | 6598 | 3873 / 431012 | 34.79 |
| 2 | [regime-ifj-joint5](../runs/20261108T001041080566Z-d788842a8ded/outcome.json) | 163952.00 | 550.00 | 6785 | 4215 / 459086 | 35.33 |
| 3 | [ifj-filltox](../runs/20261108T001041033288Z-47baf789107a/outcome.json) | 160362.72 | 452.28 | 7197 | 3811 / 441376 | 30.94 |

Joint6 leads joint5 by 1638 (1.00%) and filltox by 5227.28 (3.26%). Joint6 beats joint5 in 2/5 paired folds, so aggregate rank does not show uniform fold dominance. Joint6 has lower sampled drawdown than either alternative; filltox has the lowest total penalty. All models have q95 absolute inventory 100 in every fold; per-fold closing positions are retained in results.json. Risk and runtime limits passed, but no statistical significance or private-data performance is established.

The scored interval is approximately [1350,3600) s, 37.5 minutes total, with five fresh accounts. Native backends, identical evaluation plans/settings, exact frozen source identities and all 15 curve hashes verified; `experiment.py compare` accepted both paired comparisons. Original runner request/source/outcome/fit/metadata/curves are retained under the linked run directories.

**Decision: archive comparison evidence.** The carried-over policies pass this development transfer screen, with joint6 the highest aggregate scorer. No active-strategy promotion, parameter changes, offline refit, validation/test opening, full-tape R3 replay, or organizer submission.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 / registration | LufyCZ / gpt-6.1-sol / high | User-selected three frozen R2 full-tape leaders; lock train-only protocol and budget | not run |

| 2026-11-08 00:11 UTC / three-model transfer screen | LufyCZ / gpt-6.1-sol / high | Frozen sources; five native train-only folds each; paired comparison and source/curve checks | 15/15 folds profitable; joint6 165590, joint5 163952, filltox 160362.72; all registered criteria pass; archive |

## Follow-up diagnostic protocol — 2026-11-08 00:14 UTC

User requested an explanation of the Round 3 decline. Before new diagnostic measurements: compare the exact three frozen sources' existing R2/R3 five-fold results, distinguish 100-minute continuous R2 headlines from 37.5-minute reset-account sums, and split gross PnL changes into turnover and gross PnL per lot. Existing Round 2 runner JSONL responses are historical evidence, not assumed to be complete local worker archives.

Fixed diagnostic budget: one observation-only replay of joint6 on each of the five original R3 windows and, if needed for attribution, the corresponding five historical R2 windows, using the unchanged frozen joint6 source, exact standard settings and native engine. No strategy ablations, parameter search or fit. Require parity with saved fold PnL/penalties/fills/lots before using diagnostics; record any mismatch. R2 is historical reproduction solely for this requested cross-round explanation, not new R2 research. Keep per-fill events, market-only best prices, strategy gate/prediction/inventory state and compact summaries. Attribute mid-marked PnL into mark-at-fill edge plus inventory carry; reconcile to simulator net PnL using penalty and terminal sweep-vs-mid valuation. Do not call mark-at-fill spread capture realized profit or treat markouts as additive PnL.

Use the existing quant profiler on train prefixes only for R3 and historical R2 comparison, identical [0,3600) scope; inspect manifests before interpretation. Market-only profiles are descriptive. Compare matched [1350,3600) seconds separately. Measure realized price movement, spread/depth, activity and trading volume; diagnose concentration by fold. If available, assess frozen IFJ forecast against subsequent 0.5s market-mid changes strictly inside train. Preserve timestamp/label conventions and distinguish this from executable PnL. No validation/test inspection, tuning, promotion or submission. Member/model/effort: LufyCZ / gpt-6.1-sol / high.


### Follow-up diagnostic outcome — 2026-11-08

[Why Round 3 looks worse](CROSS_ROUND.md): the comparable decline is 9–10%, rather than the apparent 66% obtained by comparing a 100-minute continuous R2 replay with 37.5 minutes of reset-account R3 folds. Ten frozen joint6 diagnostic folds reproduce all saved outcomes exactly. The volatility gate is active 13.1% → 29.8% of scored time, passive lots fall 41% and forecast-take lots rise 136%; both major fill streams have worse subsequent markouts. Sampled IFJ forecast correlation does not collapse (0.186 → 0.329). Market traffic rises, matched market volume is stable, touch depth is thinner, deeper visible liquidity is larger and one-second moves are bigger. These are observations and mechanism clues, not a demonstrated gate/forecast modification. No tuning or holdout access.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 / cross-round diagnosis | LufyCZ / gpt-6.1-sol / high | Ten parity-checked joint6 fold reproductions, two train-only descriptive profiles, exact accounting and fill markouts | R3 joint6 −9.17%; changed execution mix and weaker fill outcomes; preserve reference, no promotion |


## Arena submission — user authorized 2026-11-08

On the explicit request “run a submission with joint6”, the exact frozen [regime-ifj-joint6.py](regime-ifj-joint6.py), SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`, 37832 bytes, was uploaded through the existing `submit_strategy.submit_strategy` workflow. Static checks confirmed the expected single no-argument strategy class, allowed imports and file-size limit. No refit or policy change.

Authenticated preflight at 2026-11-08 00:31 UTC confirmed Round 3 `458cc469-053e-44de-92cc-a78d15c5f6cb`, submissions open, 0/15 slots used, and no evaluation in progress. The live 15-slot limit differs from the supplied 10-slot briefing; the discrepancy and original statement are retained in CORE_KNOWLEDGE.md. The bearer token stayed local and is absent from saved evidence.

The Arena accepted evaluation **[001f2109-ca8f-43f1-9699-8e9cc1be5bbd](https://arena.qminers.com/dashboard/submissions/001f2109-ca8f-43f1-9699-8e9cc1be5bbd)** at 00:32:32 UTC. [Authorization and source identity](submissions/20261108-joint6/request.json), [preflight](submissions/20261108-joint6/before.json), [receipt](submissions/20261108-joint6/receipt.json), [latest status](submissions/20261108-joint6/latest-status.json). No duplicate submission or local holdout opening. Attribution: LufyCZ / gpt-6.1-sol / high.


### Submission outcome — verified 2026-11-08 00:36:33 UTC

Evaluation **001f2109-ca8f-43f1-9699-8e9cc1be5bbd** completed successfully. **Arena PUBLIC score: 862805.55**, 21498 filled order IDs, 2393357 traded lots, final inventory +79, breach penalty 2500.45; simulation duration 184083 ms. This is the organizer public evaluation, separate from the five reset-account local train folds; no private-performance claim.

The authenticated status reports **isFinal=true**, **1/15 Round 3 submissions used**, and **hasSubmissionInProgress=false**. The server selected joint6 automatically; no manual final-selection mutation was needed. [Completed response](submissions/20261108-joint6/completed.json), [summary](submissions/20261108-joint6/summary.json). The exact uploaded source hash remains unchanged.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 00:32–00:36 / authorized Arena submission | LufyCZ / gpt-6.1-sol / high | Upload frozen joint6 once; monitor existing evaluation and verify default final selection | COMPLETED; PUBLIC 862805.55; selected final; 1/15 slots; no evaluation running |
