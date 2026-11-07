# R29 fee stress input and output

`fee_stress_summary` is a pure postprocessor. It consumes a fill ledger and the
baseline PnL from the same run, where the engine used explicit fees of zero.
It reports hypothetical fees of 0, 0.1, and 0.5 per filled lot. It does not
replay the tape, infer PnL from fills, or subtract spread a second time.

## Input

The caller supplies:

- `fill_rows`: one mapping per individual match, with `side` set to `buy` or
  `sell` and `filled_lots` set to a positive integer. The quantity is summed
  on both sides; multi-lot matches count once per lot.
- `baseline_pnl`: the existing run's account PnL before any hypothetical fee.
- `engine_explicit_fee_per_lot`: explicit input supplied by the caller. The
  function rejects anything except zero.

The helper's canonical ledger representation is intentionally separate from
the tracker CSV schema.

For the T18 tracker ledger, `analysis.py` now provides that adapter: `side=B/A`
maps to `buy/sell`, and `quantity` maps to `filled_lots`. Its command requires an
explicit `--engine-explicit-fee-per-lot` value, verifies ledger row count against
`outcome.metrics.own_fill_events` and total lots against
`outcome.metrics.traded_volume`, and records the fills/outcome/analyzer hashes.
The T18 task freeze supplies the zero engine fee; the serialized outcome does
not itself contain a fee field.

## Output

The returned JSON-compatible mapping has `schema_version: 1`, engine fee and
baseline values as decimal strings, `match_count`, per-side and total filled
lots, and three `scenarios`. Each scenario records the hypothetical fee per
lot, added fees, PnL delta, and baseline PnL after that fee. No market prices
or spread adjustments are part of this schema.

## D02 contract context

R29 does not consume D02's causal grid. When other consumers join the data,
they should follow the contract's 100 ms as-of grid (`source_time_us <= t`),
with missingness, mid, bid, ask, bid/ask quantity, levels 1–5 depth, cumulative
event OFI, and cumulative market-market signed trade volume. D02's immutable
artifact is expected later; it is not required to prepare this fee-only
postprocessor.
