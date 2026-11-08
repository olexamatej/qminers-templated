# Yx36 — inventory-target — nepotvrdené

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
| [20261107T213125225237Z-77bc27968c9a](../runs/20261107T213125225237Z-77bc27968c9a/outcome.json) | r2-20261107-204823z-yx36-inventory-target-T2-02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 27164 | 22638 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 5432.8 | 724.373 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17655.0; F2: -10430.0; F3: -1698.0; F4: 8162.0; F5: 13475.0 |
| [20261107T213125250155Z-116ff9388a71](../runs/20261107T213125250155Z-116ff9388a71/outcome.json) | r2-20261107-204823z-yx36-inventory-target-T2-01 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 11117 | 33696 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2223.4 | 296.453 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16200.0; F2: -21227.0; F3: -7689.0; F4: 9418.0; F5: 14415.0 |
| [20261107T213126061047Z-9c8620484752](../runs/20261107T213126061047Z-9c8620484752/outcome.json) | r2-20261107-204823z-yx36-inventory-target-T2-03 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 6184 | 37280 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1236.8 | 164.907 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14656.0; F2: -23580.0; F3: -9362.0; F4: 10278.0; F5: 14192.0 |
| [20261107T213126172123Z-a1c2652c6b59](../runs/20261107T213126172123Z-a1c2652c6b59/outcome.json) | r2-20261107-204823z-yx36-inventory-target-T2-04 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 17073 | 29135 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 3414.6 | 455.28 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15107.0; F2: -16191.0; F3: -5357.0; F4: 10585.0; F5: 12929.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx36-inventory-target / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

A symmetric causal directional inventory target improves on a zero target because it can reduce exposure against current drift or alpha without forcing a take.

>=1% aggregate improvement using abs(parent PnL), >=4/5 positive paired fold deltas, no higher penalty, no worse worst fold. >5% sampled drawdown deterioration is an explicit tradeoff. Report HB5/HB8 and HB5-R2ref independently; passing isolated probe does not authorize promotion.

## 2. Mechanism and declared design

target {0,25,50} x driver {drift,alpha}:6 logical cells,4 new (0 reuses parent). T=magnitude*clip(dm10/prefix driftp75 or pred*cal/prefix meanabs,-1,1); soft interval centered T with halfwidth100-abs(T), endpoints within[-100,100]. This narrows the interval as well as shifting it; static capacity controls fromYx35 help identify the tradeoff. Target does not force IOC and no fold-EOF signal.

Default expanding 5 folds / .375, R2 locked train [67,3600000000)us only. Historical HB5 forecast fixed with documented availability 67us; new yx-policy-v1 fits only reference scalars/quantiles from complete HB25 feature/label intervals contained by Fold.training_mask. Horizon 1s, activation5ms, history>=60s including stale last-change anchors, embargo0. Minimum100 eligible rows; otherwise fail, no later-prefix fallback. Scales warm start at their prefix reference; EWMA15s half-life updates with elapsed time, same timestamp weight0. Account/orders/online state reset; market FIFO rebuilt without trading. Fit scalars/source/cache artifacts remain in central runner records. Fixed HB5/HB8/HB5-R2ref and strict HB5 controls remeasured under same evaluator/environment. No validation/test/full tape. This is a development grid on an already explored public market, not independent hyperparameter confirmation. All error/timeout outcomes retained;900s/candidate. Historical fixed coefficients are not claimed OOS to fitting. Policy economic parent is strict HB5 (OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True), which lost money in tranche1; improvement against it alone cannot promote HB5/HB8.

Prior evidence: Yx first-tranche surfaces, ordinary I-TIME/quote ablations, HB8 parameter study, archived vol-regime-params diagnostic and Zx3 safe reservation were audited. None is this exact matched strict-policy grid; no historical full-tape data are newly replayed. Zx6 raw130-feature refit has since failed its economic rule; it is not a promoted parent. Zx7 flow normalization is a distinct ongoing model mechanism.

New main candidate allocation: 4. Full settings are frozen in [tranche2-plan.json](../../research/yx_20261107/tranche2-plan.json). Instrumentation lacks matured fill markout and exact queue-at-fill; these are unavailable, not zero.

## 3. Actual results

All preregistered tranche2 evaluations completed remotely; see detailed evidence below.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T21:21:28.235586+00:00 / tranche2 preregistration | LufyCZ / gpt-6-astra / xhigh | Freeze independent policy grid | not run |

### Complete tranche2 surface

Family verdict: **supported** within this declared grid. 1/4 pass the registered economic screen against the isolated parent; 1 also satisfy the applicable matched mechanism comparison. Workflow: archive research evidence; no active strategy change or submission. 

Parent [20261107T212657651617Z-5d66c0838038](../runs/20261107T212657651617Z-5d66c0838038/outcome.json), exact controls and full params/fold deltas/execution counts/inventory/runtime/source identities are linked from [surface](../../research/yx_20261107/tranche2-surface.json) and [guarded comparisons](../../research/yx_20261107/tranche2-comparisons/Yx36-parent.json).

| Config | PnL | Delta parent | Positive folds | Penalty | Worst fold | Batch seconds | Economic pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Yx36-T2-01 | 11117.00 | +15557.00 | 3/5 | 0.00 | -21227.00 | 12.22 | False |
| Yx36-T2-02 | 27164.00 | +31604.00 | 3/5 | 0.00 | -10430.00 | 12.29 | False |
| Yx36-T2-04 | 17073.00 | +21513.00 | 4/5 | 0.00 | -16191.00 | 11.96 | True |
| Yx36-T2-03 | 6184.00 | +10624.00 | 3/5 | 0.00 | -23580.00 | 12.47 | False |

Sampled drawdown is max within each reset fold; penalty amount, time abs(I)>=80/90/100 and LIMIT/IOC requested/filled lots are in the surface. LIMIT is a submission type, not guaranteed passive. Queue-at-fill, callback p95 and matured fill markouts are unavailable in this source version. Timing includes prepare/fit/replay/cache; summed parallel phase CPU durations are not wall time. Maximum chosen grid point is development evidence only; no independent confirmation, no future-round claim.

| 2026-11-07T21:36:41.722940+00:00 / complete remote surface | LufyCZ / gpt-6-astra / xhigh | 4 immutable five-fold candidates | supported; archive |

Sampled drawdown by config (parent 43588.0): Yx36-T2-01 33696.00 (-22.7%); Yx36-T2-02 22638.00 (-48.1%); Yx36-T2-04 29135.00 (-33.2%); Yx36-T2-03 37280.00 (-14.5%).
