# r3-20261108-005942z-feature-touch — touch: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T011614632992Z-232e1a2a91c8](../runs/20261108T011614632992Z-232e1a2a91c8/outcome.json) | fs-touch-entry-loose | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165163 | 5931 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33032.6 | 4404.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13100.0; F2: 33656.0; F3: 62574.0; F4: 18651.0; F5: 37182.0 |
| [20261108T011614662893Z-9ed1ea1567bf](../runs/20261108T011614662893Z-9ed1ea1567bf/outcome.json) | fs-touch-center | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168388 | 5931 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33677.6 | 4490.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16625.0; F2: 33898.0; F3: 62626.0; F4: 18360.0; F5: 36879.0 |
| [20261108T011614704377Z-f18116deb13f](../runs/20261108T011614704377Z-f18116deb13f/outcome.json) | fs-touch-window-long | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168419 | 5931 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33683.8 | 4491.17 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16279.0; F2: 34803.0; F3: 62286.0; F4: 18070.0; F5: 36981.0 |
| [20261108T011614713578Z-7fc888fdef58](../runs/20261108T011614713578Z-7fc888fdef58/outcome.json) | fs-touch-window-short | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167811 | 5927 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33562.2 | 4474.96 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16433.0; F2: 33919.0; F3: 62415.0; F4: 18258.0; F5: 36786.0 |
| [20261108T011648676390Z-1e05028fd373](../runs/20261108T011648676390Z-1e05028fd373/outcome.json) | fs-touch-entry-strict | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167843 | 6248 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33568.6 | 4475.81 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16051.0; F2: 33533.0; F3: 62532.0; F4: 18751.0; F5: 36976.0 |
| [20261108T011648907753Z-ef596534667a](../runs/20261108T011648907753Z-ef596534667a/outcome.json) | fs-touch-exit-fast | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168241 | 6148 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33648.2 | 4486.43 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16929.0; F2: 33680.0; F3: 62348.0; F4: 18475.0; F5: 36809.0 |
| [20261108T011649536080Z-c02951b8f288](../runs/20261108T011649536080Z-c02951b8f288/outcome.json) | fs-touch-exit-slow | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 168375 | 5891 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33675 | 4490 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16539.0; F2: 34493.0; F3: 62625.0; F4: 17856.0; F5: 36862.0 |
| [20261108T011649649186Z-0b1dd926e6e6](../runs/20261108T011649649186Z-0b1dd926e6e6/outcome.json) | fs-touch-response-less | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166455 | 6175 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33291 | 4438.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15094.0; F2: 33709.0; F3: 62646.0; F4: 18205.0; F5: 36801.0 |
| [20261108T011720118464Z-bb51af3bfd5c](../runs/20261108T011720118464Z-bb51af3bfd5c/outcome.json) | fs-touch-response-more | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165393 | 5931 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33078.6 | 4410.48 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14111.0; F2: 34920.0; F3: 62177.0; F4: 17359.0; F5: 36826.0 |
| [20261108T011720571671Z-cab3e98d7ef2](../runs/20261108T011720571671Z-cab3e98d7ef2/outcome.json) | fs-touch-control | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 166529 | 6598 | 550 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33305.8 | 4440.77 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14757.0; F2: 33575.0; F3: 62254.0; F4: 18599.0; F5: 37344.0 |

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

A single touch condition has an execution response that can be improved by changing one observable scale, boundary or response strength while preserving the exact joint6 parent.

Feature definition: Event-mean best-level (bid lots-ask lots)/(bid lots+ask lots).

Explicit user authorization after the earlier pressure screen: “focus on each feature one by one, widen it, make it narrower, react more, less”. This opens a new, predeclared sensitivity study; the archived prior result and its failed screen remain unchanged. No claim that this study was independently selected before inspecting Round 3 train.

Protocol: current Round 3 locked train only; five expanding scored windows, initial fraction 0.375, fixed inherited weights available before R3 (`--fit fixed --model-available-us 1`), execution observer enabled. Fresh flat account and cold detector per fold, prefix-rebuilt market/FIFO. No newly fitted transforms, weights or random splits. Full-window warmup is intrinsic to the chosen feature window. The prior train descriptions, pressure labels and strategy outcomes are exposed development evidence. Validation/test stay closed.

