# r3-20261108-005942z-feature-momentum — momentum: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T012618967413Z-da200b4b2c7b](../runs/20261108T012618967413Z-da200b4b2c7b/outcome.json) | fs-momentum-entry-loose | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166336 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33267.2 | 4435.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14539.0; F2: 33805.0; F3: 62306.0; F4: 18286.0; F5: 37400.0 |
| [20261108T012618968344Z-60c748a13ecd](../runs/20261108T012618968344Z-60c748a13ecd/outcome.json) | fs-momentum-center | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166336 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33267.2 | 4435.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14539.0; F2: 33805.0; F3: 62306.0; F4: 18286.0; F5: 37400.0 |
| [20261108T012618978720Z-4f9314dd502a](../runs/20261108T012618978720Z-4f9314dd502a/outcome.json) | fs-momentum-window-short | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165977 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33195.4 | 4426.05 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14552.0; F2: 33831.0; F3: 62365.0; F4: 18232.0; F5: 36997.0 |
| [20261108T012618991436Z-6b053b851282](../runs/20261108T012618991436Z-6b053b851282/outcome.json) | fs-momentum-window-long | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167752 | 6689 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33550.4 | 4473.39 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15023.0; F2: 34101.0; F3: 62555.0; F4: 18664.0; F5: 37409.0 |
| [20261108T012649719688Z-7fa1e6b7f447](../runs/20261108T012649719688Z-7fa1e6b7f447/outcome.json) | fs-momentum-entry-strict | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165983 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33196.6 | 4426.21 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14503.0; F2: 33713.0; F3: 62217.0; F4: 18150.0; F5: 37400.0 |
| [20261108T012650130062Z-eb3b9ec5f75d](../runs/20261108T012650130062Z-eb3b9ec5f75d/outcome.json) | fs-momentum-exit-fast | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166336 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33267.2 | 4435.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14539.0; F2: 33805.0; F3: 62306.0; F4: 18286.0; F5: 37400.0 |
| [20261108T012650251666Z-3c868a3b9fec](../runs/20261108T012650251666Z-3c868a3b9fec/outcome.json) | fs-momentum-exit-slow | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168724 | 6488 | 550 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33744.8 | 4499.31 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15962.0; F2: 33787.0; F3: 62801.0; F4: 19051.0; F5: 37123.0 |
| [20261108T012650399916Z-9fc47240f980](../runs/20261108T012650399916Z-9fc47240f980/outcome.json) | fs-momentum-response-less | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165855 | 6784 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33171 | 4422.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14577.0; F2: 33754.0; F3: 62317.0; F4: 18146.0; F5: 37061.0 |
| [20261108T012721766857Z-b9efd5970025](../runs/20261108T012721766857Z-b9efd5970025/outcome.json) | fs-momentum-response-more | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166863 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33372.6 | 4449.68 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15146.0; F2: 33798.0; F3: 62306.0; F4: 18256.0; F5: 37357.0 |
| [20261108T012722076107Z-717460e498f7](../runs/20261108T012722076107Z-717460e498f7/outcome.json) | fs-momentum-control | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167862 | 6654 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33572.4 | 4476.32 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16554.0; F2: 34856.0; F3: 62596.0; F4: 17370.0; F5: 36486.0 |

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

A single momentum condition has an execution response that can be improved by changing one observable scale, boundary or response strength while preserving the exact joint6 parent.

Feature definition: Midpoint change from the last valid observation at/before now-window, in ticks.

Explicit user authorization after the earlier pressure screen: “focus on each feature one by one, widen it, make it narrower, react more, less”. This opens a new, predeclared sensitivity study; the archived prior result and its failed screen remain unchanged. No claim that this study was independently selected before inspecting Round 3 train.

Protocol: current Round 3 locked train only; five expanding scored windows, initial fraction 0.375, fixed inherited weights available before R3 (`--fit fixed --model-available-us 1`), execution observer enabled. Fresh flat account and cold detector per fold, prefix-rebuilt market/FIFO. No newly fitted transforms, weights or random splits. Full-window warmup is intrinsic to the chosen feature window. The prior train descriptions, pressure labels and strategy outcomes are exposed development evidence. Validation/test stay closed.

