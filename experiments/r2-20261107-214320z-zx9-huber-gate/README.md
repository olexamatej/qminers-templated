# Zx9 — Huber loss for the existing expert gate

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T214801188887Z-8d35ecf89f87](../runs/20261107T214801188887Z-8d35ecf89f87/outcome.json) | r2-20261107-214320z-zx9-huber-gate-Zx9-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T214823527011Z-22cae78ab5ed](../runs/20261107T214823527011Z-22cae78ab5ed/outcome.json) | r2-20261107-214320z-zx9-huber-gate-Zx9-huber | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 14301.2 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2860.25 | 381.366 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16330.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-214320z-zx9-huber-gate / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-214320z-zx9-huber-gate |
| Parent | Original frozen HB8; [Zx8](../r2-20261107-212912z-zx8-winsor-target/README.md) failed fixed-control risk gates |
| Baseline | HB8 e1cfb6f5…c257, fixed artifact available67us; fresh same-evaluator remote control |

## 1. Hypothesis

Cap tail-error influence in the relative expert-loss comparison, preserving every other gate and policy parameter. Huber delta1.5 uses twice the conventional Huber loss so inlier squared errors retain their original scale: e² for abs(e)<=1.5, otherwise3*abs(e)-2.25. This scalar normalization is explicit; no delta/deadband/time sweep. Off flag uses exactly the original squared operation. Do not change skill calibration or reported raw forecast squared errors.

Primary criterion: total PnL>=+1%, >=4/5 positive paired deltas, no greater penalty/worse worst fold; >5% drawdown deterioration is risk tradeoff. Mechanism: no increase in summed discrete gate-region transitions, lower pooled sampled tail final-prediction MSE, and higher volume-weighted net IOC1s markout. Require>=100 matured abs(pred)>=.9 samples per compared fold and>=20 matured IOC matches/>=1000 lots per batch, otherwise inconclusive. These events are overlapping development observations, not independent significance evidence. Budget two complete remote five-fold batches and two frozen first-score-window off/on forecast-observer parity replays. No sweep or inherited rejected fits.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4, train[67,3600000000)us, expanding5/.375, fixed model availability67us, embargo0, no offline fit. Accounts/online features/losses reset; FIFO reconstructed without prior callbacks. T1 not evaluated; public data explored; no validation/test/submission.

## 2. What works and how

Proposed standalone flag EXPERT_HUBER. Only the two expert EWMA innovation loss terms change. Matured label convention, EXPERT_TAU120, deadband.05, temperature.02, warmup60s, sampling100ms and skill settings remain original. IOC/passive execution and weights untouched. Disabled flag must reproduce original predictions/state, including tail cases; maturation strictly after endpoints includes same-timestamp rows.

Forecast observer adds sampled squared and Huber2 losses for selected prediction, calibrated U blend and R expert, both all-label and abs(finalpred)>=.9 tail subsets. These are sampled diagnostics, not the gate's exact 100ms EWMA. Explicit source/schema and counts; same raw targets, EOF excluded. Existing execution observer supplies net IOC fill markout. Fresh control plus frozen full logs verify added telemetry neutrality.

## 3. Actual results

**Archive: useful localized mechanism, insufficient paired-fold consistency for promotion.** Next independent parent stays original HB8 unless all gates pass.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:43:21.192517+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |

### Complete remote evidence

[Both five-fold runs](remote-runs.json), [comparison](compare.json), [frozen full order/trade parity](log-parity.json), [remote provenance](remote-provenance.json). Two complete batches plus two registered first-window observer diagnostics, no failure/retry/sweep. Current original HB8 result.json and pnl.csv match the preceding Zx8 fixed control in every fold, and full observer off/on order/trade logs match. The prior run is a neutrality check, not reused as an incompatible comparison.

| Fold | Original PnL | Huber PnL | Delta | Region transitions original/Huber | Tail samples original/Huber | Tail selected MSE original/Huber |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 11353.00 | 16330.00 | +4977.00 | 10/6 | 514/583 | 31.5296/28.9895 |
| 2 | -25763.00 | -25763.00 | +0.00 | 0/0 | 739/739 | 44.6961/44.6961 |
| 3 | -8962.77 | -8962.77 | +0.00 | 0/0 | 646/646 | 23.3812/23.3812 |
| 4 | 11867.00 | 11867.00 | +0.00 | 0/0 | 439/439 | 11.5148/11.5148 |
| 5 | 20830.00 | 20830.00 | +0.00 | 0/0 | 461/461 | 7.2759/7.2759 |

PnL improves +4977 to14301.23, entirely in fold1. Remaining4 folds are identical. Aggregate penalty437.77, worst fold-25763 and max sampled fold drawdown41813 are unchanged. Gate transitions fall10->6, all in fold1.

| Model | Pooled sampled tail MSE | Tail count | Matured IOC lots/matches | Net IOC1s markout |
| --- | ---: | ---: | ---: | ---: |
| hb8 | 25.991438 | 2799 | 18003/306 | 0.935122 |
| huber | 25.608332 | 2868 | 18153/310 | 0.939790 |

Mechanism gates have support on these data, with adequate sample counts. Tail subsets differ because prediction membership changes, so these pooled tail losses are conditional diagnostics, not a paired fixed-population causal estimate. Only1/5 positive trading deltas fails the locked4/5 criterion; archive without promotion. Preserve EXPERT_HUBER as a useful localized alternative. Original HB8 remains the parent for independent Zx10 passive-shift saturation; no automatic composition of rejected mechanisms.

Tests: native/reference gate3 each, forecast observer5, merged evaluator22, merged Yx model4/policy6 all pass. New sidecars distinguish raw squared and normalized Huber losses from the actual online EWMA and include missing/EOF handling. No private-profit/generalization claim; T1 not evaluated, no active changes or submission.

Batch wall times: hb8=20.62s, huber=20.74s.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:51:13.556431+00:00 | LufyCZ / gpt-6-astra / xhigh | Two remote batches + frozen full-log parity | Archive localized gain,4/5 criterion unmet |
