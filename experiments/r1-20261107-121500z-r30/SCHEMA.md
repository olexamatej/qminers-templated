# R30 equity block diagnostic schema

`analysis.py` consumes the tracker's one continuous train run. It does not read the market tape or the D02 feature grid. D02's separate contract remains a 100 ms as-of grid with source time and missingness, mid/bid/ask, top-level quantities, five levels of bid/ask depth, cumulative event OFI and cumulative market-market signed trade volume; its 100 ms, 1 s and 5 s labels must have source times below `7_200_000_000` us.

## Inputs

`pnl.csv` is the tracker's sampled equity curve:

| Column | Meaning |
| --- | --- |
| `timestamp_us` | Absolute event coordinate in microseconds. The first row is the locked train start, `8661`. |
| `elapsed_s` | Seconds since that train start; checked against `timestamp_us`. |
| `pnl` | Cumulative account equity at the sample. The final row carries terminal PnL but is timestamped at the last market event. |

`outcome.json` is required. It must provide `last_market_event_us`, `actual_end_us`, and `metrics.pnl`. The terminal CSV timestamp and value are checked against the outcome. `actual_end_us` is the real post-EOF-drain valuation coordinate; it may be later than the curve timestamp and may extend past the exclusive train end.

`fills.csv` is optional. When supplied, it must contain `timestamp_us,order_id,side,price,quantity,cash,inventory`, with one row per own trade match. `side` is `B` or `A`; cash and inventory are cumulative from the start of this run and are checked row by row. Missing ledger measures are emitted as `null`, never zero.

## Block rules

The fixed wall-clock edges are `[8661, 2_400_000_000, 4_800_000_000, 7_200_000_000]` us. Blocks are half-open at shared boundaries, so a fill exactly on a boundary belongs to the later block. For the first two block endpoints, PnL is the latest recorded value at or before the edge. The final block ends at the actual terminal PnL observation; exposure runs through `actual_end_us`, including pending-order drain and any fill after the split edge. No value or exposure is forward-extended to the nominal split end.

Each block reports start/end PnL and its contribution (`end_pnl - start_pnl`) separately. The diagnostic names the lowest contribution as the worst PnL block. It does not add block outcomes into a purported combined account result. Run it separately for each candidate account; do not combine PnL from runs that reset cash/inventory.

If the fill ledger exists, each block also reports fill-event count, distinct order count, total/buy/sell quantity, starting/ending inventory, peak absolute inventory, time-weighted absolute inventory in lot-seconds, and mean absolute inventory. The final block's exposure includes the EOF drain. The worst exposure block is selected by peak absolute inventory; ties keep the earlier block.

## Output

The JSON document has `schema_version: 1`, fixed `train_interval_us` and `block_edges_us`, a `terminal` object with both curve and actual valuation coordinates, three ordered `blocks`, `worst_pnl_contribution_block`, optional `worst_exposure_block`, and `accounts_summed: false`. Block `fills` is either the metrics object above or `null` when no ledger was supplied.

Example invocation after a real train artifact is supplied:

```bash
python analysis.py --pnl /path/to/run/pnl.csv --outcome /path/to/run/outcome.json \
  --fills /path/to/run/fills.csv --run-id <run-id> --output results.measure.json
```

The CLI adds the run ID, input hashes, and analyzer hash to the result document.
The analysis verifies every fill row's cumulative cash and inventory, then
checks terminal cash/inventory and PnL against the outcome when present.
