# r3-20261108-005942z-feature-flow — flow: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T011040900887Z-b60fc4e97a3f](../runs/20261108T011040900887Z-b60fc4e97a3f/outcome.json) | fs-flow-center | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166935 | 6398 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33387 | 4451.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14888.0; F2: 34068.0; F3: 62394.0; F4: 18149.0; F5: 37436.0 |
| [20261108T011109317375Z-f7e41684ca3c](../runs/20261108T011109317375Z-f7e41684ca3c/outcome.json) | fs-flow-window-short | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165448 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33089.6 | 4411.95 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14618.0; F2: 33839.0; F3: 62217.0; F4: 17802.0; F5: 36972.0 |
| [20261108T011109332145Z-9be4dcd707c9](../runs/20261108T011109332145Z-9be4dcd707c9/outcome.json) | fs-flow-window-long | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168059 | 6358 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33611.8 | 4481.57 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15527.0; F2: 34049.0; F3: 62491.0; F4: 18414.0; F5: 37578.0 |
| [20261108T011109332403Z-9a00319d001f](../runs/20261108T011109332403Z-9a00319d001f/outcome.json) | fs-flow-entry-loose | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166935 | 6398 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33387 | 4451.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14888.0; F2: 34068.0; F3: 62394.0; F4: 18149.0; F5: 37436.0 |
| [20261108T011109336207Z-6af2d2a47ecb](../runs/20261108T011109336207Z-6af2d2a47ecb/outcome.json) | fs-flow-entry-strict | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166987 | 6398 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33397.4 | 4452.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14924.0; F2: 34068.0; F3: 62410.0; F4: 18149.0; F5: 37436.0 |
| [20261108T011142940361Z-918a606eab8e](../runs/20261108T011142940361Z-918a606eab8e/outcome.json) | fs-flow-exit-fast | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166999 | 6398 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33399.8 | 4453.31 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14888.0; F2: 34032.0; F3: 62509.0; F4: 18134.0; F5: 37436.0 |
| [20261108T011143415182Z-fa2712805b77](../runs/20261108T011143415182Z-fa2712805b77/outcome.json) | fs-flow-exit-slow | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166790 | 6398 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33358 | 4447.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14806.0; F2: 34068.0; F3: 62394.0; F4: 18086.0; F5: 37436.0 |
| [20261108T011143751839Z-b42df168f7c9](../runs/20261108T011143751839Z-b42df168f7c9/outcome.json) | fs-flow-response-less | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166014 | 6684 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33202.8 | 4427.04 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14806.0; F2: 33889.0; F3: 62340.0; F4: 17948.0; F5: 37031.0 |
| [20261108T011144121728Z-7b9d311a497e](../runs/20261108T011144121728Z-7b9d311a497e/outcome.json) | fs-flow-response-more | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 162348 | 6471 | 550 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 32469.6 | 4329.28 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14239.0; F2: 32387.0; F3: 61859.0; F4: 17045.0; F5: 36818.0 |
| [20261108T011545022333Z-d3537335bf8e](../runs/20261108T011545022333Z-d3537335bf8e/outcome.json) | fs-flow-control | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 163879 | 6733 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 32775.8 | 4370.11 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15256.0; F2: 33109.0; F3: 62649.0; F4: 16561.0; F5: 36304.0 |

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

A single flow condition has an execution response that can be improved by changing one observable scale, boundary or response strength while preserving the exact joint6 parent.

Feature definition: Signed matched volume / total matched volume in the trailing window. Positive means buyer pressure.

Explicit user authorization after the earlier pressure screen: “focus on each feature one by one, widen it, make it narrower, react more, less”. This opens a new, predeclared sensitivity study; the archived prior result and its failed screen remain unchanged. No claim that this study was independently selected before inspecting Round 3 train.

Protocol: current Round 3 locked train only; five expanding scored windows, initial fraction 0.375, fixed inherited weights available before R3 (`--fit fixed --model-available-us 1`), execution observer enabled. Fresh flat account and cold detector per fold, prefix-rebuilt market/FIFO. No newly fitted transforms, weights or random splits. Full-window warmup is intrinsic to the chosen feature window. The prior train descriptions, pressure labels and strategy outcomes are exposed development evidence. Validation/test stay closed.

