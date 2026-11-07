# Zx10 — saturate passive forecast shift only

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T220342490068Z-46f95a304c62](../runs/20261107T220342490068Z-46f95a304c62/outcome.json) | r2-20261107-215627z-zx10-passive-saturation-Zx10-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T220401943874Z-99cc4fd51a20](../runs/20261107T220401943874Z-99cc4fd51a20/outcome.json) | r2-20261107-215627z-zx10-passive-saturation-Zx10-saturation | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -3248.28 | 45121 | 806.28 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -649.656 | -86.6208 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 4374.49; F2: -29155.0; F3: -10341.77; F4: 11350.0; F5: 20524.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-215627z-zx10-passive-saturation / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-215627z-zx10-passive-saturation |
| Parent | Original HB8; [Zx9](../r2-20261107-214320z-zx9-huber-gate/README.md) did not meet4/5 gate |
| Baseline | Fixed original HB8 e1cfb6f5…c257; fresh same-source remote control |

## 1. Hypothesis

Saturating the passive-only fair shift reduces extreme quote moves, preserving profitable queue residence. Exactly one intervention: fk*.9*tanh(pred/.9) instead of fk*pred in passive fair value. Raw forecasts, IOC thresholds, calibration, sizing and inventory logic remain unchanged. PASSIVE_SAT_C=.9;0 disables exactly. No hurdle or c sweep.

Acceptance: total PnL>=+1%, >=4/5 positive paired deltas, penalty no higher, worst fold no lower; >5% sampled drawdown deterioration is risk tradeoff. Mechanism: volume-weighted actual-maker1s fill markout improves>=.03 tick, with>=100 matured maker matches per batch. Queue residence is measured with censoring, no assumption that longer is always better. Budget two complete remote5-fold batches plus two frozen first-score-window observer parity replays. No extra variants.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 train[67,3600000000)us, expanding5/.375, fixed weights available67us, embargo0, reset account/features/online calibration and prefix-only book reconstruction. T1 not evaluated; public data exposed; no validation/test/submission.

Existing evidence: Zx1/3/4/6–9 and historical R1 hb-execution report/diag.py read. R1 cannot be reused as R2 evidence. No available ZB8x report/branch found; none overwritten. Historical diag.py demonstrates order-age diagnostics but uses another plan/model and large arrays; extend current compact observer.

## 2. What works and how

Proposed PASSIVE_SAT_C changes only passive fair-price expression. No predicted output is overwritten. Test off equality, saturation bound, and raw take signal under controlled state.

Evaluator telemetry adds actual liquidity-role maker/taker classification from public Trade.maker_owner/taker_owner, separately from LIMIT/IOC type. Net markout=side*(last valid market-only mid at fill+1s - fill_price), including same-timestamp updates; no second spread subtraction. Do not sum two views of the same fills. Public trades consumed once per snapshot. Native EOF pending-order fills without a later public callback counted as liquidity-unobserved, not invented role labels.

Residence: first ACCEPTED timestamp per LIMIT; modify preserves origin. Completed lifetimes end at terminal private fill/cancel; live EOF orders are censored separately. Actual-maker fill age uses concrete maker_order_id and first acceptance, event- and lot-weighted; missing origin counted. This measures residence at the order price, not continuous market-touch presence. Telemetry stays outside strategy; native/reference checks and frozen full logs verify neutrality.

## 3. Actual results

**Archive: mechanism refuted on the registered benchmark.** No composition with rejected parameters.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:56:27.732436+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |

### Complete remote evidence

[Both complete five-fold runs](remote-runs.json), [comparison](compare.json), [full-log observer neutrality](log-parity.json), [provenance](remote-provenance.json). Two batches and two registered first-score-window diagnostics; no failed or repeated economic batch. All five baseline result.json/pnl.csv files match the preceding Zx9 fixed control; this checks neutrality, not reuse of an incompatible baseline comparison. Full order/trade logs are identical with execution telemetry off/on.

| Fold | Original PnL | Saturation PnL | Delta |
| --- | ---: | ---: | ---: |
| 1 | 11353.00 | 4374.49 | -6978.51 |
| 2 | -25763.00 | -29155.00 | -3392.00 |
| 3 | -8962.77 | -10341.77 | -1379.00 |
| 4 | 11867.00 | 11350.00 | -517.00 |
| 5 | 20830.00 | 20524.00 | -306.00 |

Aggregate PnL -3248.28 vs9324.23, penalty806.28 vs437.77, worst fold-29155 vs-25763, sampled maximum fold drawdown45121 vs41813 (+7.91%). Every paired fold loses. Accounts reset per fold; totals are not a continuous account curve.

| Variant | Actual-maker net1s VW markout | Matured lots/matches | Maker fill VW age, us | Completed/censored LIMIT orders | Unobserved liquidity lots |
| --- | ---: | ---: | ---: | ---: | ---: |
| hb8 | -0.013081 | 404970/6384 | 463739.47 | 17095/12 | 0 |
| saturation | -0.017905 | 424088/6747 | 461166.73 | 16849/12 | 0 |

Passive markout deteriorates by0.004824 tick; ample observed matches rule out the predefined low-count exception. Mean volume-weighted residence changes only about-2.57ms. Both trading and mechanism gates fail. Retain the isolated flag for reproducibility, archive without additional variants, and use original HB8 for independent Zx11 calibration.

Validation: passive behavior3 tests including disabled native full order/trade trace equality; observer suite8 native and8 Python-reference; evaluator21. The raw IOC signal test is identical with saturation on/off while passive quotes differ. Observer metrics distinguish order lifecycle age from touch residence, submission type from actual liquidity role, and censor EOF labels. Batch wall times: hb8=18.12s, saturation=18.29s. Callback latency and max RSS are unavailable in these runner records; no invented resource claims. No active-strategy changes or submission. T1 remains not evaluated.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T22:05:51.667911+00:00 | LufyCZ / gpt-6-astra / xhigh | Two remote batches plus frozen full-log parity | Archive; all5 deltas negative and maker markout worse |
