# Qminers Arena — Agent Essentials

- **Recommended R3 submit candidate: C003**, `strategies/hybrid_mm_r3_regime_fv.py` (`r3-regime-fv`); C006 is a retained, non-promoted attempt. This is a repository recommendation, not the Arena final selection. Submission/final choice belongs exclusively to Dominik Huml. See [correction and evidence](sprint/R3_CANDIDATE_CORRECTION.cs.md).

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
- **Round 2 winner lessons — read [FUTURE_STRATEGIES.md](experiments/FUTURE_STRATEGIES.md) before writing a strategy:** hidden ≥20-tick inserts mark jumps, but their order-ID gaps are swamped by non-trading IOCs (~1.5% precision without filtering); never leave stale quotes through a jump; the penalty is flat, so never drift slightly above ±100.

## Run and validate

- **Required for new work: expanding walk-forward on current Round 3 train only** (CSV SHA-256 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`, train `[1095,3600000000)` microseconds). Single-window train/check reproduction requires `--legacy-replay`; rolling/K-fold are supplementary diagnostics. Validation/test stay separate and closed until frozen-candidate confirmation.
- Active standalone models live directly in `strategies/`; older models are byte-preserved in [the Round 1 archive](strategies/archive/round1/README.md). Historical original paths are available at tag `round1-before-cleanup-20261107`.

- New experiments default to [expanding walk-forward](experiments/WALK_FORWARD.cs.md): `uv run python experiment.py run --config <published candidate>`. Read [key findings](experiments/KEY_FINDINGS.cs.md) and `strategies/active.json` first. Explicit `--split` requires `--legacy-replay` for legacy reproduction/confirmation. Historical full/split/CV PnL is not comparable to the new protocol.

```bash
uv sync
gzip -dk data/round3.csv.gz   # retain the archive; the simulator reads plain CSV
# Research runs go through experiment.py on locked segments (see below), not the full tape.
uv run exchange-simulator --strategy strategies/<name>.py \
  --backtest data/<file>.csv --log-dir logs/<unique-run> --no-logs --progress
```

- CLI supplies the competition's 5 ms/20-tick/100/1000/10 000 settings. Direct `SimulationConfig()` use requires explicit risk limits and penalty.
- `--no-logs` retains `metadata.json`, `result.json`, and `pnl.csv`. Omit it for explorer diagnostics. `fills` counts distinct filled user order IDs, not individual matches.
- For strategy experiments, follow [the experiment index](experiments/README.md) and the workflow in `AGENTS.md` before implementation/runs. Use identical data/settings for baselines; record code/data identity and actual outcomes.
- Validate chronologically with causal features and train-only fitting. Reconstruct the book from the prefix at split boundaries. Public/sample results are development evidence; private data determines competition scores.
- **Current input: Round 3, `data/round3.csv.gz`** (plain `data/round3.csv`), organizer R3 download supplied by Matyas on November 8, 2026 at ~00:00 UTC; plain CSV SHA-256 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`, 2,412,805 events, 100 minutes. Import/locking inspected metadata and integrity only. **Round 3 splits are locked:** train `[0.001095,3600)`, validation `[3600,4800)`, reserved test `[4800,5999.994334)` seconds. Follow [Round 3 rules/manifest](experiments/ROUND3_SPLITS.cs.md); no full-tape price analysis/backtest while the test is reserved. **Exposure update (Nov 8): on the user's explicit request one continuous full-tape replay of `regime_ifj_joint6` was run, so validation/test are explored and no longer an untouched holdout** ([evidence](experiments/r3-20261108-020000z-regime-ifj-joint6-transfer/README.md)). Round 2 strategies, fits and parameters are hypotheses here; re-measure them on Round 3 train.
- **Round 2 is archived — do not use it for new work.** The tape now lives at `data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz`; historical Round 2 records still say `data/round2.csv(.gz)`, which now means the archive. Round 2 history: organizer R2 download supplied by Matyas on November 7, 2026 at ~18:16 UTC; plain CSV SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, 2,193,064 events, 100 minutes. Import/locking inspected metadata and integrity only. Round 2 splits: train `[0.000067,3600)`, validation `[3600,4800)`, original test `[4800,5999.996014)` seconds. **The full tape, including validation/test, is now explored:** the user explicitly requested full continuous HB5/V/G replays, completed at 18:43 UTC ([evidence](experiments/r2-20261107-183000z-top-three/README.md#full-round-2-outcome-2026-11-07-1843-utc)). Preserve the locked segmentation and immutable manifest, but do not describe any Round 2 portion as an untouched holdout. See [Round 2 exposure/rules](experiments/ROUND2_SPLITS.cs.md).
- **Round 1 is archived — do not use it for new work.** The tape `362e8208…` now lives at `data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz`. Its whole tape, including the reserved test, was already economically inspected ([exposure audit](research/experiment_alignment_20261107/exposure-audit.json)). Historical Round 1 reports and experiment records still say `data/round1.csv(.gz)`; treat those paths as the archive and use it only to reproduce them. Round 1 results are prior evidence; re-check any carried-over strategy or parameter on Round 3 train before relying on it.

## Choosing training protocols

- Shared evaluator: expanding (default), rolling walk-forward (`--training-method rolling`), or supplementary purged K-fold (`--training-method purged-kfold`). Inspect with `--plan-only`; all remain inside the registered `train` segment. [Training guide](experiments/TRAINING.cs.md) explains flags, fit adapters, purging, embargo and comparable baselines. Changing the method does not open validation/test.
- [HB5 historical CV](experiments/r1-20261107-165500z-hb5-cross-validation/COMPARISON.md): all 15 requested folds completed under a separately authorized [0,9600) protocol. Expanding beat rolling in four paired folds, one tie. [Continuous full replay](experiments/r1-20261107-165500z-hb5-cross-validation/FULL_REPLAY.md) of the selected configuration: 694498.73 PnL over all 4411336 events. These are exposed public-data observations with different windows, not the default train-only benchmark or untouched holdout evidence. Reuse the records; no rerun is needed for documentation or protocol selection.

## Submission constraints

- **Python 3.13; one file ≤1 MiB; 1 CPU; 2 GB RAM; 15 minutes; no network.** Keep state and callback cost bounded.
- Allowed scientific packages: numpy, pandas, scipy, scikit-learn; versions are in `pyproject.toml`. Simulator imports: public `simulator.models` and `from simulator.strategy import BaseStrategy` only.
- No system/file/network/introspection access; prohibited examples include `os`, `sys`, `io`, `pathlib`, `socket`, `subprocess`, `threading`, `importlib`, `inspect`, `gc`, `open`, `eval`, `exec`, `getattr`, `type`, dunder attributes (except permitted `__init__`), and `str.format`.
- **10 submissions per round, one evaluation at a time.** `submit_strategy.py` queues a real evaluation; local research is not submission authorization. Keep tokens secret. Check the dashboard before retrying a timeout and verify the selected final submission.
