# Yx35 — conditional-capacity — nepotvrdené

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Stav práce přebíráme z [evidence kampaně](../../research/yx_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../../research/yx_20261107/tranche2-queue.json) |
| Měření | [Hotovo](README.md) |
| Vyhodnocení | [Hotovo](README.md) |
| Začlenění | [Začleněno](../../research/yx_20261107/tranche2-ranking.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T213058391313Z-b0e4888c33d3](../runs/20261107T213058391313Z-b0e4888c33d3/outcome.json) | r2-20261107-204823z-yx35-conditional-capacity-T2-02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 8959 | 32129 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1791.8 | 238.907 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13664.0; F2: -19409.0; F3: -9729.0; F4: 10076.0; F5: 14357.0 |
| [20261107T213058447716Z-004461875c2f](../runs/20261107T213058447716Z-004461875c2f/outcome.json) | r2-20261107-204823z-yx35-conditional-capacity-T2-01 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 22782 | 20438 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 4556.4 | 607.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13785.0; F2: -8433.0; F3: -6175.0; F4: 9564.0; F5: 14041.0 |
| [20261107T213111067689Z-c7c27337d183](../runs/20261107T213111067689Z-c7c27337d183/outcome.json) | r2-20261107-204823z-yx35-conditional-capacity-T2-04 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 7013 | 35425 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1402.6 | 187.013 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13912.0; F2: -22359.0; F3: -9517.0; F4: 10378.0; F5: 14599.0 |
| [20261107T213111068212Z-46eb85f4909d](../runs/20261107T213111068212Z-46eb85f4909d/outcome.json) | r2-20261107-204823z-yx35-conditional-capacity-T2-03 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 20246 | 26106 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 4049.2 | 539.893 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13880.0; F2: -13163.0; F3: -4398.0; F4: 10073.0; F5: 13854.0 |
| [20261107T213111956813Z-fbed111ab7d2](../runs/20261107T213111956813Z-fbed111ab7d2/outcome.json) | r2-20261107-204823z-yx35-conditional-capacity-T2-05 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -8353 | 43067 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1670.6 | -222.747 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12949.0; F2: -30156.0; F3: -15217.0; F4: 11205.0; F5: 12866.0 |
| [20261107T213112198560Z-7b5cd76ec796](../runs/20261107T213112198560Z-7b5cd76ec796/outcome.json) | r2-20261107-204823z-yx35-conditional-capacity-T2-06 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -5441 | 43471 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1088.2 | -145.093 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13509.0; F2: -30563.0; F3: -14243.0; F4: 11435.0; F5: 14421.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx35-conditional-capacity / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Selective capacity preserves more profit than a static cap while reducing inventory exposure in adverse regimes.

>=1% aggregate improvement using abs(parent PnL), >=4/5 positive paired fold deltas, no higher penalty, no worse worst fold. >5% sampled drawdown deterioration is an explicit tradeoff. Report HB5/HB8 and HB5-R2ref independently; passing isolated probe does not authorize promotion.

## 2. Mechanism and declared design

driver {vol,drift,confidence} x band {50,75,100}:9 logical cells,6 new (100 reuses parent). Active if RMS(dm1)>prefix RMS,abs(dm10)>prefix p75(abs(dm10)),or abs(pred)<prefix p25. Full-band parent plus static50/static75 separately measured controls. Limits apply to both new passive and IOC reservations; reduction cancels quotes but does not force immediate inventory liquidation. Report volume/traded time/opportunity loss; avoiding trading is not automatic success.

Default expanding 5 folds / .375, R2 locked train [67,3600000000)us only. Historical HB5 forecast fixed with documented availability 67us; new yx-policy-v1 fits only reference scalars/quantiles from complete HB25 feature/label intervals contained by Fold.training_mask. Horizon 1s, activation5ms, history>=60s including stale last-change anchors, embargo0. Minimum100 eligible rows; otherwise fail, no later-prefix fallback. Scales warm start at their prefix reference; EWMA15s half-life updates with elapsed time, same timestamp weight0. Account/orders/online state reset; market FIFO rebuilt without trading. Fit scalars/source/cache artifacts remain in central runner records. Fixed HB5/HB8/HB5-R2ref and strict HB5 controls remeasured under same evaluator/environment. No validation/test/full tape. This is a development grid on an already explored public market, not independent hyperparameter confirmation. All error/timeout outcomes retained;900s/candidate. Historical fixed coefficients are not claimed OOS to fitting. Policy economic parent is strict HB5 (OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True), which lost money in tranche1; improvement against it alone cannot promote HB5/HB8.

