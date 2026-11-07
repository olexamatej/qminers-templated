# Qminers Arena — Agent Essentials

Default briefing for agents. Read only task-relevant sections of [CORE_KNOWLEDGE.md](CORE_KNOWLEDGE.md) when more detail is needed. Research workflow and Git/team rules are in [AGENTS.md](AGENTS.md).

## Market and execution

- One anonymized instrument. Integer prices in ticks; positive integer order sizes in lots.
- Input is plain CSV: `Time,Operation,OrderId,Side,Volume,Price,Lifespan`. `Time` is seconds; internal/API timestamps are microseconds. `Insert` adds an order; `Cancel` removes its ID. `B` = buy, `A` = sell; `G` = LIMIT, `F` = IOC. Preserve row order.
- Price-time/FIFO matching at the resting maker's price. LIMIT residuals rest; IOC residuals cancel. No fees or self-trading. Our orders affect the shared book; future tape does not react to us.
- Send/cancel/modify all take **5 ms**. Due user actions execute before the next market row, then that row executes, then the public callback runs. Private events use internal activation time; pending actions also run after the last row.
- Public snapshots contain **individual orders within 20 ticks per side**, best first, including our orders (`owner='user'`). Aggregate by price for L2 features; handle empty sides. Order IDs are not participant identities.
- `trades` contains all matches since the previous public callback. `Trade.book_side='ask'` means aggressive buying; `'bid'` means aggressive selling.

## Strategy and risk

- One `.py` file, one `BaseStrategy` subclass, constructor without required arguments; call `super().__init__()` in a custom constructor.
- Implement `on_order_book_change(snapshot, trades)` and `on_private_order_update(event)`. Use `send_order(OrderRequest(side=..., price=..., quantity=..., order_type=...))`, `cancel_order(id)`, `modify_order(id, new_quantity)`, and `now_us()`.
- Send returns an ID immediately; acceptance/fills arrive later. Update inventory from private fills exactly once. Track remaining and in-flight orders; a sent cancel is still live until confirmed. Modify only reduces size and preserves queue priority.
- **Penalty-free inventory: −100 through +100.** Outside this band: **10 000 per second** for the exact duration. New orders are rejected if `abs(I + s*(R + q)) > 1000`, where `R` is same-side resting user quantity and `s` is +1 buy/−1 sell. Reserve capacity for pending orders too.
- **PnL = cash + inventory markout − penalty.** Markout sweeps opposite-side market liquidity, excluding our orders; it is not midpoint valuation. Final inventory is valued rather than automatically closed.

## Run and validate

- New experiments default to [expanding walk-forward](experiments/WALK_FORWARD.cs.md): `uv run python experiment.py run --config <published candidate>`. Read [key findings](experiments/KEY_FINDINGS.cs.md) and `strategies/active.json` first. Explicit `--split` is legacy reproduction/confirmation. Historical full/split/CV PnL is not comparable to the new protocol.

```bash
uv sync
# Decompress .csv.gz before use; retain the original archive.
uv run exchange-simulator --strategy strategies/<name>.py \
  --backtest data/<file>.csv --log-dir logs/<unique-run> --no-logs --progress
```

- CLI supplies the competition's 5 ms/20-tick/100/1000/10 000 settings. Direct `SimulationConfig()` use requires explicit risk limits and penalty.
- `--no-logs` retains `metadata.json`, `result.json`, and `pnl.csv`. Omit it for explorer diagnostics. `fills` counts distinct filled user order IDs, not individual matches.
- For strategy experiments, follow [the experiment index](experiments/README.md) and the workflow in `AGENTS.md` before implementation/runs. Use identical data/settings for baselines; record code/data identity and actual outcomes.
- Validate chronologically with causal features and train-only fitting. Reconstruct the book from the prefix at split boundaries. Public/sample results are development evidence; private data determines competition scores.
- Current input: `data/round1.csv.gz`, supplied by Matyas as `~/Downloads/round1.csv` on November 7, 2026; plain CSV SHA-256 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, 4,411,336 events. Import/locking inspected metadata and integrity only. **Round 1 splits are locked:** train `[0.008661,7200)`, validation `[7200,9600)`, reserved test `[9600,11999.999026)` seconds. Follow [Round 1 rules/manifest](experiments/ROUND1_SPLITS.cs.md); no new full-tape price analysis/backtest. **Prior full-tape access is now verified** from same-hash historical receipts in `c7aeb3f`; the tail is not an untouched holdout despite the immutable manifest's original `uninspected` declaration. See [exposure audit](research/experiment_alignment_20261107/exposure-audit.json). Keep boundaries and historical records; independent holdout claims require new data. Old sample research/splits apply only to the previous hash.

**Later access disclosure:** archived whole-tape hindsight reports exist for the same Round 1 hash; team-wide unseen validation/test status is not certified. Keep the locked boundaries and do not open the suffix for ordinary research. Read the [source-backed discrepancy](CORE_KNOWLEDGE.md#current-data--round-1-november-7-2026) before making holdout claims or final selections.

## Choosing training protocols

- Shared evaluator: expanding (default), rolling walk-forward (`--training-method rolling`), or supplementary purged K-fold (`--training-method purged-kfold`). Inspect with `--plan-only`; all remain inside the registered `train` segment. [Training guide](experiments/TRAINING.cs.md) explains flags, fit adapters, purging, embargo and comparable baselines. Changing the method does not open validation/test.
- [HB5 historical CV](experiments/r1-20261107-165500z-hb5-cross-validation/COMPARISON.md): all 15 requested folds completed under a separately authorized [0,9600) protocol. Expanding beat rolling in four paired folds, one tie. [Continuous full replay](experiments/r1-20261107-165500z-hb5-cross-validation/FULL_REPLAY.md) of the selected configuration: 694498.73 PnL over all 4411336 events. These are exposed public-data observations with different windows, not the default train-only benchmark or untouched holdout evidence. Reuse the records; no rerun is needed for documentation or protocol selection.

## Submission constraints

- **Python 3.13; one file ≤1 MiB; 1 CPU; 2 GB RAM; 15 minutes; no network.** Keep state and callback cost bounded.
- Allowed scientific packages: numpy, pandas, scipy, scikit-learn; versions are in `pyproject.toml`. Simulator imports: public `simulator.models` and `from simulator.strategy import BaseStrategy` only.
- No system/file/network/introspection access; prohibited examples include `os`, `sys`, `io`, `pathlib`, `socket`, `subprocess`, `threading`, `importlib`, `inspect`, `gc`, `open`, `eval`, `exec`, `getattr`, `type`, dunder attributes (except permitted `__init__`), and `str.format`.
- **10 submissions per round, one evaluation at a time.** `submit_strategy.py` queues a real evaluation; local research is not submission authorization. Keep tokens secret. Check the dashboard before retrying a timeout and verify the selected final submission.
