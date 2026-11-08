# Zx8 — winsorized fit target on original HB8 features

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T213329927457Z-d704e7752d9c](../runs/20261107T213329927457Z-d704e7752d9c/outcome.json) | r2-20261107-212912z-zx8-winsor-target-Zx8-off | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T213349096321Z-5b5799cbf886](../runs/20261107T213349096321Z-5b5799cbf886/outcome.json) | r2-20261107-212912z-zx8-winsor-target-Zx8-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T213408540553Z-bf70ae9e0354](../runs/20261107T213408540553Z-bf70ae9e0354/outcome.json) | r2-20261107-212912z-zx8-winsor-target-Zx8-raw | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -2970.78 | 50459.1 | 1306.78 | expanding-walk-forward-v1 / fit=hb8-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -594.156 | -79.2208 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16946.0; F2: -38629.12; F3: -10573.62; F4: 6256.0; F5: 23029.96 |
| [20261107T213545079141Z-82e2c656a217](../runs/20261107T213545079141Z-82e2c656a217/outcome.json) | r2-20261107-212912z-zx8-winsor-target-Zx8-winsor | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 23950.9 | 44291 | 795.13 | expanding-walk-forward-v1 / fit=hb8-winsor-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 4790.17 | 638.69 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18710.0; F2: -28354.0; F3: -4731.13; F4: 11749.0; F5: 26577.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-212912z-zx8-winsor-target / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-212912z-zx8-winsor-target |
| Parent | Original HB8; [Zx7 rejection](../r2-20261107-211854z-zx7-flow-ewma/README.md) prevents inheriting normalization |
| Baseline | Frozen HB8 e1cfb6f5…c257 and raw-target Zx5 fit recipe as isolated ablation |

## 1. Hypothesis

Bounded offline targets reduce sensitivity to rare jumps, improving net IOC fill markout and trading. One policy/model intervention: clip raw fit label to[-4.5,+4.5] ticks before prefix-only demeaning. Original 25+105 features, no normalization, no Huber loss or sweep, U_MIX.5 and online/execution unchanged. The plan's Zx7 parent is replaced by the last supported original feature contract because normalization was rejected; raw refit is a rejected ablation control, not promotion.

Criterion locked before measurement: versus fixed HB8, >=1% total PnL, >=4/5 positive paired deltas, no greater penalty or worse worst fold; drawdown deterioration>5% is risk tradeoff. Same paired/risk gates versus raw fit, with minimum delta .01*abs(raw PnL). Additional mechanism gate: higher aggregate volume-weighted net IOC1s markout versus raw; each batch needs>=20 matured IOC matches and>=1000 matured IOC lots. Missing/insufficient fills=inconclusive. Budget four remote five-fold batches: fixed observer-off, fixed observer-on, raw fit, clipped fit. No optional variants. All attempts retained.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 locked train[67,3600000000)us; expanding5/.375, extra embargo0, whole-prefix feature history and activation+1s endpoint via Fold.training_mask. Prefix only transforms; strategy/account/online state reset each fold, market book reconstructed without callbacks. T1 not evaluated. Public tape exposed, no validation/test/submission.

## 2. What works and how

Proposed explicit hb8-winsor-v1: share complete Zx5 fit, preserve raw labels in cache, clip eligible y only at fit time, save clipped count, raw/fit means and training diagnostics on raw and clipped labels. Score observer retains unclipped labels/MSE/tails, never applies fit clipping to evaluation targets. No model fitted on changed units with old coefficients.

Evaluator-only ExecutionObserver extension reports signed net fill markout side*(last valid market-only mid at fill_time+1s - fill_price), event- and lot-weighted, by submission type IOC/LIMIT. LIMIT is not assumed passive. Include all same-timestamp market callbacks before maturing strictly after endpoint. No second spread subtraction. EOF incomplete labels excluded and counted, no fold carryover. Missing prices/mids explicitly unavailable. Original order/private digests remain; control batch includes five-fold off/on result/PnL verification; two additional frozen first-score-window diagnostic replays verify order/trade logs byte-for-byte. Synthetic native/reference order traces also verify instrumentation does not affect policy. This diagnostic addition does not itself claim alpha.

