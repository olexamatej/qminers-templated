# Yx20 — fixed-u-mix — development grid completed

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
| [20261107T205825364807Z-df2d54108621](../runs/20261107T205825364807Z-df2d54108621/outcome.json) | r2-20261107-204823z-yx20-fixed-u-mix-mix-0p75 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 13156.9 | 40036 | 362.1 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2631.38 | 350.851 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11048.0; F2: -24355.1; F3: -8386.0; F4: 12598.0; F5: 22252.0 |
| [20261107T205825368531Z-ca39a7a767e8](../runs/20261107T205825368531Z-ca39a7a767e8/outcome.json) | r2-20261107-204823z-yx20-fixed-u-mix-mix-0p25 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10404.4 | 43316.7 | 686.61 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2080.88 | 277.45 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13430.0; F2: -27681.71; F3: -9417.9; F4: 12575.0; F5: 21499.0 |
| [20261107T205825370779Z-3c2232e5c0e0](../runs/20261107T205825370779Z-3c2232e5c0e0/outcome.json) | r2-20261107-204823z-yx20-fixed-u-mix-mix-1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 7420.28 | 39392 | 566.72 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1484.06 | 197.874 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 9010.0; F2: -24740.0; F3: -8121.72; F4: 10427.0; F5: 20845.0 |
| [20261107T205825397717Z-341e76555026](../runs/20261107T205825397717Z-341e76555026/outcome.json) | r2-20261107-204823z-yx20-fixed-u-mix-mix-0 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10816.9 | 43728 | 445.13 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2163.37 | 288.45 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15297.0; F2: -28730.0; F3: -10886.13; F4: 13010.0; F5: 22126.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx20-fixed-u-mix / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

The U blend can improve with a fixed mix other than .5.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. HB8 U_MIX {0,.25,.5,.75,1}; .5 reuses identical HB8 control, four new configs. R remains enabled, so expert selection may mask U. Record actual R/U source and final expert statistics.

Main new candidate allocation: 4; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Actual remote grid — 2026-11-07T21:03:54.619900+00:00

4 / 4 new configurations completed on Barbora2 cn3. Parent: hb8, run `20261107T205633856166Z-afaa45400868`. Every run is fixed with original pre-R2 weights, except the independently labelled HB25 control outside this grid. Compare accepts all reported parent/HB8/HB5 pairs; source/environment/data/settings/account/plan identities match.

Family verdict: **supported in this development grid**. 1 configurations satisfy the numeric rule; all are public development-selection evidence. Workflow: archive this completed grid; no active promotion or submission. Strict-capacity and ladder results establish only an isolated probe, and still require controlled transfer.

| Config | PnL | Delta parent | Positive pairs | Worst fold | Penalty | Max sampled fold drawdown | Rule pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [mix-0](../runs/20261107T205825397717Z-341e76555026/outcome.json) | 10816.87 | +1492.64 | 3/5 | -28730.00 | 445.13 | 43728.00 | False |
| [mix-0p25](../runs/20261107T205825368531Z-ca39a7a767e8/outcome.json) | 10404.39 | +1080.16 | 3/5 | -27681.71 | 686.61 | 43316.71 | False |
| [mix-0p75](../runs/20261107T205825364807Z-df2d54108621/outcome.json) | 13156.90 | +3832.67 | 4/5 | -24355.10 | 362.10 | 40036.00 | True |
| [mix-1](../runs/20261107T205825370779Z-3c2232e5c0e0/outcome.json) | 7420.28 | -1903.95 | 3/5 | -24740.00 | 566.72 | 39392.00 | False |

Full params/fold deltas/runtime/RSS/order-type counts/inventory durations and final expert stats: [surface](../../research/yx_20261107/surface.json). Guarded comparisons: [parent](../../research/yx_20261107/comparisons/Yx20-parent.json), [HB8](../../research/yx_20261107/comparisons/Yx20-hb8.json), [HB5](../../research/yx_20261107/comparisons/Yx20-hb5.json). For negative parent PnL, the reported relative gain uses abs(parent); an improved losing probe is not a profitable production strategy. Equality is not a positive paired win. Best-point PnL 13156.90 does not establish a robust parameter plateau; the entire surface is retained.

No causal regime classifier, queue-at-fill, matured markout, callback latency distribution or new coefficient fit was measured here. Such unavailable diagnostics limit the economic explanation. All account/online state resets count; sampled drawdown is the maximum of individual fold curves (peak starts at zero), not a concatenated equity curve. Penalty duration is amount / 10000 per second. LIMIT/IOC counts refer to submission type, not passive/aggressive liquidity roles.

Attribution for all attempts: LufyCZ / gpt-6-astra / xhigh. Exact source/data/environment and actual fit intervals are in every request/source/fold record. No errors/timeouts occurred in the 65-candidate queue; preflight errors remain in audit.json.

### Mechanism interpretation and next boundary

U_MIX=.75 is the only passing point: 13156.90 versus HB8 9324.23, delta +3832.67 (+41.10% of HB8), positive pairs 4/5, penalty 362.10 versus 437.77, worst fold -24355.10 versus -25763. It remains below unchanged HB5 14498.87 and far below the contextual fixed HB5-R2ref 32702.87. Neighbours .25 and 1 do not pass, so this is not a demonstrated plateau. R mean weight is ~.534 in fold 1 and zero in the other four, which explains why the fixed U experiment is not an independent R ablation. No transfer or independent confirmation was run.
