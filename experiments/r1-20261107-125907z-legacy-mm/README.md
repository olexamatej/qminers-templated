# Legacy market maker versus current replenishment on Round 1 train

| Field | Value |
| --- | --- |
| ID / author | r1-20261107-125907z-legacy-mm / LufyCZ + Codex |
| Branch | `experiments/r1-20261107-125907z-legacy-mm` |
| Status / decision | planned / pending |
| Parent | [Current market-maker audit](../r1-20261107-123100z-inventory-mm-audit/README.md), main `62e7727` |
| Baseline | Original untracked `research/baseline_market_maker.py`, preserved in stash `48b59e3`; lot size 100, one order per side, cap 100 |
| Candidate | Current `strategies/inventory_market_maker.py`; lot size 200, up to three orders per side, cap 100 |
| Data | [Locked Round 1](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), train only `[8661,7200000000)` microseconds |

## 1. Hypothesis

The current capacity-replenishing policy earns more train PnL than the original single-order policy by placing newly available same-side capacity without canceling incumbent orders. Both reserve pending and canceling exposure and use the same ±100 inventory cap, zero skew, half-tick edge, and one-tick price improvement.

Success criterion fixed before this experiment: current PnL > original PnL, both breach penalties zero, both runtimes <=900 seconds. This comparison changes both lot size and replenishment; it does not isolate their individual contributions. No tuning, validation, test, submission, or promotion is planned. Existing current-strategy train evidence (+245851) was already read before registration; this is a reproduction and comparison, not an unseen discovery.

## 2. Mechanism

Both strategies read market-owned best bid/ask, quote LIMIT orders around their midpoint, improve the touch by at most one tick without intentionally crossing, and cancel stale quotes. Inventory changes only on private fills. In-flight cancellations retain reserved capacity until termination.

The original sends at most 100 lots and waits for its one order per side to terminate. The current version can send up to 200 lots when reversing inventory and keep up to three same-side orders, filling spare capacity behind incumbents. There is no forecast or directional signal. Adverse selection, stale quotes during 5 ms latency, and nonreactive replay liquidity limit conclusions.

Use the skill's manual evidence workflow so the existing native engine runs without full logs. Preserve exact strategy snapshots, a reproduction script, input/source hashes, Git state, environment, config, original results, PnL curves, runtime, and exit status. Verify the native module and locked train event count, with flat initial account, prefix reconstruction and EOF drain. No simulator changes.

## 3. Results

**not run**. Decision pending. Validation and reserved test remain closed.
