# Yx13 — edge-sizing — development grid completed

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
| [20261107T210036117823Z-28bf90398d14](../runs/20261107T210036117823Z-28bf90398d14/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-1-cap-50-width-0p4 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -17940 | 44475 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3588 | -478.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11006.0; F2: -35575.0; F3: -16460.0; F4: 8888.0; F5: 14201.0 |
| [20261107T210036119097Z-4a6a90cb5875](../runs/20261107T210036119097Z-4a6a90cb5875/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-1-cap-50-width-0p2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -16656 | 44386 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3331.2 | -444.16 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11326.0; F2: -35067.0; F3: -16206.0; F4: 9044.0; F5: 14247.0 |
| [20261107T210041608718Z-557fa52cfefb](../runs/20261107T210041608718Z-557fa52cfefb/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-1-cap-100-width-0p2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -13942 | 44258 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2788.4 | -371.787 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11838.0; F2: -34102.0; F3: -15337.0; F4: 9353.0; F5: 14306.0 |
| [20261107T210041937727Z-d4fc767308bf](../runs/20261107T210041937727Z-d4fc767308bf/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-1-cap-100-width-0p4 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -16155 | 44370 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3231 | -430.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11356.0; F2: -34841.0; F3: -15934.0; F4: 9054.0; F5: 14210.0 |
| [20261107T210049136155Z-c1a0dab40dee](../runs/20261107T210049136155Z-c1a0dab40dee/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-1-cap-200-width-0p2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -11408 | 44191 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2281.6 | -304.213 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12313.0; F2: -33458.0; F3: -14516.0; F4: 9862.0; F5: 14391.0 |
| [20261107T210049206300Z-177b0a53ab50](../runs/20261107T210049206300Z-177b0a53ab50/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-1-cap-200-width-0p4 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -13718 | 44225 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2743.6 | -365.813 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11838.0; F2: -34038.0; F3: -15329.0; F4: 9505.0; F5: 14306.0 |
| [20261107T210053634856Z-212b54dc07ea](../runs/20261107T210053634856Z-212b54dc07ea/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-2-cap-50-width-0p2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -15014 | 44295 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3002.8 | -400.373 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11541.0; F2: -34405.0; F3: -15722.0; F4: 9263.0; F5: 14309.0 |
| [20261107T210054078730Z-9754aa9ed4a6](../runs/20261107T210054078730Z-9754aa9ed4a6/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-2-cap-50-width-0p4 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -15685 | 44270 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -3137 | -418.267 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11366.0; F2: -34625.0; F3: -15848.0; F4: 9138.0; F5: 14284.0 |
| [20261107T210100752377Z-362ca7cceb80](../runs/20261107T210100752377Z-362ca7cceb80/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-2-cap-100-width-0p2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -11244 | 44172 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2248.8 | -299.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12472.0; F2: -33290.0; F3: -14529.0; F4: 9703.0; F5: 14400.0 |
| [20261107T210100753182Z-accce301321d](../runs/20261107T210100753182Z-accce301321d/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-2-cap-100-width-0p4 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -12168 | 44122 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2433.6 | -324.48 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12119.0; F2: -33339.0; F3: -14770.0; F4: 9472.0; F5: 14350.0 |
| [20261107T210104848413Z-97e34e2a93c2](../runs/20261107T210104848413Z-97e34e2a93c2/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-2-cap-200-width-0p2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -6784 | 43708 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1356.8 | -180.907 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13425.0; F2: -31470.0; F3: -13722.0; F4: 10360.0; F5: 14623.0 |
| [20261107T210105242538Z-d2679c69dfdf](../runs/20261107T210105242538Z-d2679c69dfdf/outcome.json) | r2-20261107-204823z-yx13-edge-sizing-mode-2-cap-200-width-0p4 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -7744 | 43666 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1548.8 | -206.507 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12671.0; F2: -31577.0; F3: -13844.0; F4: 10387.0; F5: 14619.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx13-edge-sizing / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Edge-sensitive IOC size increases surplus against identical strict-capacity constant sizing.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. Linear or two-step piecewise ramp, cap {50,100,200}, width {.2,.4}: 12. Parent HB5 with OVERSUB=False, TAKE_OVERSUB=False, TAKE_CANCEL=True for every variant and its control. Gate/calibration fixed. Economic probe, not HB8 promotion.

Main new candidate allocation: 12; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Actual remote grid — 2026-11-07T21:03:54.619900+00:00

12 / 12 new configurations completed on Barbora2 cn3. Parent: hb5-strict, run `20261107T205654440473Z-00eb8c0d2f65`. Every run is fixed with original pre-R2 weights, except the independently labelled HB25 control outside this grid. Compare accepts all reported parent/HB8/HB5 pairs; source/environment/data/settings/account/plan identities match.

Family verdict: **refuted within tested grid under the preregistered economic criterion**. 0 configurations satisfy the numeric rule; all are public development-selection evidence. Workflow: archive this completed grid; no active promotion or submission. Strict-capacity and ladder results establish only an isolated probe, and still require controlled transfer.

| Config | PnL | Delta parent | Positive pairs | Worst fold | Penalty | Max sampled fold drawdown | Rule pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [mode-1-cap-100-width-0p2](../runs/20261107T210041608718Z-557fa52cfefb/outcome.json) | -13942.00 | -9502.00 | 0/5 | -34102.00 | 0.00 | 44258.00 | False |
| [mode-1-cap-100-width-0p4](../runs/20261107T210041937727Z-d4fc767308bf/outcome.json) | -16155.00 | -11715.00 | 0/5 | -34841.00 | 0.00 | 44370.00 | False |
| [mode-1-cap-200-width-0p2](../runs/20261107T210049136155Z-c1a0dab40dee/outcome.json) | -11408.00 | -6968.00 | 0/5 | -33458.00 | 0.00 | 44191.00 | False |
| [mode-1-cap-200-width-0p4](../runs/20261107T210049206300Z-177b0a53ab50/outcome.json) | -13718.00 | -9278.00 | 0/5 | -34038.00 | 0.00 | 44225.00 | False |
| [mode-1-cap-50-width-0p2](../runs/20261107T210036119097Z-4a6a90cb5875/outcome.json) | -16656.00 | -12216.00 | 0/5 | -35067.00 | 0.00 | 44386.00 | False |
| [mode-1-cap-50-width-0p4](../runs/20261107T210036117823Z-28bf90398d14/outcome.json) | -17940.00 | -13500.00 | 0/5 | -35575.00 | 0.00 | 44475.00 | False |
| [mode-2-cap-100-width-0p2](../runs/20261107T210100752377Z-362ca7cceb80/outcome.json) | -11244.00 | -6804.00 | 0/5 | -33290.00 | 0.00 | 44172.00 | False |
| [mode-2-cap-100-width-0p4](../runs/20261107T210100753182Z-accce301321d/outcome.json) | -12168.00 | -7728.00 | 0/5 | -33339.00 | 0.00 | 44122.00 | False |
| [mode-2-cap-200-width-0p2](../runs/20261107T210104848413Z-97e34e2a93c2/outcome.json) | -6784.00 | -2344.00 | 0/5 | -31470.00 | 0.00 | 43708.00 | False |
| [mode-2-cap-200-width-0p4](../runs/20261107T210105242538Z-d2679c69dfdf/outcome.json) | -7744.00 | -3304.00 | 0/5 | -31577.00 | 0.00 | 43666.00 | False |
| [mode-2-cap-50-width-0p2](../runs/20261107T210053634856Z-212b54dc07ea/outcome.json) | -15014.00 | -10574.00 | 0/5 | -34405.00 | 0.00 | 44295.00 | False |
| [mode-2-cap-50-width-0p4](../runs/20261107T210054078730Z-9754aa9ed4a6/outcome.json) | -15685.00 | -11245.00 | 0/5 | -34625.00 | 0.00 | 44270.00 | False |

Full params/fold deltas/runtime/RSS/order-type counts/inventory durations and final expert stats: [surface](../../research/yx_20261107/surface.json). Guarded comparisons: [parent](../../research/yx_20261107/comparisons/Yx13-parent.json), [HB8](../../research/yx_20261107/comparisons/Yx13-hb8.json), [HB5](../../research/yx_20261107/comparisons/Yx13-hb5.json). For negative parent PnL, the reported relative gain uses abs(parent); an improved losing probe is not a profitable production strategy. Equality is not a positive paired win. Best-point PnL -6784.00 does not establish a robust parameter plateau; the entire surface is retained.

No causal regime classifier, queue-at-fill, matured markout, callback latency distribution or new coefficient fit was measured here. Such unavailable diagnostics limit the economic explanation. All account/online state resets count; sampled drawdown is the maximum of individual fold curves (peak starts at zero), not a concatenated equity curve. Penalty duration is amount / 10000 per second. LIMIT/IOC counts refer to submission type, not passive/aggressive liquidity roles.

Attribution for all attempts: LufyCZ / gpt-6-astra / xhigh. Exact source/data/environment and actual fit intervals are in every request/source/fold record. No errors/timeouts occurred in the 65-candidate queue; preflight errors remain in audit.json.

### Mechanism interpretation and next boundary

Every one of the 12 edge-sizing configurations loses in all five paired folds. Best two-step sizing (cap 200, width .2) gives -6784 against constant-size strict HB5 -4440; the paired deltas are -594, -1134, -322, -89, -205. Both have zero penalty. Best variant trades 422709 lots versus 430024 in the control. This directly rejects the tested ramp within this controller; it does not reject all sizing on another execution policy. The remaining residual is observable as requested minus filled IOC lots, not a guaranteed missed-profit counterfactual.
