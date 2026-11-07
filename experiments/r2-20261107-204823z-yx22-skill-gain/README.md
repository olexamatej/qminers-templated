# Yx22 — skill-gain — development grid completed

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
| [20261107T205846893118Z-8e86527d5c03](../runs/20261107T205846893118Z-8e86527d5c03/outcome.json) | r2-20261107-204823z-yx22-skill-gain-tau-60 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -8568.51 | 43397 | 718.51 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1713.7 | -228.494 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 159.49; F2: -29422.0; F3: -9010.0; F4: 11253.0; F5: 18451.0 |
| [20261107T205846903069Z-9b9d0905ab7c](../runs/20261107T205846903069Z-9b9d0905ab7c/outcome.json) | r2-20261107-204823z-yx22-skill-gain-tau-180 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4669.51 | 42740 | 668.51 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -933.902 | -124.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -191.51; F2: -28328.0; F3: -6918.0; F4: 11860.0; F5: 18908.0 |
| [20261107T205847194275Z-0d1b60275f25](../runs/20261107T205847194275Z-0d1b60275f25/outcome.json) | r2-20261107-204823z-yx22-skill-gain-tau-600 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4089.51 | 43023 | 668.51 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -817.902 | -109.054 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -220.51; F2: -28637.0; F3: -7125.0; F4: 12798.0; F5: 19095.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx22-skill-gain / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Existing clipped skill gain improves HB8 without another forecast model.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. HB8 R_SKILL=True, SKILL_TAU {60,180,600}s, three new configs against R_SKILL=False. Gain implementation remains the existing [0,1] slope.

Main new candidate allocation: 3; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Actual remote grid — 2026-11-07T21:03:54.619900+00:00

3 / 3 new configurations completed on Barbora2 cn3. Parent: hb8, run `20261107T205633856166Z-afaa45400868`. Every run is fixed with original pre-R2 weights, except the independently labelled HB25 control outside this grid. Compare accepts all reported parent/HB8/HB5 pairs; source/environment/data/settings/account/plan identities match.

Family verdict: **refuted within tested grid under the preregistered economic criterion**. 0 configurations satisfy the numeric rule; all are public development-selection evidence. Workflow: archive this completed grid; no active promotion or submission. Strict-capacity and ladder results establish only an isolated probe, and still require controlled transfer.

| Config | PnL | Delta parent | Positive pairs | Worst fold | Penalty | Max sampled fold drawdown | Rule pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [tau-180](../runs/20261107T205846903069Z-9b9d0905ab7c/outcome.json) | -4669.51 | -13993.74 | 1/5 | -28328.00 | 668.51 | 42740.00 | False |
| [tau-60](../runs/20261107T205846893118Z-8e86527d5c03/outcome.json) | -8568.51 | -17892.74 | 0/5 | -29422.00 | 718.51 | 43397.00 | False |
| [tau-600](../runs/20261107T205847194275Z-0d1b60275f25/outcome.json) | -4089.51 | -13413.74 | 2/5 | -28637.00 | 668.51 | 43023.00 | False |

Full params/fold deltas/runtime/RSS/order-type counts/inventory durations and final expert stats: [surface](../../research/yx_20261107/surface.json). Guarded comparisons: [parent](../../research/yx_20261107/comparisons/Yx22-parent.json), [HB8](../../research/yx_20261107/comparisons/Yx22-hb8.json), [HB5](../../research/yx_20261107/comparisons/Yx22-hb5.json). For negative parent PnL, the reported relative gain uses abs(parent); an improved losing probe is not a profitable production strategy. Equality is not a positive paired win. Best-point PnL -4089.51 does not establish a robust parameter plateau; the entire surface is retained.

No causal regime classifier, queue-at-fill, matured markout, callback latency distribution or new coefficient fit was measured here. Such unavailable diagnostics limit the economic explanation. All account/online state resets count; sampled drawdown is the maximum of individual fold curves (peak starts at zero), not a concatenated equity curve. Penalty duration is amount / 10000 per second. LIMIT/IOC counts refer to submission type, not passive/aggressive liquidity roles.

Attribution for all attempts: LufyCZ / gpt-6-astra / xhigh. Exact source/data/environment and actual fit intervals are in every request/source/fold record. No errors/timeouts occurred in the 65-candidate queue; preflight errors remain in audit.json.

### Mechanism interpretation and next boundary

All three gain timescales lose against HB8; the least bad, tau 600, has -4089.51 versus +9324.23 and higher penalty 668.51. Its final per-fold gains are approximately .049,.712,.647,.434,.304 and expert mean weights are zero. This supports a negative result for applying the existing clipped gain here. It does not establish that another robust estimator fails, and endpoint statistics cannot identify intrafold switch timing.
