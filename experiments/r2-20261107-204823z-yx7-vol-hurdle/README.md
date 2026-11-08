# Yx7 — vol-hurdle — nepotvrdené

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
| [20261107T212721635821Z-c69acfd8a049](../runs/20261107T212721635821Z-c69acfd8a049/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -3574 | 42936 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -714.8 | -95.3067 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13970.0; F2: -30454.0; F3: -13424.0; F4: 11497.0; F5: 14837.0 |
| [20261107T212721636165Z-8893f5e63da9](../runs/20261107T212721636165Z-8893f5e63da9/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-03 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -2835 | 43709 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -567 | -75.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14076.0; F2: -30897.0; F3: -12436.0; F4: 11616.0; F5: 14806.0 |
| [20261107T212721636210Z-96088aa10939](../runs/20261107T212721636210Z-96088aa10939/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-01 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -3285 | 42399 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -657 | -87.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13272.0; F2: -29888.0; F3: -13272.0; F4: 11802.0; F5: 14801.0 |
| [20261107T212721636237Z-f7699b56e84f](../runs/20261107T212721636237Z-f7699b56e84f/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-04 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 1416 | 43157 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 283.2 | 37.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14029.0; F2: -30142.0; F3: -11626.0; F4: 13514.0; F5: 15641.0 |
| [20261107T212735497163Z-c296a6c526f6](../runs/20261107T212735497163Z-c296a6c526f6/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-08 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4522 | 44280 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -904.4 | -120.587 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14355.0; F2: -32812.0; F3: -12848.0; F4: 11433.0; F5: 15350.0 |
| [20261107T212735499455Z-5d31635490c7](../runs/20261107T212735499455Z-5d31635490c7/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-06 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -6540 | 43448 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1308 | -174.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14459.0; F2: -30775.0; F3: -14655.0; F4: 9630.0; F5: 14801.0 |
| [20261107T212735500573Z-cb3c1f73b7d4](../runs/20261107T212735500573Z-cb3c1f73b7d4/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-07 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -5408 | 43498 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1081.6 | -144.213 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13689.0; F2: -30118.0; F3: -13981.0; F4: 10174.0; F5: 14828.0 |
| [20261107T212735501236Z-7ec31e941b93](../runs/20261107T212735501236Z-7ec31e941b93/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-05 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -6288 | 43422 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1257.6 | -167.68 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14019.0; F2: -30791.0; F3: -14849.0; F4: 10415.0; F5: 14918.0 |
| [20261107T212748758990Z-4b97a111cb92](../runs/20261107T212748758990Z-4b97a111cb92/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-10 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -9562 | 44344 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1912.4 | -254.987 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13065.0; F2: -32269.0; F3: -14692.0; F4: 9633.0; F5: 14701.0 |
| [20261107T212748801096Z-71fcfb4edfc9](../runs/20261107T212748801096Z-71fcfb4edfc9/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-09 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -10731 | 43872 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2146.2 | -286.16 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12700.0; F2: -31774.0; F3: -15465.0; F4: 9657.0; F5: 14151.0 |
| [20261107T212749076574Z-d959d6795595](../runs/20261107T212749076574Z-d959d6795595/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-11 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -8526 | 44229 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1705.2 | -227.36 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13800.0; F2: -31961.0; F3: -14975.0; F4: 9909.0; F5: 14701.0 |
| [20261107T212749415953Z-c10e8121498b](../runs/20261107T212749415953Z-c10e8121498b/outcome.json) | r2-20261107-204823z-yx7-vol-hurdle-T2-12 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -7479 | 44229 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1495.8 | -199.44 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14115.0; F2: -31471.0; F3: -14698.0; F4: 9794.0; F5: 14781.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx7-vol-hurdle / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Vol-indexed hurdle improves take selection because equal absolute predictions have different reliability at different move scales.

>=1% aggregate improvement using abs(parent PnL), >=4/5 positive paired fold deltas, no higher penalty, no worse worst fold. >5% sampled drawdown deterioration is an explicit tradeoff. Report HB5/HB8 and HB5-R2ref independently; passing isolated probe does not authorize promotion.

## 2. Mechanism and declared design

H0 {.8,.9,1.0} x K {-.15,0,.15,.30},12. H=clip(H0+K*(sqrt(EWMA(dm1^2))/prefix RMS(dm1)-1),.6,1.4). All take gates, sizing, calibration and quoting fixed.

Default expanding 5 folds / .375, R2 locked train [67,3600000000)us only. Historical HB5 forecast fixed with documented availability 67us; new yx-policy-v1 fits only reference scalars/quantiles from complete HB25 feature/label intervals contained by Fold.training_mask. Horizon 1s, activation5ms, history>=60s including stale last-change anchors, embargo0. Minimum100 eligible rows; otherwise fail, no later-prefix fallback. Scales warm start at their prefix reference; EWMA15s half-life updates with elapsed time, same timestamp weight0. Account/orders/online state reset; market FIFO rebuilt without trading. Fit scalars/source/cache artifacts remain in central runner records. Fixed HB5/HB8/HB5-R2ref and strict HB5 controls remeasured under same evaluator/environment. No validation/test/full tape. This is a development grid on an already explored public market, not independent hyperparameter confirmation. All error/timeout outcomes retained;900s/candidate. Historical fixed coefficients are not claimed OOS to fitting. Policy economic parent is strict HB5 (OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True), which lost money in tranche1; improvement against it alone cannot promote HB5/HB8.

Prior evidence: Yx first-tranche surfaces, ordinary I-TIME/quote ablations, HB8 parameter study, archived vol-regime-params diagnostic and Zx3 safe reservation were audited. None is this exact matched strict-policy grid; no historical full-tape data are newly replayed. Zx6 raw130-feature refit has since failed its economic rule; it is not a promoted parent. Zx7 flow normalization is a distinct ongoing model mechanism.

New main candidate allocation: 12. Full settings are frozen in [tranche2-plan.json](../../research/yx_20261107/tranche2-plan.json). Instrumentation lacks matured fill markout and exact queue-at-fill; these are unavailable, not zero.

## 3. Actual results

All preregistered tranche2 evaluations completed remotely; see detailed evidence below.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T21:21:28.235586+00:00 / tranche2 preregistration | LufyCZ / gpt-6-astra / xhigh | Freeze independent policy grid | not run |

### Complete tranche2 surface

Family verdict: **supported** within this declared grid. 1/12 pass the registered economic screen against the isolated parent; 1 also satisfy the applicable matched mechanism comparison. Workflow: archive research evidence; no active strategy change or submission. Matched same-H0 static controls are also compared in the surface. A higher static hurdle alone does not support dynamic indexing/hybrid adaptation.

Parent [20261107T212657651617Z-5d66c0838038](../runs/20261107T212657651617Z-5d66c0838038/outcome.json), exact controls and full params/fold deltas/execution counts/inventory/runtime/source identities are linked from [surface](../../research/yx_20261107/tranche2-surface.json) and [guarded comparisons](../../research/yx_20261107/tranche2-comparisons/Yx7-parent.json).

| Config | PnL | Delta parent | Positive folds | Penalty | Worst fold | Batch seconds | Economic pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Yx7-T2-01 | -3285.00 | +1155.00 | 3/5 | 0.00 | -29888.00 | 11.61 | False |
| Yx7-T2-02 | -3574.00 | +866.00 | 2/5 | 0.00 | -30454.00 | 11.89 | False |
| Yx7-T2-03 | -2835.00 | +1605.00 | 3/5 | 0.00 | -30897.00 | 12.05 | False |
| Yx7-T2-04 | 1416.00 | +5856.00 | 5/5 | 0.00 | -30142.00 | 12.36 | True |
| Yx7-T2-08 | -4522.00 | -82.00 | 4/5 | 0.00 | -32812.00 | 11.73 | False |
| Yx7-T2-07 | -5408.00 | -968.00 | 1/5 | 0.00 | -30118.00 | 11.84 | False |
| Yx7-T2-06 | -6540.00 | -2100.00 | 1/5 | 0.00 | -30775.00 | 12.04 | False |
| Yx7-T2-05 | -6288.00 | -1848.00 | 1/5 | 0.00 | -30791.00 | 12.28 | False |
| Yx7-T2-12 | -7479.00 | -3039.00 | 1/5 | 0.00 | -31471.00 | 10.84 | False |
| Yx7-T2-09 | -10731.00 | -6291.00 | 0/5 | 0.00 | -31774.00 | 11.64 | False |
| Yx7-T2-11 | -8526.00 | -4086.00 | 0/5 | 0.00 | -31961.00 | 11.64 | False |
| Yx7-T2-10 | -9562.00 | -5122.00 | 0/5 | 0.00 | -32269.00 | 12.29 | False |

Sampled drawdown is max within each reset fold; penalty amount, time abs(I)>=80/90/100 and LIMIT/IOC requested/filled lots are in the surface. LIMIT is a submission type, not guaranteed passive. Queue-at-fill, callback p95 and matured fill markouts are unavailable in this source version. Timing includes prepare/fit/replay/cache; summed parallel phase CPU durations are not wall time. Maximum chosen grid point is development evidence only; no independent confirmation, no future-round claim.

| 2026-11-07T21:36:41.199779+00:00 / complete remote surface | LufyCZ / gpt-6-astra / xhigh | 12 immutable five-fold candidates | supported; archive |

Sampled drawdown by config (parent 43588.0): Yx7-T2-01 42399.00 (-2.7%); Yx7-T2-02 42936.00 (-1.5%); Yx7-T2-03 43709.00 (+0.3%); Yx7-T2-04 43157.00 (-1.0%); Yx7-T2-08 44280.00 (+1.6%); Yx7-T2-07 43498.00 (-0.2%); Yx7-T2-06 43448.00 (-0.3%); Yx7-T2-05 43422.00 (-0.4%); Yx7-T2-12 44229.00 (+1.5%); Yx7-T2-09 43872.00 (+0.7%); Yx7-T2-11 44229.00 (+1.5%); Yx7-T2-10 44344.00 (+1.7%).
