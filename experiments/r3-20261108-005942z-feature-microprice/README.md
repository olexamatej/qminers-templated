# r3-20261108-005942z-feature-microprice — microprice: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T011921344640Z-dbb3a045e824](../runs/20261108T011921344640Z-dbb3a045e824/outcome.json) | fs-microprice-window-long | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168247 | 5931 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33649.4 | 4486.59 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15976.0; F2: 34489.0; F3: 62502.0; F4: 18202.0; F5: 37078.0 |
| [20261108T011921345642Z-e01a2dcd7078](../runs/20261108T011921345642Z-e01a2dcd7078/outcome.json) | fs-microprice-center | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168392 | 5931 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33678.4 | 4490.45 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16214.0; F2: 34463.0; F3: 62340.0; F4: 18446.0; F5: 36929.0 |
| [20261108T011921351789Z-70050c236662](../runs/20261108T011921351789Z-70050c236662/outcome.json) | fs-microprice-window-short | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167533 | 5922 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33506.6 | 4467.55 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16188.0; F2: 33693.0; F3: 62438.0; F4: 18243.0; F5: 36971.0 |
| [20261108T011921354958Z-9bf4e426b6e4](../runs/20261108T011921354958Z-9bf4e426b6e4/outcome.json) | fs-microprice-entry-loose | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165146 | 5931 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33029.2 | 4403.89 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13044.0; F2: 34291.0; F3: 62358.0; F4: 18519.0; F5: 36934.0 |
| [20261108T012336373160Z-7c474034381c](../runs/20261108T012336373160Z-7c474034381c/outcome.json) | fs-microprice-response-less | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166664 | 6172 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33332.8 | 4444.37 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14830.0; F2: 34163.0; F3: 62537.0; F4: 18330.0; F5: 36804.0 |
| [20261108T012336375644Z-8ea11b9c516f](../runs/20261108T012336375644Z-8ea11b9c516f/outcome.json) | fs-microprice-exit-fast | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167765 | 6125 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33553 | 4473.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16550.0; F2: 33615.0; F3: 62171.0; F4: 18643.0; F5: 36786.0 |
| [20261108T012336377924Z-4dcc9927f75e](../runs/20261108T012336377924Z-4dcc9927f75e/outcome.json) | fs-microprice-exit-slow | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168324 | 5891 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33664.8 | 4488.64 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16228.0; F2: 34424.0; F3: 62433.0; F4: 17898.0; F5: 37341.0 |
| [20261108T012336385080Z-c3e4c42c74b6](../runs/20261108T012336385080Z-c3e4c42c74b6/outcome.json) | fs-microprice-entry-strict | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168647 | 6568 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33729.4 | 4497.25 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16456.0; F2: 34385.0; F3: 62444.0; F4: 18455.0; F5: 36907.0 |
| [20261108T012412683922Z-0d20fc6812d0](../runs/20261108T012412683922Z-0d20fc6812d0/outcome.json) | fs-microprice-response-more | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 164798 | 5931 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 32959.6 | 4394.61 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13610.0; F2: 34774.0; F3: 62142.0; F4: 17501.0; F5: 36771.0 |
| [20261108T012414088246Z-2fbf9a2fbed1](../runs/20261108T012414088246Z-2fbf9a2fbed1/outcome.json) | fs-microprice-control | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166266 | 6598 | 550 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33253.2 | 4433.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14497.0; F2: 33704.0; F3: 62236.0; F4: 18646.0; F5: 37183.0 |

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

A single microprice condition has an execution response that can be improved by changing one observable scale, boundary or response strength while preserving the exact joint6 parent.

Feature definition: Event-mean queue-weighted microprice minus midpoint, in ticks.

Explicit user authorization after the earlier pressure screen: “focus on each feature one by one, widen it, make it narrower, react more, less”. This opens a new, predeclared sensitivity study; the archived prior result and its failed screen remain unchanged. No claim that this study was independently selected before inspecting Round 3 train.

Protocol: current Round 3 locked train only; five expanding scored windows, initial fraction 0.375, fixed inherited weights available before R3 (`--fit fixed --model-available-us 1`), execution observer enabled. Fresh flat account and cold detector per fold, prefix-rebuilt market/FIFO. No newly fitted transforms, weights or random splits. Full-window warmup is intrinsic to the chosen feature window. The prior train descriptions, pressure labels and strategy outcomes are exposed development evidence. Validation/test stay closed.

