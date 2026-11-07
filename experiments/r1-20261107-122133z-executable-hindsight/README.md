# Executable hindsight benchmark

Status: planned / pending. Created 2026-11-07 UTC.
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