Prior evidence: Yx first-tranche surfaces, ordinary I-TIME/quote ablations, HB8 parameter study, archived vol-regime-params diagnostic and Zx3 safe reservation were audited. None is this exact matched strict-policy grid; no historical full-tape data are newly replayed. Zx6 raw130-feature refit has since failed its economic rule; it is not a promoted parent. Zx7 flow normalization is a distinct ongoing model mechanism.

New main candidate allocation: 6. Full settings are frozen in [tranche2-plan.json](../../research/yx_20261107/tranche2-plan.json). Instrumentation lacks matured fill markout and exact queue-at-fill; these are unavailable, not zero.

## 3. Actual results

All preregistered tranche2 evaluations completed remotely; see detailed evidence below.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T21:21:28.235586+00:00 / tranche2 preregistration | LufyCZ / gpt-6-astra / xhigh | Freeze independent policy grid | not run |

### Complete tranche2 surface

Family verdict: **inconclusive** within this declared grid. 0/6 pass the registered economic screen against the isolated parent; 0 also satisfy the applicable matched mechanism comparison. Workflow: archive research evidence; no active strategy change or submission. Every selective candidate is paired with its same-band static control in the surface; full-band PnL alone does not establish selective capacity value.

Parent [20261107T212657651617Z-5d66c0838038](../runs/20261107T212657651617Z-5d66c0838038/outcome.json), exact controls and full params/fold deltas/execution counts/inventory/runtime/source identities are linked from [surface](../../research/yx_20261107/tranche2-surface.json) and [guarded comparisons](../../research/yx_20261107/tranche2-comparisons/Yx35-parent.json).

| Config | PnL | Delta parent | Positive folds | Penalty | Worst fold | Batch seconds | Economic pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Yx35-T2-02 | 8959.00 | +13399.00 | 2/5 | 0.00 | -19409.00 | 11.72 | False |
| Yx35-T2-01 | 22782.00 | +27222.00 | 2/5 | 0.00 | -8433.00 | 11.97 | False |
| Yx35-T2-04 | 7013.00 | +11453.00 | 2/5 | 0.00 | -22359.00 | 12.43 | False |
| Yx35-T2-03 | 20246.00 | +24686.00 | 2/5 | 0.00 | -13163.00 | 12.50 | False |
| Yx35-T2-05 | -8353.00 | -3913.00 | 2/5 | 0.00 | -30156.00 | 12.33 | False |
| Yx35-T2-06 | -5441.00 | -1001.00 | 1/5 | 0.00 | -30563.00 | 12.48 | False |

Sampled drawdown is max within each reset fold; penalty amount, time abs(I)>=80/90/100 and LIMIT/IOC requested/filled lots are in the surface. LIMIT is a submission type, not guaranteed passive. Queue-at-fill, callback p95 and matured fill markouts are unavailable in this source version. Timing includes prepare/fit/replay/cache; summed parallel phase CPU durations are not wall time. Maximum chosen grid point is development evidence only; no independent confirmation, no future-round claim.

| 2026-11-07T21:36:41.678292+00:00 / complete remote surface | LufyCZ / gpt-6-astra / xhigh | 6 immutable five-fold candidates | inconclusive; archive |

Sampled drawdown by config (parent 43588.0): Yx35-T2-02 32129.00 (-26.3%); Yx35-T2-01 20438.00 (-53.1%); Yx35-T2-04 35425.00 (-18.7%); Yx35-T2-03 26106.00 (-40.1%); Yx35-T2-05 43067.00 (-1.2%); Yx35-T2-06 43471.00 (-0.3%).
