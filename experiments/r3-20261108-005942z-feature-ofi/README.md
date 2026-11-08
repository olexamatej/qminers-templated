# r3-20261108-005942z-feature-ofi — ofi: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T012447266084Z-6868f88517ea](../runs/20261108T012447266084Z-6868f88517ea/outcome.json) | fs-ofi-entry-loose | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168122 | 6497 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33624.4 | 4483.25 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15256.0; F2: 34206.0; F3: 62543.0; F4: 18385.0; F5: 37732.0 |
| [20261108T012447274189Z-1f2ab6aad2a2](../runs/20261108T012447274189Z-1f2ab6aad2a2/outcome.json) | fs-ofi-window-long | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168039 | 6532 | 605.46 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33607.7 | 4481.03 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15365.54; F2: 34129.0; F3: 62835.0; F4: 18515.0; F5: 37194.0 |
| [20261108T012447274302Z-6e6a7101806e](../runs/20261108T012447274302Z-6e6a7101806e/outcome.json) | fs-ofi-center | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168004 | 6497 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33600.8 | 4480.11 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15206.0; F2: 34175.0; F3: 62494.0; F4: 18301.0; F5: 37828.0 |
| [20261108T012447276039Z-d8337a1c609d](../runs/20261108T012447276039Z-d8337a1c609d/outcome.json) | fs-ofi-window-short | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167156 | 6422 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33431.2 | 4457.49 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15078.0; F2: 34012.0; F3: 62408.0; F4: 18211.0; F5: 37447.0 |
| [20261108T012518585750Z-697b513f0cec](../runs/20261108T012518585750Z-697b513f0cec/outcome.json) | fs-ofi-entry-strict | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167919 | 6497 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33583.8 | 4477.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15171.0; F2: 33812.0; F3: 62592.0; F4: 18527.0; F5: 37817.0 |
| [20261108T012518838922Z-81ed9e9cd2f5](../runs/20261108T012518838922Z-81ed9e9cd2f5/outcome.json) | fs-ofi-exit-fast | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167690 | 6422 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33538 | 4471.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15199.0; F2: 34043.0; F3: 62251.0; F4: 18246.0; F5: 37951.0 |
| [20261108T012518861530Z-82090f71872d](../runs/20261108T012518861530Z-82090f71872d/outcome.json) | fs-ofi-exit-slow | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167373 | 6404 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33474.6 | 4463.28 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15593.0; F2: 33856.0; F3: 62499.0; F4: 18406.0; F5: 37019.0 |
| [20261108T012519201021Z-eb9ba313fa87](../runs/20261108T012519201021Z-eb9ba313fa87/outcome.json) | fs-ofi-response-less | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167064 | 6690 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33412.8 | 4455.04 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14929.0; F2: 33904.0; F3: 62484.0; F4: 18286.0; F5: 37461.0 |
| [20261108T012549456347Z-a9398a4da639](../runs/20261108T012549456347Z-a9398a4da639/outcome.json) | fs-ofi-response-more | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165661 | 6686 | 550 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33132.2 | 4417.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15273.0; F2: 33427.0; F3: 62472.0; F4: 17105.0; F5: 37384.0 |
| [20261108T012550651771Z-4d4edade4d94](../runs/20261108T012550651771Z-4d4edade4d94/outcome.json) | fs-ofi-control | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168526 | 6483 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33705.2 | 4494.03 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15729.0; F2: 35124.0; F3: 62885.0; F4: 17166.0; F5: 37622.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Member / model / effort | LufyCZ / gpt-6.1-sol / xhigh (session detected) |
| Round / branch | 3 / `experiments/r3-20261108-005942z-feature-sensitivity`; shared implementation, separate immutable hypothesis |
| Registered | 2026-11-08T01:03:23.823669+00:00, before this study's measurements |
| Parent | [joint6 request](../runs/20261108T004538745514Z-085af8d52af4/request.json), source `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780` |
| Source / budget | [shared study](../r3-20261108-005942z-feature-sensitivity/README.md), [source](../r3-20261108-005942z-feature-sensitivity/strategy.py), ten fixed settings |

## 1. Hypothesis

A single ofi condition has an execution response that can be improved by changing one observable scale, boundary or response strength while preserving the exact joint6 parent.

Feature definition: Trailing sum of best-level OFI divided by current total touch depth.

Explicit user authorization after the earlier pressure screen: “focus on each feature one by one, widen it, make it narrower, react more, less”. This opens a new, predeclared sensitivity study; the archived prior result and its failed screen remain unchanged. No claim that this study was independently selected before inspecting Round 3 train.

