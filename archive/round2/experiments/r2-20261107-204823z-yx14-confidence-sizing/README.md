# Yx14 — confidence-sizing — nepotvrdené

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
| [20261107T212856611118Z-e60df0332789](../runs/20261107T212856611118Z-e60df0332789/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-01 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -5902 | 43688 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1180.4 | -157.387 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13398.0; F2: -30876.0; F3: -13323.0; F4: 10150.0; F5: 14749.0 |
| [20261107T212856651989Z-9fce3ccf4a3d](../runs/20261107T212856651989Z-9fce3ccf4a3d/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4440 | 43588 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -888 | -118.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14019.0; F2: -30336.0; F3: -13400.0; F4: 10449.0; F5: 14828.0 |
| [20261107T212909635706Z-010889125b02](../runs/20261107T212909635706Z-010889125b02/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-03 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4440 | 43588 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -888 | -118.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14019.0; F2: -30336.0; F3: -13400.0; F4: 10449.0; F5: 14828.0 |
| [20261107T212909990570Z-ccd8296ba849](../runs/20261107T212909990570Z-ccd8296ba849/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-04 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4440 | 43588 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -888 | -118.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14019.0; F2: -30336.0; F3: -13400.0; F4: 10449.0; F5: 14828.0 |
| [20261107T212909991106Z-acadb2665d4d](../runs/20261107T212909991106Z-acadb2665d4d/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-05 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4440 | 43588 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -888 | -118.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14019.0; F2: -30336.0; F3: -13400.0; F4: 10449.0; F5: 14828.0 |
| [20261107T212910124589Z-f8a3b62b0569](../runs/20261107T212910124589Z-f8a3b62b0569/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-06 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4440 | 43588 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -888 | -118.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14019.0; F2: -30336.0; F3: -13400.0; F4: 10449.0; F5: 14828.0 |
| [20261107T212922920337Z-12cdecb90e69](../runs/20261107T212922920337Z-12cdecb90e69/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-07 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -16601 | 44326 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3320.2 | -442.693 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11201.0; F2: -35211.0; F3: -15911.0; F4: 9054.0; F5: 14266.0 |
| [20261107T212923167035Z-2bfd343d2584](../runs/20261107T212923167035Z-2bfd343d2584/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-08 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -16643 | 44326 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3328.6 | -443.813 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11201.0; F2: -35209.0; F3: -15911.0; F4: 9054.0; F5: 14222.0 |
| [20261107T212923412779Z-c46080d3fe9c](../runs/20261107T212923412779Z-c46080d3fe9c/outcome.json) | r2-20261107-204823z-yx14-confidence-sizing-T2-09 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -16156 | 44310 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3231.2 | -430.827 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11381.0; F2: -34921.0; F3: -15890.0; F4: 9052.0; F5: 14222.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx14-confidence-sizing / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Confidence or inventory-conditioned IOC size improves on constant strict sizing by reducing weak or risk-increasing lots.

>=1% aggregate improvement using abs(parent PnL), >=4/5 positive paired fold deltas, no higher penalty, no worse worst fold. >5% sampled drawdown deterioration is an explicit tradeoff. Report HB5/HB8 and HB5-R2ref independently; passing isolated probe does not authorize promotion.

## 2. Mechanism and declared design

driver {confidence,inventory,kelly} x strength {.25,.5,1}:9. Constant cap200 foundation fixed before measurement; previous edge ramps all lost. confidence clip(strength*abs(pred)/prefix meanabs,.1,1); inventory clip(1-strength*side*I/100,.1,1); Kelly-inspired clip(strength*max(side*pred*cal-.5,0)/max(prefix residual variance,.25),.1,1). Prefix residual moments are signal-label moments, not measured counterfactual trading rewards or log-optimality.

Default expanding 5 folds / .375, R2 locked train [67,3600000000)us only. Historical HB5 forecast fixed with documented availability 67us; new yx-policy-v1 fits only reference scalars/quantiles from complete HB25 feature/label intervals contained by Fold.training_mask. Horizon 1s, activation5ms, history>=60s including stale last-change anchors, embargo0. Minimum100 eligible rows; otherwise fail, no later-prefix fallback. Scales warm start at their prefix reference; EWMA15s half-life updates with elapsed time, same timestamp weight0. Account/orders/online state reset; market FIFO rebuilt without trading. Fit scalars/source/cache artifacts remain in central runner records. Fixed HB5/HB8/HB5-R2ref and strict HB5 controls remeasured under same evaluator/environment. No validation/test/full tape. This is a development grid on an already explored public market, not independent hyperparameter confirmation. All error/timeout outcomes retained;900s/candidate. Historical fixed coefficients are not claimed OOS to fitting. Policy economic parent is strict HB5 (OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True), which lost money in tranche1; improvement against it alone cannot promote HB5/HB8.

Prior evidence: Yx first-tranche surfaces, ordinary I-TIME/quote ablations, HB8 parameter study, archived vol-regime-params diagnostic and Zx3 safe reservation were audited. None is this exact matched strict-policy grid; no historical full-tape data are newly replayed. Zx6 raw130-feature refit has since failed its economic rule; it is not a promoted parent. Zx7 flow normalization is a distinct ongoing model mechanism.

New main candidate allocation: 9. Full settings are frozen in [tranche2-plan.json](../../research/yx_20261107/tranche2-plan.json). Instrumentation lacks matured fill markout and exact queue-at-fill; these are unavailable, not zero.

## 3. Actual results

All preregistered tranche2 evaluations completed remotely; see detailed evidence below.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T21:21:28.235586+00:00 / tranche2 preregistration | LufyCZ / gpt-6-astra / xhigh | Freeze independent policy grid | not run |

### Complete tranche2 surface

Family verdict: **refuted within tested grid** within this declared grid. 0/9 pass the registered economic screen against the isolated parent; 0 also satisfy the applicable matched mechanism comparison. Workflow: archive research evidence; no active strategy change or submission. 

Parent [20261107T212657651617Z-5d66c0838038](../runs/20261107T212657651617Z-5d66c0838038/outcome.json), exact controls and full params/fold deltas/execution counts/inventory/runtime/source identities are linked from [surface](../../research/yx_20261107/tranche2-surface.json) and [guarded comparisons](../../research/yx_20261107/tranche2-comparisons/Yx14-parent.json).

| Config | PnL | Delta parent | Positive folds | Penalty | Worst fold | Batch seconds | Economic pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Yx14-T2-02 | -4440.00 | +0.00 | 0/5 | 0.00 | -30336.00 | 11.58 | False |
| Yx14-T2-01 | -5902.00 | -1462.00 | 1/5 | 0.00 | -30876.00 | 12.06 | False |
| Yx14-T2-04 | -4440.00 | +0.00 | 0/5 | 0.00 | -30336.00 | 11.63 | False |
| Yx14-T2-06 | -4440.00 | +0.00 | 0/5 | 0.00 | -30336.00 | 11.77 | False |
| Yx14-T2-05 | -4440.00 | +0.00 | 0/5 | 0.00 | -30336.00 | 11.96 | False |
| Yx14-T2-03 | -4440.00 | +0.00 | 0/5 | 0.00 | -30336.00 | 12.67 | False |
| Yx14-T2-07 | -16601.00 | -12161.00 | 0/5 | 0.00 | -35211.00 | 10.72 | False |
| Yx14-T2-08 | -16643.00 | -12203.00 | 0/5 | 0.00 | -35209.00 | 11.13 | False |
| Yx14-T2-09 | -16156.00 | -11716.00 | 0/5 | 0.00 | -34921.00 | 11.14 | False |

Sampled drawdown is max within each reset fold; penalty amount, time abs(I)>=80/90/100 and LIMIT/IOC requested/filled lots are in the surface. LIMIT is a submission type, not guaranteed passive. Queue-at-fill, callback p95 and matured fill markouts are unavailable in this source version. Timing includes prepare/fit/replay/cache; summed parallel phase CPU durations are not wall time. Maximum chosen grid point is development evidence only; no independent confirmation, no future-round claim.

| 2026-11-07T21:36:41.367445+00:00 / complete remote surface | LufyCZ / gpt-6-astra / xhigh | 9 immutable five-fold candidates | refuted within tested grid; archive |

Sampled drawdown by config (parent 43588.0): Yx14-T2-02 43588.00 (+0.0%); Yx14-T2-01 43688.00 (+0.2%); Yx14-T2-04 43588.00 (+0.0%); Yx14-T2-06 43588.00 (+0.0%); Yx14-T2-05 43588.00 (+0.0%); Yx14-T2-03 43588.00 (+0.0%); Yx14-T2-07 44326.00 (+1.7%); Yx14-T2-08 44326.00 (+1.7%); Yx14-T2-09 44310.00 (+1.7%).