Success criterion: >=2% aggregate net PnL gain against the newly replayed exact joint6 parent, >=3/5 positive paired folds, no higher penalty or maximum sampled fold drawdown, and higher aggregate PnL than the feature control. Ten fixed settings; no adaptive grid, combinations or promotion. Present parameter effects against the center as well as the original parent.

## 2. Mechanism and fixed settings

Entry and recovery are inclusive thresholds with hysteresis. Timeout is observed at a callback, followed by 20ms cooldown; no same-rule exit/re-entry. Invalid market book or >1s callback gap resets histories. Directional features cap the threatened side; burst caps both opening sides. Cap response: less permits half the parent opening capacity, center permits only reducing capacity, more additionally pulls existing purely opening-side quotes (sign*inventory>=0); reducing-side queues, IOC/risk code and parent cancellation races remain as documented. Spread response: improve a positive parent target by 0/1/2 ticks, bounded one tick short of the current opposite touch; do not resurrect a parent-pulled quote. Timing placebo delays nondirectional observations by 2s and is not an exposure-matched control.

| Setting | Exact parameters |
| --- | --- |
| center | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| window-short | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 50000}` |
| window-long | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 200000}` |
| entry-loose | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.2, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| entry-strict | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.9, "EXIT": 0.2, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| exit-fast | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.5, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| exit-slow | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 100000}` |
| response-less | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 0, "REVERSE": 0, "WINDOW_US": 100000}` |
| response-more | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 2, "REVERSE": 0, "WINDOW_US": 100000}` |
| control | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "flow", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 20, "RESPONSE": 1, "REVERSE": 1, "WINDOW_US": 100000}` |

## 3. Results

<!-- sensitivity-results:begin -->
Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is [165590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [center](../runs/20261108T011040900887Z-b60fc4e97a3f/outcome.json) | 166935 | +1345 | +0 | 5/5 | 500 | 6398 | 48.08 | 10039 | stop |
| [window-short](../runs/20261108T011109317375Z-f7e41684ca3c/outcome.json) | 165448 | -142 | -1487 | 2/5 | 500 | 6598 | 30.32 | 12756 | stop |
| [window-long](../runs/20261108T011109332145Z-9be4dcd707c9/outcome.json) | 168059 | +2469 | +1124 | 5/5 | 500 | 6358 | 63.48 | 7174 | stop |
| [entry-loose](../runs/20261108T011109332403Z-9a00319d001f/outcome.json) | 166935 | +1345 | +0 | 5/5 | 500 | 6398 | 49.30 | 10205 | stop |
| [entry-strict](../runs/20261108T011109336207Z-6af2d2a47ecb/outcome.json) | 166987 | +1397 | +52 | 5/5 | 500 | 6398 | 46.29 | 9838 | stop |
| [exit-fast](../runs/20261108T011142940361Z-918a606eab8e/outcome.json) | 166999 | +1409 | +64 | 5/5 | 500 | 6398 | 46.38 | 10164 | stop |
| [exit-slow](../runs/20261108T011143415182Z-fa2712805b77/outcome.json) | 166790 | +1200 | -145 | 5/5 | 500 | 6398 | 49.10 | 9971 | stop |
| [response-less](../runs/20261108T011143751839Z-b42df168f7c9/outcome.json) | 166014 | +424 | -921 | 4/5 | 500 | 6684 | 48.08 | 10036 | stop |
| [response-more](../runs/20261108T011144121728Z-7b9d311a497e/outcome.json) | 162348 | -3242 | -4587 | 0/5 | 550 | 6471 | 48.08 | 10042 | stop |
| [control](../runs/20261108T011545022333Z-d3537335bf8e/outcome.json) | 163879 | -1711 | -3056 | 2/5 | 300 | 6733 | 48.10 | 10039 | control |

Best of the nine tested non-control settings: **window-long**, net PnL 168059, +1.491% against joint6, paired deltas [958.0, 312.0, 215.0, 418.0, 566.0]. 0 settings meet the predeclared development screen. Decision: **archive this fixed screen**; no automatic promotion or new grid. There are 10 distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): none. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.

<!-- sensitivity-results:end -->

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all ten fixed settings with identical train folds | Archive this fixed screen; see measured table and control |
