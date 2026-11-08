# r3-20261108-001100z-top-three — Round 2 leaders on Round 3 train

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
| Round / branch | 3 / `experiments/r3-20261108-001100z-top-three` |
| Member / exact AI model / reasoning effort | LufyCZ / gpt-6.1-sol / high |
| Registered | 2026-11-08 UTC, before strategy measurement |
| Parent reports | [regime IFJ](../r2-20261107-211600z-regime-switch/README.md), [full-tape ranking](../r2-20261107-222600z-leaderboard-top100/README.md) |
| Baseline | frozen `regime-ifj-joint6`, SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780` |
| Source identities / selection | [selection.json](selection.json) |

## 1. Hypothesis

The three leading distinct frozen Round 2 full-tape strategies retain positive net PnL on Round 3 train. User explicitly chose full-tape PnL as the selection metric. Select joint6 (495302.83), filltox (494288.05), joint5 (493117.83) from retained candidates; exclude oracle/hindsight and unretained grid points. No Round 3 outcomes informed selection.

Fixed screening budget: exactly three sources, one five-fold evaluation each, no parameter tuning or refitting. Per-model transfer criterion: aggregate net PnL > 0, at least 3/5 positive folds, total penalty <= 1000, maximum sampled fold drawdown <= 10000, completion within 900 seconds. Rank every completed model by aggregate net PnL even if it fails the criterion. No automatic promotion.

Dataset [1021586b…](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json): only locked Round 3 train [1095,3600000000) us. Five expanding schedule windows, initial fraction 0.375, extra embargo 0. Fixed existing weights, available before R3 tape start (`--fit fixed --model-available-us 1`); no new coefficient OOS or prefix-fit claim. Historical R2 weight provenance limitations remain. Validation/test remain closed. This session inspected integrity metadata and prior reports only before registration.

## 2. What works and how

Mechanisms are carried-over hypotheses pending measurement on this round. IFJ predicts 0.5s mid changes from order insert prices, flow, imbalance and recent movement; it skews/pulls passive quotes and sends IOC takes with volatility-dependent thresholds. Joint5/joint6 add a gated historical HB25 forecast trigger and wild-volatility state; joint6 lowers PULL_TH from 0.6 to 0.5. Filltox retains its exact post-fill toxicity policy. All constants and weights remain byte-identical to their retained sources.

Each scored fold reconstructs market book/FIFO from the original prefix without strategy callbacks, then starts a fresh flat account, strategy features, online calibration and orders. Preserve standard EOF pending-action drain. No fit/scaler/feature selection is performed, so no new label training intervals exist. Standard native settings: public depth 20 ticks, latency 5ms, penalty-free inventory ±100, potential limit 1000, penalty 10000/second, no fees. Seed 0, no constructor overrides. Preserve all runner source/request/fit/outcome/PnL records; no full fill logs or new forecast diagnostics.

This is a transfer comparison, not a mechanism ablation. Differences may reflect the entire execution policy. Round 2 selection used already-explored public data; Round 3 train is development evidence. Fold sums are five reset accounts, not continuous full-tape PnL or private competition results.

## 3. Results after running

Not run. Decision pending; preserve all outcomes and archive this comparison without active-strategy promotion or organizer submission.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 / registration | LufyCZ / gpt-6.1-sol / high | User-selected three frozen R2 full-tape leaders; lock train-only protocol and budget | not run |
