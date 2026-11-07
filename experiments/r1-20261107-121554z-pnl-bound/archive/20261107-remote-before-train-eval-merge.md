# Round 1 hindsight PnL bound

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive (reusable analysis tool). Created 2026-11-07 UTC.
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


### Measured result — 2026-11-07 UTC

Completed / archive as a benchmark, with the reusable script retained at
[`pnl_upper_bound.py`](../../pnl_upper_bound.py). No strategy is promoted.

- **Flat-ending PnL upper bound: 1,543,548,883 ticks × lots.**
- Relaxation pairs 40,926,623 lots (81,853,246 user-side traded lots).
- No-trading baseline is algebraically 0; no simulator baseline run is needed.
- 4,411,336 events, including 2,253,745 inserts, from 0.008661 to
  11999.999025 seconds; 85,338,363 bid lots and 85,265,168 ask lots inserted.
- CSV SHA-256: `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`.
  This matches the briefing's current Round 1 identity.
- Script commit: `300f467`; exact script SHA-256 and input path are in the
  [original JSON result](result.json). Runtime: 8.256650757 seconds; exit 0.
- Python 3.13.6; standard library only. No simulator modules are imported, so
  concurrent uncommitted engine/native-backend changes do not affect this result.
- Four unit tests passed, including 100 seeded small-market exhaustive optima,
  partial volumes, CSV/gzip identity, cancel/IOC relaxation, and malformed inputs.
  [Tests](../../tests/test_pnl_upper_bound.py).
- `experiment.py doctor` returned exit 1 because the catalog still references a
  missing old dataset snapshot `dd4e00e...`; Python/dependency checks passed.
  This standalone whole-tape analysis does not use that catalog or its partitions.

Commands (from the repository root; the measured implementation was run from the
isolated `pnl-bound` worktree with this checkout's absolute data/Python paths):

```bash
.venv/bin/python -m unittest discover -s tests -p test_pnl_upper_bound.py -v
.venv/bin/python pnl_upper_bound.py data/round1.csv.gz --output /tmp/round1-pnl-bound.json
```

Both CSV and gzip are accepted. JSON includes the model, limitations, byte hashes,
counts and timing. `--output` exclusively creates a file to preserve prior results.

### Why this bounds flat-ending simulator PnL

The observed matching code executes at the maker's price. Against a market ask,
our buying price is either that ask's own price (we take) or a price at least as
high (we make). Against a market bid, our selling price is either that bid's price
or a price no higher. Each counterparty's inserted volume can fill us only once;
market-market consumption only reduces available volume. These statements follow
from `ExchangeSimulator._execute_taker` and `_process_market_event` in
[`simulator/simulator.py`](../../simulator/simulator.py).

For a flat-ending strategy, the number bought equals the number sold. Replacing
its fills with their counterparty limits can only increase cash; making every
insert available at once and removing risk costs can only improve that optimum.
For any fixed number of pairs, cheapest asks and highest bids maximize profit.
Their marginal spread is nonincreasing, so pairing stops when it becomes
nonpositive. This is the exact static relaxed optimum and therefore bounds every
flat-ending strategy on a valid tape. It is not a midpoint-variation heuristic.

The actual simulator supports nonzero final inventory and uses an opposite-book
sweep with last-price fallback (`_mark_out_value`), so that broader objective is
**not bounded by the claim above**. Nor is there an attainment proof under the
100/1000 inventory limits, 5 ms action delays, FIFO and counterfactual matching.
All timing and intermediate inventory are deliberately relaxed; the number may
be much larger than any executable PnL. A sharper/exact oracle is future work.
This analysis has inspected the entire Round 1 tape; no unseen-data claim applies.
