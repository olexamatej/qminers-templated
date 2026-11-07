# Yx33 — passive-ladder — development grid completed

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Stav práce přebíráme z [evidence kampaně](../../research/yx_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../../research/yx_20261107/queue.json) |
| Měření | [Hotovo](README.md) |
| Vyhodnocení | [Hotovo](README.md) |
| Začlenění | [Začleněno](../../research/yx_20261107/CHECKPOINT.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T205655358683Z-f6a01a08efc3](../runs/20261107T205655358683Z-f6a01a08efc3/outcome.json) | r2-20261107-204823z-yx33-passive-ladder-touch-control | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -19907 | 44885 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3981.4 | -530.853 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 1846.0; F2: -37261.0; F3: -9218.0; F4: 13475.0; F5: 11251.0 |
| [20261107T210116029456Z-832daae54408](../runs/20261107T210116029456Z-832daae54408/outcome.json) | r2-20261107-204823z-yx33-passive-ladder-touch-0p75-gap-1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -20430 | 39345 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -4086 | -544.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 659.0; F2: -32424.0; F3: -10222.0; F4: 11378.0; F5: 10179.0 |
| [20261107T210123314040Z-4d47f9d57e67](../runs/20261107T210123314040Z-4d47f9d57e67/outcome.json) | r2-20261107-204823z-yx33-passive-ladder-touch-0p75-gap-2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -18680 | 38483 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3736 | -498.133 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 1041.0; F2: -31745.0; F3: -9206.0; F4: 11005.0; F5: 10225.0 |
| [20261107T210123604090Z-08c862abd3d9](../runs/20261107T210123604090Z-08c862abd3d9/outcome.json) | r2-20261107-204823z-yx33-passive-ladder-touch-0p5-gap-1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -22757 | 35557 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -4551.4 | -606.853 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -1136.0; F2: -29613.0; F3: -10342.0; F4: 9689.0; F5: 8645.0 |
| [20261107T210125939782Z-e89358cf03aa](../runs/20261107T210125939782Z-e89358cf03aa/outcome.json) | r2-20261107-204823z-yx33-passive-ladder-touch-0p5-gap-2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -16745 | 32382 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3349 | -446.533 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -363.0; F2: -26806.0; F3: -6722.0; F4: 8939.0; F5: 8207.0 |
| [20261107T210127071132Z-cd4cfb32ba2f](../runs/20261107T210127071132Z-cd4cfb32ba2f/outcome.json) | r2-20261107-204823z-yx33-passive-ladder-touch-0p25-gap-1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -26113 | 30223 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -5222.6 | -696.347 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -1508.0; F2: -26235.0; F3: -9884.0; F4: 6293.0; F5: 5221.0 |
| [20261107T210133704897Z-5cc9b81e3da5](../runs/20261107T210133704897Z-5cc9b81e3da5/outcome.json) | r2-20261107-204823z-yx33-passive-ladder-touch-0p25-gap-2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -20029 | 24169 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -4005.8 | -534.107 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -1478.0; F2: -20302.0; F3: -7143.0; F4: 5933.0; F5: 2961.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx33-passive-ladder / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

A two-level ladder improves simple passive making with equal safe capacity.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. Independent no-alpha maker: touch/behind {(1,0),(.75,.25),(.5,.5),(.25,.75)} x gap {1,2}. Full touch duplicated only once: one probe control plus six new configs. Market-only touch; confirmed cancel frees capacity; no anchor ratchet. Transfer to HB8/HB5 requires separate later evidence.

Main new candidate allocation: 6; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Actual remote grid — 2026-11-07T21:03:54.619900+00:00

6 / 6 new configurations completed on Barbora2 cn3. Parent: touch-control, run `20261107T205655358683Z-f6a01a08efc3`. Every run is fixed with original pre-R2 weights, except the independently labelled HB25 control outside this grid. Compare accepts all reported parent/HB8/HB5 pairs; source/environment/data/settings/account/plan identities match.

Family verdict: **inconclusive mechanism: some PnL gains, no configuration passes the full preregistered criterion**. 0 configurations satisfy the numeric rule; all are public development-selection evidence. Workflow: archive this completed grid; no active promotion or submission. Strict-capacity and ladder results establish only an isolated probe, and still require controlled transfer.

| Config | PnL | Delta parent | Positive pairs | Worst fold | Penalty | Max sampled fold drawdown | Rule pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [touch-0p25-gap-1](../runs/20261107T210127071132Z-cd4cfb32ba2f/outcome.json) | -26113.00 | -6206.00 | 1/5 | -26235.00 | 0.00 | 30223.00 | False |
| [touch-0p25-gap-2](../runs/20261107T210133704897Z-5cc9b81e3da5/outcome.json) | -20029.00 | -122.00 | 2/5 | -20302.00 | 0.00 | 24169.00 | False |
| [touch-0p5-gap-1](../runs/20261107T210123604090Z-08c862abd3d9/outcome.json) | -22757.00 | -2850.00 | 1/5 | -29613.00 | 0.00 | 35557.00 | False |
| [touch-0p5-gap-2](../runs/20261107T210125939782Z-e89358cf03aa/outcome.json) | -16745.00 | +3162.00 | 2/5 | -26806.00 | 0.00 | 32382.00 | False |
| [touch-0p75-gap-1](../runs/20261107T210116029456Z-832daae54408/outcome.json) | -20430.00 | -523.00 | 1/5 | -32424.00 | 0.00 | 39345.00 | False |
| [touch-0p75-gap-2](../runs/20261107T210123314040Z-4d47f9d57e67/outcome.json) | -18680.00 | +1227.00 | 2/5 | -31745.00 | 0.00 | 38483.00 | False |

Full params/fold deltas/runtime/RSS/order-type counts/inventory durations and final expert stats: [surface](../../research/yx_20261107/surface.json). Guarded comparisons: [parent](../../research/yx_20261107/comparisons/Yx33-parent.json), [HB8](../../research/yx_20261107/comparisons/Yx33-hb8.json), [HB5](../../research/yx_20261107/comparisons/Yx33-hb5.json). For negative parent PnL, the reported relative gain uses abs(parent); an improved losing probe is not a profitable production strategy. Equality is not a positive paired win. Best-point PnL -16745.00 does not establish a robust parameter plateau; the entire surface is retained.

No causal regime classifier, queue-at-fill, matured markout, callback latency distribution or new coefficient fit was measured here. Such unavailable diagnostics limit the economic explanation. All account/online state resets count; sampled drawdown is the maximum of individual fold curves (peak starts at zero), not a concatenated equity curve. Penalty duration is amount / 10000 per second. LIMIT/IOC counts refer to submission type, not passive/aggressive liquidity roles.

Attribution for all attempts: LufyCZ / gpt-6-astra / xhigh. Exact source/data/environment and actual fit intervals are in every request/source/fold record. No errors/timeouts occurred in the 65-candidate queue; preflight errors remain in audit.json.

### Mechanism interpretation and next boundary

Best raw ladder, 50/50 allocation with gap 2, gives -16745 versus full touch -19907, but wins only 2/5 pairs. It trades 276598 lots versus 468593, a 41.0% reduction. Worst fold improves from -37261 to -26806; zero penalties in both. More depth can reduce activity and risk without supporting a profitable maker. No tested ladder passes the full criterion or makes positive aggregate PnL. This is a standalone no-alpha probe; no HB8/HB5 transfer or asymmetry test is claimed.
