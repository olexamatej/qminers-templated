# Round 2: top three carried-over strategies

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-183000z-top-three / 2 |
| Team member / model / reasoning effort | LufyCZ / gpt-6.1-sol / xhigh |
| Branch | `experiments/r2-20261107-183000z-top-three` |
| Created | 2026-11-07 18:31 UTC |
| Parent | [Comparable Round 1 baselines](../r1-20261107-175800z-walk-forward-baselines/RESULTS.cs.md) |
| Baseline / code | [HB5](../../strategies/hybrid_mm_hb5.py), [V](../r1-20261107-175800z-walk-forward-baselines/v.py), [G](../r1-20261107-151500z-take-replace/strategy.py), exact hashes in [active.json](../../strategies/active.json) |
| Decision | pending; no promotion or submission |

## Hypothesis and criterion registered before measurement

The top three strategies in the existing comparable Round 1 train-only ranking are HB5 (262916), V (258573), and G (255385). Their unchanged trading policies may retain positive PnL on Round 2 after causal refitting. HB5 is the baseline; V removes its ENTRY rule, and G is the earlier take-replace policy. This is a transfer comparison, with no parameter search and no policy edits.

Transfer support requires positive aggregate PnL and at least four of five positive folds per strategy. A challenger ranks above HB5 only if its aggregate PnL is higher, it wins at least three paired folds, its total penalty is no higher, and its maximum fold sampled drawdown is no higher. A successful measurement requires 15/15 completed folds under identical data, plan, environment and engine settings; any failure remains recorded. These criteria do not authorize promotion.

## Mechanism and locked protocol

The causal HB25 forecast uses book count/volume imbalance, aggressive trade flow and recent price changes to shift passive quotes. G adds spread-1 take-replace IOC; V adds take gates and online calibration; HB5 additionally enables ENTRY. These mechanisms are supported by the parent Round 1 reports; their Round 2 benefit is unverified at registration.

Use the [Round 2 manifest](../datasets/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.json), public CSV SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Only locked train `[67,3600000000)` microseconds is available for this experiment. Validation `[3600,4800)` seconds and reserved test remain closed. Before this experiment, import checked schema, timestamps and integrity; there were no Round 2 economic results in the main index. Prior team exploration outside these records is not independently audited.

Default `expanding-walk-forward-v1`: initial training fraction 0.375, five equal subsequent evaluation windows, `--fit auto` resolving to `hb25-ols-v1`, seed 0, no additional embargo. For every fold, OLS with an intercept fits the demeaned target on the expanding prefix, without scaling or parameter selection. Target is the 1 s midpoint change from activation at +5 ms to +1.005 s. All actual feature/label intervals must lie inside the fit prefix: nominal history 60 s plus any older last-mid-change dependency. Store exact row ranges, training masks and coefficients in each fold's `fit.json`; store exact time windows in `request.json`.

Every fold resets cash, inventory, orders, features and online calibration. Market-only prefix replay reconstructs the book and FIFO; features warm inside the scored window. Pending user actions drain after its last market row. Native backend, latency 5 ms, public depth 20 ticks, penalty-free inventory +/-100, hard potential-position limit 1000, penalty 10000/s, no fees. Trading policy constants and risk controls remain unchanged and are captured in each immutable candidate/run. Report aggregate PnL, per-fold PnL, PnL/s, penalty, fills/volume and maximum fold sampled drawdown. Aggregate is a sum of five reset accounts, not a continuous replay; sampled drawdown may miss between-sample losses.

## Results and evidence

Not run at registration. Central runner records will retain captured code, data/plan hashes, fits, results, metadata, PnL curves, runtime and failures. Refresh generated views with `python experiment.py catalog --write`.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 18:31 / registration | LufyCZ / gpt-6.1-sol / xhigh | Select HB5, V and G from the prior comparable ranking; lock default expanding evaluation | not run |
