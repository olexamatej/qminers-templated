# Synthetic L2 oracle diagnostic

User explicitly identified `synthetic-data.csv` (10,569 L2 snapshots,359 episodes) and requested a perfect-foresight trading-cap comparison under the same limits. Attribution: olexamatej / gpt-6.1-sol / medium.

These are sampled aggregated books, not Insert/Cancel events. Original IFJ execution PnL is **not identifiable**: individual order births, cancels, aggressor flow, FIFO and intra-second prices are absent. No invented event tape or modified signal is reported as the original strategy's backtest.

Compute an exact hindsight optimum **within a declared snapshot-only taker model**: one net IOC trade per snapshot, visible20-tick per-side depth consumed in price order; fixed book between snapshots implies5ms activation sees the same snapshot; position held until next activation. Episodes are independent, start flat, end valued by an executable visible-depth sweep; no cross-episode trading, no fees. Risk variants: strict+/-100 with zero penalty, and hard+/-1000 with10000/s penalty whenever abs(position)>100. No label columns enter the optimizer.

This is a conditional sampled-book oracle benchmark, not a certified upper bound for an unknown event tape or for maker+taker trading. No fitting or causal trading model is developed. Native simulator cannot replay these inputs, so this is offline arithmetic rather than a simulator backtest. Success: independent small brute-force parity; recovered schedules reconcile cash/penalty/objective exactly; zero-trade0 is feasible.

Results: not run.

## Measured oracle benchmark

Input SHA256: `80b777729006d4d75596984fb5501320e06571f58b9fae5dfc05d4c90675f663`. 10,569 rows,359 independent episode resets,10,210 seconds summed within-episode duration. Do not concatenate episodes or compare the resulting total directly to one100-minute Round2 event tape. Augmented blocks are not independent market observations.

| Snapshot-model position limit | Gross trading result | Penalty | Net oracle PnL | Lots including final sweep |
| --- | ---: | ---: | ---: | ---: |
| +/-100 | 711828 | 0 | **711828** | 368206 |
| +/-1000, same +/-100 free band | 1300240 | 450000 | **850240** | 407834 |

The full risk-limit oracle benefits from45 seconds outside the free band; actual penalty rate stays10000/s. No fees. This is an optimum over one net trade per snapshot under piecewise-constant visible liquidity; absent intra-second market events and passive executions are not modeled. Therefore it is **not a certified upper bound for the real event simulator**, and the original IFJ PnL/capture percentage is unavailable on this input.

Verification:180 randomized transition comparisons to direct enumeration, a known two-book24-tick-lot profit case, and complete recovered trading schedules reconciled to cash-minus-penalty for both limits in all359 episodes. No future label column was used; oracle future access is intentional. CPU runtime about5.4 seconds. Full schedules and totals are in episode-schedules.json and oracle-results.json.

Reproduce on a fresh output directory: `uv run python experiments/r2-20261107-221000z-ifj-stack/synthetic-l2-oracle/oracle.py /path/to/synthetic-data.csv --out /tmp/new-synthetic-oracle`. The original input was not altered or committed. Native IFJ replay requires the generating Insert/Cancel tape or an independently specified event model; reconstructing arbitrary events from these snapshots would change the test.
