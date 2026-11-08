# r3-20261108-005942z-feature-spread — spread: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T013113853916Z-88318abc6cd8](../runs/20261108T013113853916Z-88318abc6cd8/outcome.json) | fs-spread-window-long | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 154203 | 10659 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 30840.6 | 4112.08 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13559.0; F2: 34022.0; F3: 53569.0; F4: 18220.0; F5: 34833.0 |
| [20261108T013113881156Z-baad3cca861f](../runs/20261108T013113881156Z-baad3cca861f/outcome.json) | fs-spread-entry-loose | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 154662 | 10659 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 30932.4 | 4124.32 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13430.0; F2: 34079.0; F3: 53573.0; F4: 18172.0; F5: 35408.0 |
| [20261108T013113904686Z-d20c56ab339e](../runs/20261108T013113904686Z-d20c56ab339e/outcome.json) | fs-spread-window-short | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 154693 | 10659 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 30938.6 | 4125.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13431.0; F2: 34079.0; F3: 53573.0; F4: 18172.0; F5: 35438.0 |
| [20261108T013113993911Z-3c63e5c18028](../runs/20261108T013113993911Z-3c63e5c18028/outcome.json) | fs-spread-center | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 154216 | 10659 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 30843.2 | 4112.43 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13559.0; F2: 34079.0; F3: 53573.0; F4: 18172.0; F5: 34833.0 |
| [20261108T013145170486Z-afe610f44f60](../runs/20261108T013145170486Z-afe610f44f60/outcome.json) | fs-spread-entry-strict | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 155035 | 10659 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 31007 | 4134.27 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13551.0; F2: 34142.0; F3: 54071.0; F4: 18362.0; F5: 34909.0 |
| [20261108T013145556687Z-29e6b20884f9](../runs/20261108T013145556687Z-29e6b20884f9/outcome.json) | fs-spread-exit-fast | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 154216 | 10659 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 30843.2 | 4112.43 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13559.0; F2: 34079.0; F3: 53573.0; F4: 18172.0; F5: 34833.0 |
| [20261108T013145723386Z-23672ce79a91](../runs/20261108T013145723386Z-23672ce79a91/outcome.json) | fs-spread-exit-slow | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 152588 | 10853 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 30517.6 | 4069.01 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13336.0; F2: 33776.0; F3: 53236.0; F4: 18005.0; F5: 34235.0 |
| [20261108T013146031662Z-d59ba44f2c21](../runs/20261108T013146031662Z-d59ba44f2c21/outcome.json) | fs-spread-response-less | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T013218210006Z-8803a15f85e4](../runs/20261108T013218210006Z-8803a15f85e4/outcome.json) | fs-spread-response-more | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 148464 | 11323 | 450 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 29692.8 | 3959.04 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12066.0; F2: 33438.0; F3: 52353.0; F4: 17208.0; F5: 33399.0 |
| [20261108T013218681927Z-fb2efb8d7d83](../runs/20261108T013218681927Z-fb2efb8d7d83/outcome.json) | fs-spread-control | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 167463 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33492.6 | 4465.68 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18861.0; F2: 33709.0; F3: 62221.0; F4: 17841.0; F5: 34831.0 |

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

A single spread condition has an execution response that can be improved by changing one observable scale, boundary or response strength while preserving the exact joint6 parent.

Feature definition: Event-mean spread in ticks; improve valid parent quotes inside the current spread, never cross.

Explicit user authorization after the earlier pressure screen: “focus on each feature one by one, widen it, make it narrower, react more, less”. This opens a new, predeclared sensitivity study; the archived prior result and its failed screen remain unchanged. No claim that this study was independently selected before inspecting Round 3 train.

Protocol: current Round 3 locked train only; five expanding scored windows, initial fraction 0.375, fixed inherited weights available before R3 (`--fit fixed --model-available-us 1`), execution observer enabled. Fresh flat account and cold detector per fold, prefix-rebuilt market/FIFO. No newly fitted transforms, weights or random splits. Full-window warmup is intrinsic to the chosen feature window. The prior train descriptions, pressure labels and strategy outcomes are exposed development evidence. Validation/test stay closed.

Success criterion: >=2% aggregate net PnL gain against the newly replayed exact joint6 parent, >=3/5 positive paired folds, no higher penalty or maximum sampled fold drawdown, and higher aggregate PnL than the feature control. Ten fixed settings; no adaptive grid, combinations or promotion. Present parameter effects against the center as well as the original parent.

## 2. Mechanism and fixed settings

Entry and recovery are inclusive thresholds with hysteresis. Timeout is observed at a callback, followed by 20ms cooldown; no same-rule exit/re-entry. Invalid market book or >1s callback gap resets histories. Directional features cap the threatened side; burst caps both opening sides. Cap response: less permits half the parent opening capacity, center permits only reducing capacity, more additionally pulls existing purely opening-side quotes (sign*inventory>=0); reducing-side queues, IOC/risk code and parent cancellation races remain as documented. Spread response: improve a positive parent target by 0/1/2 ticks, bounded one tick short of the current opposite touch; do not resurrect a parent-pulled quote. Timing placebo delays nondirectional observations by 2s and is not an exposure-matched control.

