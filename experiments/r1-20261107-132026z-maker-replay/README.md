# Standard-protocol replay of the 422k market maker

Status: planned / pending. Branch: `experiments/r1-20261107-132026z-maker-replay`.
Created 2026-11-07 UTC. Parent: [market-maker audit](../r1-20261107-123100z-inventory-mm-audit/README.md).

## 1. Hypothesis

The unchanged `strategies/inventory_market_maker.py` (SHA-256
`ff12c8d5a0188d48035c58639262e3065fe068b555269a49efc997820dc3507f`)
will reproduce **245,851 PnL**, zero penalty and ending inventory 49 on the
regular Round 1 train window, versus zero for no trading. This is a requested
reproduction of known evidence, not a new signal or a tuning attempt.

The 422,391 mentioned in chat was a full-file run: cash -580,509 plus ending
inventory 100 marked at 10,029, without penalty. It must not be compared directly
with shorter, cold-start split runs. The docs prescribe ordinary work on train;
validation and reserved test are not part of this reproduction.

## 2. Mechanism and protocol

Freeze the existing maker and template no-trading strategy as new runner
candidates under one hypothesis, seed 0, no parameter changes. Use the locked
Round 1 dataset `362e8208...`, train `[8661,7200000000)` microseconds, actual
native engine, depth 20, 5 ms latency, penalty-free limit 100, potential limit
1000, penalty 10,000/second. Start with a fresh account and preserve EOF drain
and sweep/fallback valuation. Capture native binaries and their build inputs as
explicit local artifacts so the frozen worker uses the verified native backend.
Use the ordinary runner and its comparison/notes, without rewriting any prior
run. Existing code and prior training outcomes have already been inspected.

Success requires exact reproduction of the maker result and a zero baseline,
zero penalties, equal data/engine/settings/environment and consistent fill
ledgers. No new tests, strategy promotion or competition submission are planned.

## 3. Actual results

Not run. Immutable runner IDs and comparison will be recorded here.