Protocol: current Round 3 locked train only; five expanding scored windows, initial fraction 0.375, fixed inherited weights available before R3 (`--fit fixed --model-available-us 1`), execution observer enabled. Fresh flat account and cold detector per fold, prefix-rebuilt market/FIFO. No newly fitted transforms, weights or random splits. Full-window warmup is intrinsic to the chosen feature window. The prior train descriptions, pressure labels and strategy outcomes are exposed development evidence. Validation/test stay closed.

Success criterion: >=2% aggregate net PnL gain against the newly replayed exact joint6 parent, >=3/5 positive paired folds, no higher penalty or maximum sampled fold drawdown, and higher aggregate PnL than the feature control. Ten fixed settings; no adaptive grid, combinations or promotion. Present parameter effects against the center as well as the original parent.

## 2. Mechanism and fixed settings

Entry and recovery are inclusive thresholds with hysteresis. Timeout is observed at a callback, followed by 20ms cooldown; no same-rule exit/re-entry. Invalid market book or >1s callback gap resets histories. Directional features cap the threatened side; burst caps both opening sides. Cap response: less permits half the parent opening capacity, center permits only reducing capacity, more additionally pulls existing purely opening-side quotes (sign*inventory>=0); reducing-side queues, IOC/risk code and parent cancellation races remain as documented. Spread response: improve a positive parent target by 0/1/2 ticks, bounded one tick short of the current opposite touch; do not resurrect a parent-pulled quote. Timing placebo delays nondirectional observations by 2s and is not an exposure-matched control.

| Setting | Exact parameters |
| --- | --- |
| center | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.1, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| window-short | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.1, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 50000}` |
| window-long | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.1, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 200000}` |
| entry-loose | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.25, "EXIT": 0.1, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| entry-strict | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 1.0, "EXIT": 0.1, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| exit-fast | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.25, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| exit-slow | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| response-less | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.1, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 0, "REVERSE": 0, "WINDOW_US": 100000}` |
| response-more | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.1, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 2, "REVERSE": 0, "WINDOW_US": 100000}` |
| control | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.1, "FEATURE": "ofi", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 1, "WINDOW_US": 100000}` |

## 3. Results

<!-- sensitivity-results:begin -->
Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is [165590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [center](../runs/20261108T012447274302Z-6e6a7101806e/outcome.json) | 168004 | +2414 | +0 | 5/5 | 450 | 6497 | 49.71 | 7577 | stop |
| [window-short](../runs/20261108T012447276039Z-d8337a1c609d/outcome.json) | 167156 | +1566 | -848 | 5/5 | 500 | 6422 | 30.68 | 8986 | stop |
| [window-long](../runs/20261108T012447274189Z-1f2ab6aad2a2/outcome.json) | 168039 | +2449 | +35 | 5/5 | 605 | 6532 | 66.57 | 6393 | stop |
| [entry-loose](../runs/20261108T012447266084Z-6868f88517ea/outcome.json) | 168122 | +2532 | +118 | 5/5 | 450 | 6497 | 65.10 | 11718 | stop |
| [entry-strict](../runs/20261108T012518585750Z-697b513f0cec/outcome.json) | 167919 | +2329 | -85 | 5/5 | 500 | 6497 | 31.96 | 4178 | stop |
| [exit-fast](../runs/20261108T012518838922Z-81ed9e9cd2f5/outcome.json) | 167690 | +2100 | -314 | 4/5 | 450 | 6422 | 43.58 | 8444 | stop |
| [exit-slow](../runs/20261108T012518861530Z-82090f71872d/outcome.json) | 167373 | +1783 | -631 | 5/5 | 450 | 6404 | 56.03 | 7057 | stop |
| [response-less](../runs/20261108T012519201021Z-eb9ba313fa87/outcome.json) | 167064 | +1474 | -940 | 5/5 | 500 | 6690 | 49.72 | 7578 | stop |
| [response-more](../runs/20261108T012549456347Z-a9398a4da639/outcome.json) | 165661 | +71 | -2343 | 3/5 | 550 | 6686 | 49.71 | 7579 | stop |
| [control](../runs/20261108T012550651771Z-4d4edade4d94/outcome.json) | 168526 | +2936 | +522 | 4/5 | 450 | 6483 | 49.73 | 7584 | control |

Best of the nine tested non-control settings: **entry-loose**, net PnL 168122, +1.529% against joint6, paired deltas [687.0, 469.0, 267.0, 389.0, 720.0]. 0 settings meet the predeclared development screen. Decision: **archive this fixed screen**; no automatic promotion or new grid. There are 10 distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): none. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.

<!-- sensitivity-results:end -->

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all ten fixed settings with identical train folds | Archive this fixed screen; see measured table and control |
