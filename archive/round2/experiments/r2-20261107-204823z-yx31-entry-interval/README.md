# Yx31 — entry-interval — development grid completed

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
| [20261107T205930901792Z-7546be97e7d9](../runs/20261107T205930901792Z-7546be97e7d9/outcome.json) | r2-20261107-204823z-yx31-entry-interval-off | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10428.2 | 41429 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2085.65 | 278.086 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 10532.0; F2: -25963.0; F3: -8148.77; F4: 11515.0; F5: 22493.0 |
| [20261107T205950812086Z-e95eeca9f7d1](../runs/20261107T205950812086Z-e95eeca9f7d1/outcome.json) | r2-20261107-204823z-yx31-entry-interval-lo-0p6-hi-0p1-min-40 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10142.2 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2028.45 | 270.459 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11493.0; F2: -25759.0; F3: -8923.77; F4: 12045.0; F5: 21287.0 |
| [20261107T205951249508Z-17563fde6a2f](../runs/20261107T205951249508Z-17563fde6a2f/outcome.json) | r2-20261107-204823z-yx31-entry-interval-lo-0p6-hi-0p1-min-70 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10837.2 | 41786 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2167.45 | 288.993 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11664.0; F2: -25714.0; F3: -8910.77; F4: 12065.0; F5: 21733.0 |
| [20261107T205951390893Z-e657bf8c17d8](../runs/20261107T205951390893Z-e657bf8c17d8/outcome.json) | r2-20261107-204823z-yx31-entry-interval-lo-0p9-hi-0p2-min-0 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10910.2 | 41757 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2182.05 | 290.939 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11492.0; F2: -26259.0; F3: -8436.77; F4: 11602.0; F5: 22512.0 |
| [20261107T205952261559Z-370fc33fe507](../runs/20261107T205952261559Z-370fc33fe507/outcome.json) | r2-20261107-204823z-yx31-entry-interval-lo-0p9-hi-0p2-min-40 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10344.2 | 41757 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2068.85 | 275.846 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11109.0; F2: -26211.0; F3: -8650.77; F4: 11574.0; F5: 22523.0 |
| [20261107T210012283400Z-98f5eb8801eb](../runs/20261107T210012283400Z-98f5eb8801eb/outcome.json) | r2-20261107-204823z-yx31-entry-interval-lo-0p9-hi-0p2-min-70 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10084.2 | 41730 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2016.85 | 268.913 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 10879.0; F2: -26315.0; F3: -8637.77; F4: 11398.0; F5: 22760.0 |
| [20261107T210012689799Z-db9ca59b10bb](../runs/20261107T210012689799Z-db9ca59b10bb/outcome.json) | r2-20261107-204823z-yx31-entry-interval-lo-0p3-hi-0p05-min-0 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9236.23 | 41222 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1847.25 | 246.299 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 10865.0; F2: -25337.0; F3: -8508.77; F4: 11503.0; F5: 20714.0 |
| [20261107T210012987968Z-425c63067ea0](../runs/20261107T210012987968Z-425c63067ea0/outcome.json) | r2-20261107-204823z-yx31-entry-interval-lo-0p3-hi-0p05-min-40 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9863.23 | 41270 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1972.65 | 263.019 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11315.0; F2: -25503.0; F3: -8424.77; F4: 11720.0; F5: 20756.0 |
| [20261107T210014063809Z-dba558dfadfa](../runs/20261107T210014063809Z-dba558dfadfa/outcome.json) | r2-20261107-204823z-yx31-entry-interval-lo-0p3-hi-0p05-min-70 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9479.23 | 41270 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1895.85 | 252.779 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 10676.0; F2: -25472.0; F3: -8699.77; F4: 12076.0; F5: 20899.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx31-entry-interval / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Inventory activation threshold changes the value of the existing reducing-side ENTRY rule.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. HB8 ENTRY off plus intervals {[-.6,-.1],[-.9,-.2],[-.3,-.05]} x min abs inventory {0,40,70}; original interval/min0 control reused: nine new configs. Only activate when reducing side and _best differs from touch.

Main new candidate allocation: 9; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Actual remote grid — 2026-11-07T21:03:54.619900+00:00

9 / 9 new configurations completed on Barbora2 cn3. Parent: hb8, run `20261107T205633856166Z-afaa45400868`. Every run is fixed with original pre-R2 weights, except the independently labelled HB25 control outside this grid. Compare accepts all reported parent/HB8/HB5 pairs; source/environment/data/settings/account/plan identities match.