| Setting | Exact parameters |
| --- | --- |
| center | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 3.0, "EXIT": 2.0, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| window-short | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 3.0, "EXIT": 2.0, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 10000}` |
| window-long | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 3.0, "EXIT": 2.0, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 40000}` |
| entry-loose | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 2.5, "EXIT": 2.0, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| entry-strict | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 4.0, "EXIT": 2.0, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-fast | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 3.0, "EXIT": 2.5, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| exit-slow | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 3.0, "EXIT": 1.5, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-less | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 3.0, "EXIT": 2.0, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 0, "REVERSE": 0, "WINDOW_US": 20000}` |
| response-more | `{"DELAY_US": 0, "ENABLED": 1, "ENTER": 3.0, "EXIT": 2.0, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 2, "REVERSE": 0, "WINDOW_US": 20000}` |
| control | `{"DELAY_US": 2000000, "ENABLED": 1, "ENTER": 3.0, "EXIT": 2.0, "FEATURE": "spread", "MAX_ACTIVE_US": 500000, "MIN_VOLUME": 0, "RESPONSE": 1, "REVERSE": 0, "WINDOW_US": 20000}` |

## 3. Results

<!-- sensitivity-results:begin -->
Completed the ten frozen settings on the same five expanding scored windows. These are reset-account sums, not a full-tape PnL. The original joint6 parent is [165590](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json).

| Setting | Net PnL | Δ parent | Δ center | Wins | Penalty | Max fold DD | Active % | Entries | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [center](../runs/20261108T013113993911Z-3c63e5c18028/outcome.json) | 154216 | -11374 | +0 | 2/5 | 450 | 10659 | 4.30 | 962 | stop |
| [window-short](../runs/20261108T013113904686Z-d20c56ab339e/outcome.json) | 154693 | -10897 | +477 | 2/5 | 450 | 10659 | 4.46 | 1287 | stop |
| [window-long](../runs/20261108T013113853916Z-88318abc6cd8/outcome.json) | 154203 | -11387 | -13 | 2/5 | 450 | 10659 | 3.94 | 608 | stop |
| [entry-loose](../runs/20261108T013113881156Z-baad3cca861f/outcome.json) | 154662 | -10928 | +446 | 2/5 | 450 | 10659 | 4.78 | 1233 | stop |
| [entry-strict](../runs/20261108T013145170486Z-afe610f44f60/outcome.json) | 155035 | -10555 | +819 | 2/5 | 450 | 10659 | 1.49 | 184 | stop |
| [exit-fast](../runs/20261108T013145556687Z-29e6b20884f9/outcome.json) | 154216 | -11374 | +0 | 2/5 | 450 | 10659 | 3.94 | 985 | stop |
| [exit-slow](../runs/20261108T013145723386Z-23672ce79a91/outcome.json) | 152588 | -13002 | -1628 | 2/5 | 450 | 10853 | 7.42 | 812 | stop |
| [response-less](../runs/20261108T013146031662Z-d59ba44f2c21/outcome.json) | 165590 | +0 | +11374 | 0/5 | 500 | 6598 | 4.30 | 965 | stop |
| [response-more](../runs/20261108T013218210006Z-8803a15f85e4/outcome.json) | 148464 | -17126 | -5752 | 0/5 | 450 | 11323 | 4.33 | 962 | stop |
| [control](../runs/20261108T013218681927Z-fb2efb8d7d83/outcome.json) | 167463 | +1873 | +13247 | 1/5 | 500 | 6598 | 3.41 | 815 | control |

Best of the nine tested non-control settings: **response-less**, net PnL 165590, +0.000% against joint6, paired deltas [0.0, 0.0, 0.0, 0.0, 0.0]. 0 settings meet the predeclared development screen. Decision: **archive this fixed screen**; no automatic promotion or new grid. There are 10 distinct ordered execution paths among the ten settings. Center-equivalent settings (both action and private-event digests identical in all five folds): none. These are not independent confirmations. Full per-setting parameters, counts, risk failures and run links are in [the shared sensitivity table](../r3-20261108-005942z-feature-sensitivity/sensitivity.json).

Interpretation is within this single-feature family. These settings are not combined with other features or with each other. The largest observed PnL is selected from exposed development data, not a new independent estimate. Event means weight callbacks rather than elapsed time. Active % is detector-state elapsed time between observed callbacks, not executed inventory exposure. Cap changes count tightened capacity computations, pull calls count eligible side calls, and improve calls count changed targets; actual orders/fills are in the runner execution record. The timing control is not activation-matched. Unproven: optimal boundaries, later-round transfer and private-data robustness.

<!-- sensitivity-results:end -->

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all ten fixed settings with identical train folds | Archive this fixed screen; see measured table and control |
