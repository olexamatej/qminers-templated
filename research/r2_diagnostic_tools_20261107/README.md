# Offline FIFO diagnostics

Decision: **continue** with FIFO attribution on existing complete train-run logs.
**Uncertain / unavailable**: blocked opportunities and midpoint markouts from
`trades.csv` alone. No market replay or economic comparison was run.

Implemented by Dominik Huml / `gpt-6.1-sol` / low, 2026-11-07.
The lead owns live A1/I1/Q1 instrumentation; after the ownership check this task
switched to the complementary FIFO request. No strategy, evaluator or campaign
was edited. Historical context read: `b7cd78e:experiments/r1-20261107-144000z-push-1m/tracks/Z/SUMMARY.md`
and `origin/main:experiments/r2-20261107-183000z-top-three/README.md`.

```bash
python3 research/r2_diagnostic_tools_20261107/analyze.py \
  --trades /path/to/existing/train-run/trades.csv \
  --start-us ACTUAL_ACCOUNT_START_US --end-us ACTUAL_FINAL_ENGINE_TIME_US > /tmp/fifo.json

python3 -m unittest discover -s research/r2_diagnostic_tools_20261107 -p 'test_*.py' -v

python3 research/r2_diagnostic_tools_20261107/analyze.py \
  --trades research/r2_diagnostic_tools_20261107/fixture.csv \
  --start-us 0 --end-us 10000000
```

Use the complete ledger of an account that started flat, not a sliced window
of a continuously running account. Bounds are explicit because the trade file
cannot identify the final engine time or initial inventory. Pending actions can
drain after the last market event. The tool rejects fills outside bounds and
decreasing timestamps, preserving same-time match order. It cannot detect a
truncated ledger whose missing fills happen inside the supplied bounds: reconcile
`final_inventory`, `cash`, distinct IDs and traded lots against that run's result.
This requires no simulator imports, native build, dependencies, services or data
access beyond the supplied file. Do not supply locked validation/test logs.

FIFO matches opposite fills to oldest open lots. A +100→−100 sell of 200 closes
100 long lots and opens 100 short lots. Output retains each matched portion with
entry/exit role, order IDs, holding time and signed price PnL. Remaining lots are
right-censored with age, not scored at an invented closing price. PnL excludes
penalty and fees; it is accounting attribution, not the simulator liquidation
valuation or evidence of economic superiority. Closed-lot turnover counts each
round-trip lot once; traded lots count both opening and closing executions.

Time-weighted inventory uses piecewise constant position between ordered fills
over the explicit account window, including the flat prefix and final tail.
Instantaneous intermediate positions at equal timestamps receive zero time.
Episodes mean exact occupancy of +100 or −100, not the whole region |I|≥100.

## Verified fixture result

Three user matches: buy 100 @10 at 1 s (taker), sell 200 @12 at 3 s
(maker), buy 100 @11 at 6 s (taker); account window 0–10 s.

| Observable | Actual result |
| --- | ---: |
| Long closed lots / FIFO PnL / holding | 100 / +200 / 2 s |
| Short closed lots / FIFO PnL / holding | 100 / +100 / 3 s |
| Final inventory / cash | 0 / +300 |
| Time flat / +100 / −100 | 5 / 2 / 3 s |
| Mean inventory / mean absolute inventory | −10 / 50 |
| Fraction at either exact edge | 0.5 |
| Maker reduce / increase lots | 100 / 100 |
| Cross-zero matches / distinct filled order IDs / traded lots | 1 / 3 / 400 |

Feature verification: four unittest tests passed, including a partial FIFO close,
open-lot censoring, bad windows/order rejection and 100 deterministic generated
histories (seed 20261107). Each history checks cash plus signed open cost basis
equals realized FIFO PnL, inventory conservation, duration conservation, 7× time
scaling and side/price mirroring. The CLI fixture also returned the table above.
These are synthetic accounting checks, not measured R2 trading results.

## Explicit schema gaps / next decision

Schema verified against [TradeLogger](../../simulator/simulator.py#L514) and
[matching and inventory updates](../../simulator/simulator.py#L1167); these source
sections are identical at this checkout and cached `origin/main`.

`trades.csv` gives price, quantity, taker side, participant owners and IDs. Maker
side is opposite taker side. This supports exact role/sign/FIFO attribution.

It does **not** give our resting quantities at a market-only trade. Inventory at
±100 is insufficient to assert a missing quote; pending cancels/orders and live
orders matter. A chronological join with `book_deltas.csv` can reconstruct user
resting quantity, retaining its pre-trade state. DEBUG `run.jsonl` has ordered
trade and public-snapshot records, but a previous public snapshot is only the
last observed state, not necessarily contemporaneous pre-trade state.

It also lacks midpoint prices. The lead's DEBUG logs or ordered book-delta
reconstruction can support 0.1/1/5 s signed entry markouts. Future reference must
be last observation at/before the horizon, excluding own orders, with empty-book,
staleness and tail censoring reported. INFO logs omit public snapshots;
`--no-logs` omits the entire trade ledger. Missing metrics are emitted explicitly
in JSON. No blocked order is assigned hypothetical lost profit.

Lead decision needed: supply an existing allowed train-run complete trade ledger
with exact bounds for FIFO, and decide whether to extend with the ordered delta
join. This checkpoint does not spend another replay to obtain missing fields.