Family verdict: **supported in this development grid**. 3 configurations satisfy the numeric rule; all are public development-selection evidence. Workflow: archive this completed grid; no active promotion or submission. Strict-capacity and ladder results establish only an isolated probe, and still require controlled transfer.

| Config | PnL | Delta parent | Positive pairs | Worst fold | Penalty | Max sampled fold drawdown | Rule pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [lo-0p3-hi-0p05-min-0](../runs/20261107T210012689799Z-db9ca59b10bb/outcome.json) | 9236.23 | -88.00 | 2/5 | -25337.00 | 437.77 | 41222.00 | False |
| [lo-0p3-hi-0p05-min-40](../runs/20261107T210012987968Z-425c63067ea0/outcome.json) | 9863.23 | +539.00 | 2/5 | -25503.00 | 437.77 | 41270.00 | False |
| [lo-0p3-hi-0p05-min-70](../runs/20261107T210014063809Z-dba558dfadfa/outcome.json) | 9479.23 | +155.00 | 4/5 | -25472.00 | 437.77 | 41270.00 | True |
| [lo-0p6-hi-0p1-min-40](../runs/20261107T205950812086Z-e95eeca9f7d1/outcome.json) | 10142.23 | +818.00 | 5/5 | -25759.00 | 437.77 | 41813.00 | True |
| [lo-0p6-hi-0p1-min-70](../runs/20261107T205951249508Z-17563fde6a2f/outcome.json) | 10837.23 | +1513.00 | 5/5 | -25714.00 | 437.77 | 41786.00 | True |
| [lo-0p9-hi-0p2-min-0](../runs/20261107T205951390893Z-e657bf8c17d8/outcome.json) | 10910.23 | +1586.00 | 3/5 | -26259.00 | 437.77 | 41757.00 | False |
| [lo-0p9-hi-0p2-min-40](../runs/20261107T205952261559Z-370fc33fe507/outcome.json) | 10344.23 | +1020.00 | 2/5 | -26211.00 | 437.77 | 41757.00 | False |
| [lo-0p9-hi-0p2-min-70](../runs/20261107T210012283400Z-98f5eb8801eb/outcome.json) | 10084.23 | +760.00 | 2/5 | -26315.00 | 437.77 | 41730.00 | False |
| [off](../runs/20261107T205930901792Z-7546be97e7d9/outcome.json) | 10428.23 | +1104.00 | 2/5 | -25963.00 | 437.77 | 41429.00 | False |

Full params/fold deltas/runtime/RSS/order-type counts/inventory durations and final expert stats: [surface](../../research/yx_20261107/surface.json). Guarded comparisons: [parent](../../research/yx_20261107/comparisons/Yx31-parent.json), [HB8](../../research/yx_20261107/comparisons/Yx31-hb8.json), [HB5](../../research/yx_20261107/comparisons/Yx31-hb5.json). For negative parent PnL, the reported relative gain uses abs(parent); an improved losing probe is not a profitable production strategy. Equality is not a positive paired win. Best-point PnL 10910.23 does not establish a robust parameter plateau; the entire surface is retained.

No causal regime classifier, queue-at-fill, matured markout, callback latency distribution or new coefficient fit was measured here. Such unavailable diagnostics limit the economic explanation. All account/online state resets count; sampled drawdown is the maximum of individual fold curves (peak starts at zero), not a concatenated equity curve. Penalty duration is amount / 10000 per second. LIMIT/IOC counts refer to submission type, not passive/aggressive liquidity roles.

Attribution for all attempts: LufyCZ / gpt-6-astra / xhigh. Exact source/data/environment and actual fit intervals are in every request/source/fold record. No errors/timeouts occurred in the 65-candidate queue; preflight errors remain in audit.json.

### Mechanism interpretation and next boundary

The original interval [-.6,-.1] with minimum inventory 40 and 70 yields +818 and +1513 respectively, both positive in all five pairs with unchanged penalty and improved worst fold. A narrower interval [-.3,-.05] at minimum 70 also passes (+155, 4/5). These are limited support for delaying ENTRY until larger reducing-side inventory. The highest raw PnL (10910.23, interval [-.9,-.2], minimum 0) fails: only 3/5 gains and worse worst fold. Fully disabling ENTRY gains 1104 but also fails the paired/worst-fold rule. No parameter was chosen solely by highest PnL.
