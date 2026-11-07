# Executable hindsight benchmark

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive as a feasible benchmark; exact maximum unresolved. Created 2026-11-07 UTC.
Branch: `experiments/r1-20261107-122133z-executable-hindsight`.
Parent: [static bound](../r1-20261107-121554z-pnl-bound/README.md).
Baseline: no trading, cash/inventory/PnL/penalty zero.

## 1. Hypothesis

A fixed one-second hindsight IOC policy can earn positive PnL on Round 1 when
every action is executed by the actual simulator. Success requires positive
PnL versus no trading, consistent fill accounting, inventory within +/-100,
and all actual execution/risk/valuation settings retained. Results: not run.

This is an **achievable hindsight lower bound**, never an exact maximum.
The whole tape has already been inspected. No training, tuning, validation or
unseen-data claim is intended; this cannot be a competition submission.

## 2. Proposed mechanism

Replay the untouched tape to collect timestamped market best quotes. At each
actual public callback, look up reference quotes strictly before order arrival
(now + 5 ms) and at arrival + 1 second. Buy toward +100 if that future bid
exceeds the reference arrival ask; sell toward -100 for the converse. Keep the
current position when neither direction qualifies; attempt to flatten when the
lookahead extends beyond EOF. Use one outstanding IOC, account for actual
partial fills, and route every request through the real engine.

Reference quotes guide orders only. The traded replay has its own mutable book;
liquidity consumed by us is not replenished by the reference trace. Simulator
FIFO, 5 ms latency, 20-tick public feed, +/-100 penalty-free band, +/-1000
potential limit, 10,000/second penalty, and final sweep/fallback valuation all
remain active. The policy voluntarily stays within +/-100; it does not optimize
use of the larger penalized band or search all legal maker/IOC policies.

## 3. Actual results

Not run. Use a manual analysis archive because this is an offline, whole-tape
oracle rather than a causal standalone candidate under the split-based runner.
Preserve code/engine identities, original results, parameters and test evidence.


### Measured result — 2026-11-07 UTC

One predetermined configuration, horizon 1 second and position target 100:

| Quantity | No-trading baseline | Hindsight IOC |
| --- | ---: | ---: |
| PnL / cash | 0 | **285,229** |
| Ending inventory | 0 | 0 |
| Breach penalty | 0 | 0 |
| Filled user order IDs | 0 | 2,073 |
| Traded lots | 0 | 195,374 |
| Maximum absolute inventory | 0 | 100 |

6,923 requests, zero rejected orders. End market timestamp 11999.999025 s.
Native reference plus traded replay took 21.0581 seconds on Python 3.13.6.
The CSV hash matches Round 1: `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`.
The reference trace contained 30,990 best-price changes; unchanged quotes need
not be stored. No parameter sweep or learning was performed.

[Original combined result](runs/20261107-hindsight-1s-100/report.json),
[simulator result](runs/20261107-hindsight-1s-100/result.json),
[zero-trading result](runs/20261107-hindsight-1s-100/baseline_result.json),
[command](runs/20261107-hindsight-1s-100/command.txt),
[provenance](runs/20261107-hindsight-1s-100/provenance.json), and
[exact source snapshot](runs/20261107-hindsight-1s-100/source/hindsight_pnl.py).
The snapshot includes the engine, native build inputs, manifest and dependency
lockfile because the active engine/accelerator had other uncommitted work. Its
[engine diff](runs/20261107-hindsight-1s-100/engine.diff) is retained. Those working
files were not modified or committed by this experiment. The native module was
verified active before the full replay; its source hashes match the snapshot.

Five focused tests passed: actual 5 ms fill time and partial liquidity, matching
Python/native results, hard-limit rejection and time-based penalties, private
partial/cancel/reject accounting, arrival before equal-time tape events, and
nonflat terminal inventory valued with the engine's sweep/fallback.
[Tests](../../tests/test_hindsight_pnl.py).

Reuse from the main checkout with an active native build:

```bash
.venv/bin/python hindsight_pnl.py data/round1.csv
# Also accepts data/round1.csv.gz; output always labels this a lower bound.
.venv/bin/python hindsight_pnl.py data/round1.csv.gz --output /tmp/new-hindsight-result.json
```

`--horizon-ms` and `--position` change the heuristic policy only. Engine latency,
public depth and 100/1000/10000 risk settings stay fixed. Positions above 100
therefore incur real penalties; that option has not been measured here.

### Decision and remaining question

The positive-PnL feasibility criterion passed. Retain the reusable calculator;
archive the hypothesis without promoting a trading strategy. **285,229 is a
lower bound on the theoretical maximum**, not an estimate or certificate of that
maximum. Actual execution constraints were enforced in this result; no external
price-path accounting substitutes for fills or final PnL.

An exact maximum across all legal policies still requires an optimizer over
counterfactual book states, resting orders, pending actions and inventory. This
fixed IOC heuristic does not search maker placement, all timing, quantities or
the penalized band. The previous static upper bound applies to flat-ending
policies only. Neither result determines the exact maximum requested by the user.
No competition submission, unseen validation, broad repository test suite or
claim of future profitability is included.