Success criterion: >=2% aggregate net PnL gain against the newly replayed exact joint6 parent, >=3/5 positive paired folds, no higher penalty or maximum sampled fold drawdown, and higher aggregate PnL than the feature control. Ten fixed settings; no adaptive grid, combinations or promotion. Present parameter effects against the center as well as the original parent.

## 2. Mechanism and fixed settings

Entry and recovery are inclusive thresholds with hysteresis. Timeout is observed at a callback, followed by 20ms cooldown; no same-rule exit/re-entry. Invalid market book or >1s callback gap resets histories. Directional features cap the threatened side; burst caps both opening sides. Cap response: less permits half the parent opening capacity, center permits only reducing capacity, more additionally pulls existing purely opening-side quotes (sign*inventory>=0); reducing-side queues, IOC/risk code and parent cancellation races remain as documented. Spread response: improve a positive parent target by 0/1/2 ticks, bounded one tick short of the current opposite touch; do not resurrect a parent-pulled quote. Timing placebo delays nondirectional observations by 2s and is not an exposure-matched control.

| Setting | Exact parameters |
| --- | --- |
| center | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| window-short | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 50000}` |
| window-long | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 200000}` |
| entry-loose | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.25, "EXIT": 0, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| entry-strict | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 1.0, "EXIT": 0, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| exit-fast | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.25, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| exit-slow | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": -0.25, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| response-less | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 0, "REVERSE": 0, "WINDOW_US": 100000}` |
| response-more | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 2, "REVERSE": 0, "WINDOW_US": 100000}` |
| control | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0, "FEATURE": "momentum", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 1, "WINDOW_US": 100000}` |

## 3. Results

<!-- sensitivity-results:begin -->
Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is [165590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [center](../runs/20261108T012618968344Z-60c748a13ecd/outcome.json) | 166336 | +746 | +0 | 4/5 | 500 | 6598 | 26.87 | 5849 | stop |
| [window-short](../runs/20261108T012618978720Z-4f9314dd502a/outcome.json) | 165977 | +387 | -359 | 3/5 | 500 | 6598 | 17.03 | 7237 | stop |
| [window-long](../runs/20261108T012618991436Z-6b053b851282/outcome.json) | 167752 | +2162 | +1416 | 5/5 | 500 | 6689 | 39.06 | 4610 | stop |
| [entry-loose](../runs/20261108T012618967413Z-da200b4b2c7b/outcome.json) | 166336 | +746 | +0 | 4/5 | 500 | 6598 | 26.87 | 5849 | stop |
| [entry-strict](../runs/20261108T012649719688Z-7fa1e6b7f447/outcome.json) | 165983 | +393 | -353 | 2/5 | 500 | 6598 | 17.84 | 3420 | stop |
| [exit-fast](../runs/20261108T012650130062Z-eb3b9ec5f75d/outcome.json) | 166336 | +746 | +0 | 4/5 | 500 | 6598 | 26.87 | 5849 | stop |
| [exit-slow](../runs/20261108T012650251666Z-3c868a3b9fec/outcome.json) | 168724 | +3134 | +2388 | 5/5 | 550 | 6488 | 58.74 | 3914 | stop |
| [response-less](../runs/20261108T012650399916Z-9fc47240f980/outcome.json) | 165855 | +265 | -481 | 5/5 | 500 | 6784 | 26.87 | 5848 | stop |
| [response-more](../runs/20261108T012721766857Z-b9efd5970025/outcome.json) | 166863 | +1273 | +527 | 5/5 | 500 | 6598 | 26.87 | 5847 | stop |
| [control](../runs/20261108T012722076107Z-717460e498f7/outcome.json) | 167862 | +2272 | +1526 | 3/5 | 250 | 6654 | 26.88 | 5871 | control |

Best of the nine tested non-control settings: **exit-slow**, net PnL 168724, +1.893% against joint6, paired deltas [1393.0, 50.0, 525.0, 1055.0, 111.0]. 0 settings meet the predeclared development screen. Decision: **archive this fixed screen**; no automatic promotion or new grid. There are 8 distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): ['entry-loose', 'exit-fast']. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.

<!-- sensitivity-results:end -->

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all ten fixed settings with identical train folds | Archive this fixed screen; see measured table and control |
