# r3-20261108-005942z-feature-age — age: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T012750108397Z-7c5ee56b7d47](../runs/20261108T012750108397Z-7c5ee56b7d47/outcome.json) | fs-age-window-long | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166554 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33310.8 | 4441.44 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14565.0; F2: 33737.0; F3: 62139.0; F4: 18502.0; F5: 37611.0 |
| [20261108T012750112524Z-3e5a41c9a9f8](../runs/20261108T012750112524Z-3e5a41c9a9f8/outcome.json) | fs-age-entry-loose | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166954 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33390.8 | 4452.11 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14723.0; F2: 33485.0; F3: 62757.0; F4: 18569.0; F5: 37420.0 |
| [20261108T012750114045Z-ab170cd0ff1c](../runs/20261108T012750114045Z-ab170cd0ff1c/outcome.json) | fs-age-center | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167336 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33467.2 | 4462.29 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14723.0; F2: 33728.0; F3: 62748.0; F4: 18617.0; F5: 37520.0 |
| [20261108T012750119325Z-9e48ff4b63eb](../runs/20261108T012750119325Z-9e48ff4b63eb/outcome.json) | fs-age-window-short | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167207 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33441.4 | 4458.85 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14727.0; F2: 33700.0; F3: 62622.0; F4: 18638.0; F5: 37520.0 |
| [20261108T012821483109Z-b813fab09a4d](../runs/20261108T012821483109Z-b813fab09a4d/outcome.json) | fs-age-entry-strict | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166259 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33251.8 | 4433.57 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14623.0; F2: 33742.0; F3: 62372.0; F4: 18517.0; F5: 37005.0 |
| [20261108T012821851200Z-120fdf34ea7c](../runs/20261108T012821851200Z-120fdf34ea7c/outcome.json) | fs-age-exit-fast | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165881 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33176.2 | 4423.49 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14562.0; F2: 33728.0; F3: 62665.0; F4: 17984.0; F5: 36942.0 |
| [20261108T012822161908Z-8cf202ee4f5a](../runs/20261108T012822161908Z-8cf202ee4f5a/outcome.json) | fs-age-exit-slow | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167286 | 6673 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33457.2 | 4460.96 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14895.0; F2: 33561.0; F3: 63027.0; F4: 18261.0; F5: 37542.0 |
| [20261108T012822201641Z-e691a965b246](../runs/20261108T012822201641Z-e691a965b246/outcome.json) | fs-age-response-less | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166195 | 6553 | 550 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33239 | 4431.87 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14535.0; F2: 33727.0; F3: 62475.0; F4: 18062.0; F5: 37396.0 |
| [20261108T012856402052Z-603afc39cda5](../runs/20261108T012856402052Z-603afc39cda5/outcome.json) | fs-age-response-more | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167581 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33516.2 | 4468.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15262.0; F2: 33676.0; F3: 62723.0; F4: 18531.0; F5: 37389.0 |
| [20261108T012856994122Z-8a7652554632](../runs/20261108T012856994122Z-8a7652554632/outcome.json) | fs-age-control | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165274 | 6614 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33054.8 | 4407.31 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14877.0; F2: 34913.0; F3: 62146.0; F4: 17201.0; F5: 36137.0 |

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

A single age condition has an execution response that can be improved by changing one observable scale, boundary or response strength while preserving the exact joint6 parent.

Feature definition: Event-mean (ask quote age-bid quote age)/(age sum+1000us). Direction is an unproved hypothesis; reversal is the control.

Explicit user authorization after the earlier pressure screen: “focus on each feature one by one, widen it, make it narrower, react more, less”. This opens a new, predeclared sensitivity study; the archived prior result and its failed screen remain unchanged. No claim that this study was independently selected before inspecting Round 3 train.

Protocol: current Round 3 locked train only; five expanding scored windows, initial fraction 0.375, fixed inherited weights available before R3 (`--fit fixed --model-available-us 1`), execution observer enabled. Fresh flat account and cold detector per fold, prefix-rebuilt market/FIFO. No newly fitted transforms, weights or random splits. Full-window warmup is intrinsic to the chosen feature window. The prior train descriptions, pressure labels and strategy outcomes are exposed development evidence. Validation/test stay closed.

