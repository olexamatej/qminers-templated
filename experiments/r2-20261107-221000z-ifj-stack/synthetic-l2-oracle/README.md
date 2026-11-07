# Synthetic L2 oracle diagnostic

User explicitly identified `synthetic-data.csv` (10,569 L2 snapshots,359 episodes) and requested a perfect-foresight trading-cap comparison under the same limits. Attribution: olexamatej / gpt-6.1-sol / medium.

These are sampled aggregated books, not Insert/Cancel events. Original IFJ execution PnL is **not identifiable**: individual order births, cancels, aggressor flow, FIFO and intra-second prices are absent. No invented event tape or modified signal is reported as the original strategy's backtest.

Compute an exact hindsight optimum **within a declared snapshot-only taker model**: one net IOC trade per snapshot, visible20-tick per-side depth consumed in price order; fixed book between snapshots implies5ms activation sees the same snapshot; position held until next activation. Episodes are independent, start flat, end valued by an executable visible-depth sweep; no cross-episode trading, no fees. Risk variants: strict+/-100 with zero penalty, and hard+/-1000 with10000/s penalty whenever abs(position)>100. No label columns enter the optimizer.

This is a conditional sampled-book oracle benchmark, not a certified upper bound for an unknown event tape or for maker+taker trading. No fitting or causal trading model is developed. Native simulator cannot replay these inputs, so this is offline arithmetic rather than a simulator backtest. Success: independent small brute-force parity; recovered schedules reconcile cash/penalty/objective exactly; zero-trade0 is feasible.

Results: not run.
