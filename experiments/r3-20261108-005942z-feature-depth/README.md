# r3-20261108-005942z-feature-depth — depth: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T011747291145Z-f0e6236bbea5](../runs/20261108T011747291145Z-f0e6236bbea5/outcome.json) | fs-depth-entry-loose | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167950 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33590 | 4478.67 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16253.0; F2: 33681.0; F3: 62581.0; F4: 17940.0; F5: 37495.0 |
| [20261108T011747291313Z-3b8703d7b597](../runs/20261108T011747291313Z-3b8703d7b597/outcome.json) | fs-depth-window-long | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167482 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33496.4 | 4466.19 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16361.0; F2: 33837.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011747293088Z-5f6caa1d5c2d](../runs/20261108T011747293088Z-5f6caa1d5c2d/outcome.json) | fs-depth-center | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167382 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33476.4 | 4463.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16361.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011747298349Z-5c1340062d0c](../runs/20261108T011747298349Z-5c1340062d0c/outcome.json) | fs-depth-window-short | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167382 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33476.4 | 4463.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16361.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011818162911Z-2d09887f9310](../runs/20261108T011818162911Z-2d09887f9310/outcome.json) | fs-depth-entry-strict | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167382 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33476.4 | 4463.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16361.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011819511185Z-b91d3274a0ee](../runs/20261108T011819511185Z-b91d3274a0ee/outcome.json) | fs-depth-exit-fast | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167382 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33476.4 | 4463.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16361.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011821461965Z-6e8c4771a49a](../runs/20261108T011821461965Z-6e8c4771a49a/outcome.json) | fs-depth-response-less | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011821469012Z-7669304bbf57](../runs/20261108T011821469012Z-7669304bbf57/outcome.json) | fs-depth-exit-slow | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167567 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33513.4 | 4468.45 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16361.0; F2: 33737.0; F3: 62461.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011851237106Z-c2e7b0df5552](../runs/20261108T011851237106Z-c2e7b0df5552/outcome.json) | fs-depth-response-more | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168090 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33618 | 4482.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17013.0; F2: 33737.0; F3: 62276.0; F4: 18052.0; F5: 37012.0 |
| [20261108T011851259056Z-05909f58404a](../runs/20261108T011851259056Z-05909f58404a/outcome.json) | fs-depth-control | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165690 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33138 | 4418.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33837.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |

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

A single depth condition has an execution response that can be improved by changing one observable scale, boundary or response strength while preserving the exact joint6 parent.

Feature definition: Event-mean visible 20-tick depth imbalance; no full-book claim.

Explicit user authorization after the earlier pressure screen: “focus on each feature one by one, widen it, make it narrower, react more, less”. This opens a new, predeclared sensitivity study; the archived prior result and its failed screen remain unchanged. No claim that this study was independently selected before inspecting Round 3 train.

Protocol: current Round 3 locked train only; five expanding scored windows, initial fraction 0.375, fixed inherited weights available before R3 (`--fit fixed --model-available-us 1`), execution observer enabled. Fresh flat account and cold detector per fold, prefix-rebuilt market/FIFO. No newly fitted transforms, weights or random splits. Full-window warmup is intrinsic to the chosen feature window. The prior train descriptions, pressure labels and strategy outcomes are exposed development evidence. Validation/test stay closed.

Success criterion: >=2% aggregate net PnL gain against the newly replayed exact joint6 parent, >=3/5 positive paired folds, no higher penalty or maximum sampled fold drawdown, and higher aggregate PnL than the feature control. Ten fixed settings; no adaptive grid, combinations or promotion. Present parameter effects against the center as well as the original parent.

## 2. Mechanism and fixed settings

Entry and recovery are inclusive thresholds with hysteresis. Timeout is observed at a callback, followed by 20ms cooldown; no same-rule exit/re-entry. Invalid market book or >1s callback gap resets histories. Directional features cap the threatened side; burst caps both opening sides. Cap response: less permits half the parent opening capacity, center permits only reducing capacity, more additionally pulls existing purely opening-side quotes (sign*inventory>=0); reducing-side queues, IOC/risk code and parent cancellation races remain as documented. Spread response: improve a positive parent target by 0/1/2 ticks, bounded one tick short of the current opposite touch; do not resurrect a parent-pulled quote. Timing placebo delays nondirectional observations by 2s and is not an exposure-matched control.

| Setting | Exact parameters |
| --- | --- |
| center | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| window-short | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 10000}` |
| window-long | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 40000}` |
| entry-loose | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.2, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| entry-strict | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.9, "EXIT": 0.2, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-fast | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.5, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-slow | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-less | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 0, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-more | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 2, "REVERSE": 0, "WINDOW_US": 20000}` |
| control | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "depth", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 1, "WINDOW_US": 20000}` |

## 3. Results

<!-- sensitivity-results:begin -->
Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is [165590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [center](../runs/20261108T011747293088Z-5f6caa1d5c2d/outcome.json) | 167382 | +1792 | +0 | 1/5 | 500 | 6598 | 4.33 | 319 | stop |
| [window-short](../runs/20261108T011747298349Z-5c1340062d0c/outcome.json) | 167382 | +1792 | +0 | 1/5 | 500 | 6598 | 4.64 | 355 | stop |
| [window-long](../runs/20261108T011747291313Z-3b8703d7b597/outcome.json) | 167482 | +1892 | +100 | 2/5 | 500 | 6598 | 3.96 | 277 | stop |
| [entry-loose](../runs/20261108T011747291145Z-f0e6236bbea5/outcome.json) | 167950 | +2360 | +568 | 3/5 | 500 | 6598 | 11.88 | 878 | stop |
| [entry-strict](../runs/20261108T011818162911Z-2d09887f9310/outcome.json) | 167382 | +1792 | +0 | 1/5 | 500 | 6598 | 0.71 | 69 | stop |
| [exit-fast](../runs/20261108T011819511185Z-b91d3274a0ee/outcome.json) | 167382 | +1792 | +0 | 1/5 | 500 | 6598 | 2.91 | 340 | stop |
| [exit-slow](../runs/20261108T011821469012Z-7669304bbf57/outcome.json) | 167567 | +1977 | +185 | 2/5 | 500 | 6598 | 4.90 | 312 | stop |
| [response-less](../runs/20261108T011821461965Z-6e8c4771a49a/outcome.json) | 165590 | +0 | -1792 | 0/5 | 500 | 6598 | 4.33 | 319 | stop |
| [response-more](../runs/20261108T011851237106Z-c2e7b0df5552/outcome.json) | 168090 | +2500 | +708 | 2/5 | 500 | 6598 | 4.33 | 319 | stop |
| [control](../runs/20261108T011851259056Z-05909f58404a/outcome.json) | 165690 | +100 | -1692 | 1/5 | 500 | 6598 | 4.33 | 319 | control |

Best of the nine tested non-control settings: **response-more**, net PnL 168090, +1.510% against joint6, paired deltas [2444.0, 0.0, 0.0, 56.0, 0.0]. 0 settings meet the predeclared development screen. Decision: **archive this fixed screen**; no automatic promotion or new grid. There are 10 distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): none. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.

<!-- sensitivity-results:end -->

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all ten fixed settings with identical train folds | Archive this fixed screen; see measured table and control |