Success criterion: >=2% aggregate net PnL gain against the newly replayed exact joint6 parent, >=3/5 positive paired folds, no higher penalty or maximum sampled fold drawdown, and higher aggregate PnL than the feature control. Ten fixed settings; no adaptive grid, combinations or promotion. Present parameter effects against the center as well as the original parent.

## 2. Mechanism and fixed settings

Entry and recovery are inclusive thresholds with hysteresis. Timeout is observed at a callback, followed by 20ms cooldown; no same-rule exit/re-entry. Invalid market book or >1s callback gap resets histories. Directional features cap the threatened side; burst caps both opening sides. Cap response: less permits half the parent opening capacity, center permits only reducing capacity, more additionally pulls existing purely opening-side quotes (sign*inventory>=0); reducing-side queues, IOC/risk code and parent cancellation races remain as documented. Spread response: improve a positive parent target by 0/1/2 ticks, bounded one tick short of the current opposite touch; do not resurrect a parent-pulled quote. Timing placebo delays nondirectional observations by 2s and is not an exposure-matched control.

| Setting | Exact parameters |
| --- | --- |
| center | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| window-short | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 10000}` |
| window-long | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 40000}` |
| entry-loose | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.2, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| entry-strict | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.9, "EXIT": 0.2, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-fast | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.5, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-slow | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-less | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 0, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-more | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 2, "REVERSE": 0, "WINDOW_US": 20000}` |
| control | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "age", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 1, "WINDOW_US": 20000}` |

## 3. Results

<!-- sensitivity-results:begin -->
Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is [165590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [center](../runs/20261108T012750114045Z-ab170cd0ff1c/outcome.json) | 167336 | +1746 | +0 | 4/5 | 500 | 6598 | 23.76 | 3972 | stop |
| [window-short](../runs/20261108T012750119325Z-9e48ff4b63eb/outcome.json) | 167207 | +1617 | -129 | 4/5 | 500 | 6598 | 26.58 | 5437 | stop |
| [window-long](../runs/20261108T012750108397Z-7c5ee56b7d47/outcome.json) | 166554 | +964 | -782 | 2/5 | 500 | 6598 | 19.55 | 2517 | stop |
| [entry-loose](../runs/20261108T012750112524Z-3e5a41c9a9f8/outcome.json) | 166954 | +1364 | -382 | 4/5 | 500 | 6598 | 28.17 | 5567 | stop |
| [entry-strict](../runs/20261108T012821483109Z-b813fab09a4d/outcome.json) | 166259 | +669 | -1077 | 4/5 | 500 | 6598 | 13.92 | 1888 | stop |
| [exit-fast](../runs/20261108T012821851200Z-120fdf34ea7c/outcome.json) | 165881 | +291 | -1455 | 1/5 | 500 | 6598 | 14.38 | 4354 | stop |
| [exit-slow](../runs/20261108T012822161908Z-8cf202ee4f5a/outcome.json) | 167286 | +1696 | -50 | 4/5 | 500 | 6673 | 31.43 | 3800 | stop |
| [response-less](../runs/20261108T012822201641Z-e691a965b246/outcome.json) | 166195 | +605 | -1141 | 3/5 | 550 | 6553 | 23.70 | 3970 | stop |
| [response-more](../runs/20261108T012856402052Z-603afc39cda5/outcome.json) | 167581 | +1991 | +245 | 4/5 | 500 | 6598 | 23.75 | 3973 | stop |
| [control](../runs/20261108T012856994122Z-8a7652554632/outcome.json) | 165274 | -316 | -2062 | 2/5 | 500 | 6614 | 23.75 | 3978 | control |

Best of the nine tested non-control settings: **response-more**, net PnL 167581, +1.202% against joint6, paired deltas [693.0, -61.0, 447.0, 535.0, 377.0]. 0 settings meet the predeclared development screen. Decision: **archive this fixed screen**; no automatic promotion or new grid. There are 10 distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): none. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.

<!-- sensitivity-results:end -->

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all ten fixed settings with identical train folds | Archive this fixed screen; see measured table and control |
