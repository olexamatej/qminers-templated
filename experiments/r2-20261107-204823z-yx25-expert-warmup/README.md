# Yx25 — expert-warmup — development grid completed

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
| [20261107T205847247124Z-5c443f38ded0](../runs/20261107T205847247124Z-5c443f38ded0/outcome.json) | r2-20261107-204823z-yx25-expert-warmup-warm-15-deadband-0p02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 4836.23 | 41813 | 487.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 967.246 | 128.966 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 6735.0; F2: -25763.0; F3: -8996.77; F4: 11867.0; F5: 20994.0 |
| [20261107T205908331329Z-1c48ca6605b2](../runs/20261107T205908331329Z-1c48ca6605b2/outcome.json) | r2-20261107-204823z-yx25-expert-warmup-warm-15-deadband-0p05 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T205908340219Z-0911a331100e](../runs/20261107T205908340219Z-0911a331100e/outcome.json) | r2-20261107-204823z-yx25-expert-warmup-warm-15-deadband-0p1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 14137.2 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2827.45 | 376.993 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16166.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T205908519569Z-71ed44f4c42c](../runs/20261107T205908519569Z-71ed44f4c42c/outcome.json) | r2-20261107-204823z-yx25-expert-warmup-warm-60-deadband-0p02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 4870.23 | 41813 | 487.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 974.046 | 129.873 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 6735.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20994.0 |
| [20261107T205909545756Z-a105f0bb4a88](../runs/20261107T205909545756Z-a105f0bb4a88/outcome.json) | r2-20261107-204823z-yx25-expert-warmup-warm-60-deadband-0p1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 14137.2 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2827.45 | 376.993 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16166.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T205929487728Z-724c071f352d](../runs/20261107T205929487728Z-724c071f352d/outcome.json) | r2-20261107-204823z-yx25-expert-warmup-warm-180-deadband-0p02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 4706.23 | 41813 | 487.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 941.246 | 125.499 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 6735.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T205929726986Z-8e60a5d09ef6](../runs/20261107T205929726986Z-8e60a5d09ef6/outcome.json) | r2-20261107-204823z-yx25-expert-warmup-warm-180-deadband-0p05 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T205930051534Z-f72d5beb9f00](../runs/20261107T205930051534Z-f72d5beb9f00/outcome.json) | r2-20261107-204823z-yx25-expert-warmup-warm-180-deadband-0p1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 14137.2 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2827.45 | 376.993 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16166.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx25-expert-warmup / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Warm-up and switching deadband alter expert selection early enough to improve execution.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. HB8 warm {15,60,180}s x deadband {.02,.05,.10}; existing (60,.05) control reused: eight new configs. No confidence-based extra variant in this tranche.

Main new candidate allocation: 8; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Actual remote grid — 2026-11-07T21:03:54.619900+00:00

8 / 8 new configurations completed on Barbora2 cn3. Parent: hb8, run `20261107T205633856166Z-afaa45400868`. Every run is fixed with original pre-R2 weights, except the independently labelled HB25 control outside this grid. Compare accepts all reported parent/HB8/HB5 pairs; source/environment/data/settings/account/plan identities match.

Family verdict: **inconclusive mechanism: some PnL gains, no configuration passes the full preregistered criterion**. 0 configurations satisfy the numeric rule; all are public development-selection evidence. Workflow: archive this completed grid; no active promotion or submission. Strict-capacity and ladder results establish only an isolated probe, and still require controlled transfer.

| Config | PnL | Delta parent | Positive pairs | Worst fold | Penalty | Max sampled fold drawdown | Rule pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [warm-15-deadband-0p02](../runs/20261107T205847247124Z-5c443f38ded0/outcome.json) | 4836.23 | -4488.00 | 1/5 | -25763.00 | 487.77 | 41813.00 | False |
| [warm-15-deadband-0p05](../runs/20261107T205908331329Z-1c48ca6605b2/outcome.json) | 9324.23 | +0.00 | 0/5 | -25763.00 | 437.77 | 41813.00 | False |
| [warm-15-deadband-0p1](../runs/20261107T205908340219Z-0911a331100e/outcome.json) | 14137.23 | +4813.00 | 1/5 | -25763.00 | 437.77 | 41813.00 | False |
| [warm-180-deadband-0p02](../runs/20261107T205929487728Z-724c071f352d/outcome.json) | 4706.23 | -4618.00 | 0/5 | -25763.00 | 487.77 | 41813.00 | False |
| [warm-180-deadband-0p05](../runs/20261107T205929726986Z-8e60a5d09ef6/outcome.json) | 9324.23 | +0.00 | 0/5 | -25763.00 | 437.77 | 41813.00 | False |
| [warm-180-deadband-0p1](../runs/20261107T205930051534Z-f72d5beb9f00/outcome.json) | 14137.23 | +4813.00 | 1/5 | -25763.00 | 437.77 | 41813.00 | False |
| [warm-60-deadband-0p02](../runs/20261107T205908519569Z-71ed44f4c42c/outcome.json) | 4870.23 | -4454.00 | 1/5 | -25763.00 | 487.77 | 41813.00 | False |
| [warm-60-deadband-0p1](../runs/20261107T205909545756Z-a105f0bb4a88/outcome.json) | 14137.23 | +4813.00 | 1/5 | -25763.00 | 437.77 | 41813.00 | False |

Full params/fold deltas/runtime/RSS/order-type counts/inventory durations and final expert stats: [surface](../../research/yx_20261107/surface.json). Guarded comparisons: [parent](../../research/yx_20261107/comparisons/Yx25-parent.json), [HB8](../../research/yx_20261107/comparisons/Yx25-hb8.json), [HB5](../../research/yx_20261107/comparisons/Yx25-hb5.json). For negative parent PnL, the reported relative gain uses abs(parent); an improved losing probe is not a profitable production strategy. Equality is not a positive paired win. Best-point PnL 14137.23 does not establish a robust parameter plateau; the entire surface is retained.

No causal regime classifier, queue-at-fill, matured markout, callback latency distribution or new coefficient fit was measured here. Such unavailable diagnostics limit the economic explanation. All account/online state resets count; sampled drawdown is the maximum of individual fold curves (peak starts at zero), not a concatenated equity curve. Penalty duration is amount / 10000 per second. LIMIT/IOC counts refer to submission type, not passive/aggressive liquidity roles.

Attribution for all attempts: LufyCZ / gpt-6-astra / xhigh. Exact source/data/environment and actual fit intervals are in every request/source/fold record. No errors/timeouts occurred in the 65-candidate queue; preflight errors remain in audit.json.

### Mechanism interpretation and next boundary

Deadband .10 gives 14137.23 for every tested warm-up, but the entire +4813 occurs in fold 1; the other four paired deltas are exactly zero. Expert mean weight is zero in all five folds at .10. Warm-up changes at the original deadband .05 are exactly PnL-neutral. Thus the apparent high aggregate is one-fold expert suppression, not a four-fold supported adaptation mechanism; it fails the registered criterion. No broader confidence warm-up grid was measured.