Success criterion: >=2% aggregate net PnL gain against the newly replayed exact joint6 parent, >=3/5 positive paired folds, no higher penalty or maximum sampled fold drawdown, and higher aggregate PnL than the feature control. Ten fixed settings; no adaptive grid, combinations or promotion. Present parameter effects against the center as well as the original parent.

## 2. Mechanism and fixed settings

Entry and recovery are inclusive thresholds with hysteresis. Timeout is observed at a callback, followed by 20ms cooldown; no same-rule exit/re-entry. Invalid market book or >1s callback gap resets histories. Directional features cap the threatened side; burst caps both opening sides. Cap response: less permits half the parent opening capacity, center permits only reducing capacity, more additionally pulls existing purely opening-side quotes (sign*inventory>=0); reducing-side queues, IOC/risk code and parent cancellation races remain as documented. Spread response: improve a positive parent target by 0/1/2 ticks, bounded one tick short of the current opposite touch; do not resurrect a parent-pulled quote. Timing placebo delays nondirectional observations by 2s and is not an exposure-matched control.

| Setting | Exact parameters |
| --- | --- |
| center | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| window-short | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 10000}` |
| window-long | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 40000}` |
| entry-loose | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.5, "EXIT": 0.2, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| entry-strict | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.9, "EXIT": 0.2, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-fast | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.5, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-slow | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-less | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 0, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-more | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 2, "REVERSE": 0, "WINDOW_US": 20000}` |
| control | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 0.7, "EXIT": 0.2, "FEATURE": "touch", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 1, "WINDOW_US": 20000}` |

## 3. Results

<!-- sensitivity-results:begin -->
Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is [165590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [center](../runs/20261108T011614662893Z-9ed1ea1567bf/outcome.json) | 168388 | +2798 | +0 | 4/5 | 500 | 5931 | 53.46 | 6909 | stop |
| [window-short](../runs/20261108T011614713578Z-7fc888fdef58/outcome.json) | 167811 | +2221 | -577 | 4/5 | 500 | 5927 | 54.35 | 7559 | stop |
| [window-long](../runs/20261108T011614704377Z-f18116deb13f/outcome.json) | 168419 | +2829 | +31 | 4/5 | 500 | 5931 | 50.95 | 5884 | stop |
| [entry-loose](../runs/20261108T011614632992Z-232e1a2a91c8/outcome.json) | 165163 | -427 | -3225 | 3/5 | 500 | 5931 | 66.65 | 8642 | stop |
| [entry-strict](../runs/20261108T011648676390Z-1e05028fd373/outcome.json) | 167843 | +2253 | -545 | 3/5 | 500 | 6248 | 32.19 | 4151 | stop |
| [exit-fast](../runs/20261108T011648907753Z-ef596534667a/outcome.json) | 168241 | +2651 | -147 | 3/5 | 500 | 6148 | 44.57 | 7377 | stop |
| [exit-slow](../runs/20261108T011649536080Z-c02951b8f288/outcome.json) | 168375 | +2785 | -13 | 3/5 | 500 | 5891 | 58.97 | 6670 | stop |
| [response-less](../runs/20261108T011649649186Z-0b1dd926e6e6/outcome.json) | 166455 | +865 | -1933 | 3/5 | 500 | 6175 | 53.46 | 6896 | stop |
| [response-more](../runs/20261108T011720118464Z-bb51af3bfd5c/outcome.json) | 165393 | -197 | -2995 | 1/5 | 300 | 5931 | 53.47 | 6910 | stop |
| [control](../runs/20261108T011720571671Z-cab3e98d7ef2/outcome.json) | 166529 | +939 | -1859 | 3/5 | 550 | 6598 | 53.47 | 6895 | control |

Best of the nine tested non-control settings: **window-long**, net PnL 168419, +1.708% against joint6, paired deltas [1710.0, 1066.0, 10.0, 74.0, -31.0]. 0 settings meet the predeclared development screen. Decision: **archive this fixed screen**; no automatic promotion or new grid. There are 10 distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): none. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.

<!-- sensitivity-results:end -->

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all ten fixed settings with identical train folds | Archive this fixed screen; see measured table and control |
