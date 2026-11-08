# r3-20261108-005942z-feature-microprice — microprice: one-factor lifecycle sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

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

Not run. Decision pending. Runner records will own metrics; retain every setting, failure and source snapshot. No submission.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Fixed ten-setting budget before measurement | Not run |
