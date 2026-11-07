# Round 1 hindsight PnL bound

Status: planned / pending. Created 2026-11-07 UTC.
Branch: `experiments/r1-20261107-121554z-pnl-bound`.
Parent: no prior oracle; baseline is the zero-trading strategy (PnL 0).

## 1. Hypothesis

An offline volume-conserving relaxation can provide a reproducible upper bound
on **flat-ending** strategy PnL without solving counterfactual order-book paths.
Success means agreement with exhaustive tiny examples and a finite result on
Round 1. This is analysis tooling, not a candidate trading strategy or prediction
experiment. The full tape is deliberately inspected; it is not a holdout.

## 2. Mechanism

Every inserted market ask supplies its original volume at its limit price;
every inserted market bid supplies demand at its limit price. Ignore time,
cancels, IOC expiry, market-market consumption, latency, queues, intermediate
inventory and penalties. Match lowest asks with highest bids while profitable.
Each original lot is used at most once. This maximizes cash with zero ending
inventory in the relaxed market, and bounds actual flat-ending PnL: actual buys
cost at least the counterparty ask limit and actual sells receive at most the
counterparty bid limit. Penalties can only lower actual PnL.

This is **not** the exact simulator maximum. Nonzero ending inventory is excluded;
the simulator's sweep/fallback valuation needs separate treatment. No strategy
promotion or submission is intended. No fitting, split selection or sweeps.

## 3. Actual results

Not run. Source/data identity, command, checks and results will be added here.