## 3. Actual results

**Archive for promotion; winsorization mechanism supported versus raw refit, risk tradeoff versus original HB8.** Useful rejected mechanisms remain behind explicit recipes. Original HB8 stays parent unless the complete criterion passes.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:29:12.949410+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |

Premeasurement technical budget clarification: four five-fold economic batches plus two frozen first-score-window off/on full-log diagnostic replays on the identical score interval; no expanded market window or policy tuning.

### Complete remote evidence

[All four attempts](remote-runs.json), [fixed comparison](compare-hb8.json), [raw-target ablation](compare-raw.json), [observer comparison](compare-observer.json), [frozen order/trade hash parity](log-parity.json), [remote provenance](remote-provenance.json). Four complete five-fold batches plus two frozen first-window diagnostics, no failures/retries/sweep. All five observer off/on result.json and pnl.csv files are byte-identical. Full first-window orders/trades are byte-identical too. Native fit6/observer6, reference observer6, evaluator22, workflow7 and catalog12 synthetic tests pass; see tests-*.txt.

| Fold | Fixed HB8 | Raw target | Winsor target | Delta fixed | Delta raw | Clipped/fit rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 11353.00 | 16946.00 | 18710.00 | +7357.00 | +1764.00 | 722/25440 |
| 2 | -25763.00 | -38629.12 | -28354.00 | -2591.00 | +10275.12 | 975/33922 |
| 3 | -8962.77 | -10573.62 | -4731.13 | +4231.64 | +5842.49 | 2005/42414 |
| 4 | 11867.00 | 6256.00 | 11749.00 | -118.00 | +5493.00 | 2446/50910 |
| 5 | 20830.00 | 23029.96 | 26577.00 | +5747.00 | +3547.04 | 2548/59398 |

Aggregate PnL: fixed9324.23, raw-2970.78, winsor23950.87. Winsor beats raw in5/5 folds and fixed in3/5. Penalty795.13 improves raw1306.78 but exceeds fixed437.77. Worst fold-28354 improves raw-38629.12 but is below fixed-25763. Max sampled fold drawdown44291 improves raw50459.12 but exceeds fixed41813 by5.93%. This is not a continuous-account equity curve.

| Model | Matured IOC lots | Matches | Volume-weighted net 1s fill markout, ticks |
| --- | ---: | ---: | ---: |
| hb8 | 18003 | 306 | 0.935122 |
| raw | 65754 | 1060 | 0.514417 |
| winsor | 77951 | 1156 | 0.610832 |

The preregistered mechanism support gate passes versus raw fit with adequate counts; overall promotion gates versus original HB8 fail. Preserve the useful winsor fit recipe, archive this candidate as a risk tradeoff, and keep original HB8 as the next independent parent. Original IOC markout is positive in every fold despite Zx4's unconditional tail-scale overstatement: selected executed takes and all sampled predictions are distinct populations. No new extrapolation to private profit.

Per-fold event/lot-weighted net markouts, missing/EOF counts, raw and centered clipped training errors and unclipped score-label metrics remain in runner sidecars/fit.json. No second spread subtraction. LIMIT metrics are submission-type diagnostics, not passive-liquidity classification. Callback p95 and maker/taker classification remain unavailable. T1 not evaluated; no active strategy edits, validation/test or submission.

Batch wall times: off=17.94s, hb8=18.09s, raw=95.05s, winsor=95.46s. Single off/on observer overhead=0.81%; noisy one-pair wall-time observation, not a stable callback estimate.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:40:08.636604+00:00 | LufyCZ / gpt-6-astra / xhigh | Four remote batches + frozen log parity | Mechanism supported vs raw; promotion rejected vs original risk gates |