Success criterion: >=2% aggregate net PnL gain against the newly replayed exact joint6 parent, >=3/5 positive paired folds, no higher penalty or maximum sampled fold drawdown, and higher aggregate PnL than the feature control. Ten fixed settings; no adaptive grid, combinations or promotion. Present parameter effects against the center as well as the original parent.

## 2. Mechanism and fixed settings

Entry and recovery are inclusive thresholds with hysteresis. Timeout is observed at a callback, followed by 20ms cooldown; no same-rule exit/re-entry. Invalid market book or >1s callback gap resets histories. Directional features cap the threatened side; burst caps both opening sides. Cap response: less permits half the parent opening capacity, center permits only reducing capacity, more additionally pulls existing purely opening-side quotes (sign*inventory>=0); reducing-side queues, IOC/risk code and parent cancellation races remain as documented. Spread response: improve a positive parent target by 0/1/2 ticks, bounded one tick short of the current opposite touch; do not resurrect a parent-pulled quote. Timing placebo delays nondirectional observations by 2s and is not an exposure-matched control.

| Setting | Exact parameters |
| --- | --- |
| center | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.35, "EXIT": 0.1, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| window-short | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.35, "EXIT": 0.1, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 10000}` |
| window-long | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.35, "EXIT": 0.1, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 40000}` |
| entry-loose | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.25, "EXIT": 0.1, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| entry-strict | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.1, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-fast | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.35, "EXIT": 0.25, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-slow | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.35, "EXIT": 0, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-less | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.35, "EXIT": 0.1, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 0, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-more | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.35, "EXIT": 0.1, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 2, "REVERSE": 0, "WINDOW_US": 20000}` |
| control | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.35, "EXIT": 0.1, "FEATURE": "microprice", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 1, "WINDOW_US": 20000}` |

## 3. Results

<!-- sensitivity-results:begin -->
Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is [165590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [center](../runs/20261108T011921345642Z-e01a2dcd7078/outcome.json) | 168392 | +2802 | +0 | 4/5 | 500 | 5931 | 59.26 | 7946 | stop |
| [window-short](../runs/20261108T011921351789Z-70050c236662/outcome.json) | 167533 | +1943 | -859 | 3/5 | 450 | 5922 | 59.89 | 8646 | stop |
| [window-long](../runs/20261108T011921344640Z-dbb3a045e824/outcome.json) | 168247 | +2657 | -145 | 5/5 | 500 | 5931 | 57.26 | 6830 | stop |
| [entry-loose](../runs/20261108T011921354958Z-9bf4e426b6e4/outcome.json) | 165146 | -444 | -3246 | 3/5 | 450 | 5931 | 70.61 | 9319 | stop |
| [entry-strict](../runs/20261108T012336385080Z-c3e4c42c74b6/outcome.json) | 168647 | +3057 | +255 | 4/5 | 500 | 6568 | 19.38 | 3654 | stop |
| [exit-fast](../runs/20261108T012336375644Z-8ea11b9c516f/outcome.json) | 167765 | +2175 | -627 | 2/5 | 500 | 6125 | 51.27 | 8464 | stop |
| [exit-slow](../runs/20261108T012336377924Z-4dcc9927f75e/outcome.json) | 168324 | +2734 | -68 | 4/5 | 500 | 5891 | 64.06 | 7685 | stop |
| [response-less](../runs/20261108T012336373160Z-7c474034381c/outcome.json) | 166664 | +1074 | -1728 | 4/5 | 500 | 6172 | 59.24 | 7931 | stop |
| [response-more](../runs/20261108T012412683922Z-0d20fc6812d0/outcome.json) | 164798 | -792 | -3594 | 1/5 | 300 | 5931 | 59.29 | 7952 | stop |
| [control](../runs/20261108T012414088246Z-2fbf9a2fbed1/outcome.json) | 166266 | +676 | -2126 | 2/5 | 550 | 6598 | 59.23 | 7928 | control |

Best of the nine tested non-control settings: **entry-strict**, net PnL 168647, +1.846% against joint6, paired deltas [1887.0, 648.0, 168.0, 459.0, -105.0]. 0 settings meet the predeclared development screen. Decision: **archive this fixed screen**; no automatic promotion or new grid. There are 10 distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): none. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.

<!-- sensitivity-results:end -->

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all ten fixed settings with identical train folds | Archive this fixed screen; see measured table and control |
