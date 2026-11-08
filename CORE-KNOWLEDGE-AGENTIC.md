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

## Data and evaluation

- **Current data: Round 3**, `data/round3.csv.gz` (organizer download supplied by Matyas, Nov 8 ~00:00 UTC; plain CSV SHA-256 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`, 2,412,805 events, 100 min; the runner reads the verified copy `data/snapshots/<sha>.csv`, restore with `experiment.py cache`). **Locked splits:** train `[0.001095, 3600)` s, validation `[3600, 4800)`, test `[4800, 5999.994334)` ([rules/manifest](experiments/ROUND3_SPLITS.cs.md)). New work uses train only.
- **Exposure (Nov 8):** on the user's explicit request one continuous full-tape replay of `regime_ifj_joint6` ran, so validation/test are explored, not an untouched holdout ([evidence](experiments/r3-20261108-020000z-regime-ifj-joint6-transfer/README.md)). Still no full-tape analysis, charts or tuning without an explicit request.
- **Rounds 1 and 2 are archived** (`data/archive/round{1,2}_ARCHIVED_DO_NOT_USE.csv.gz`, fully explored, [R1](experiments/ROUND1_SPLITS.cs.md)/[R2](experiments/ROUND2_SPLITS.cs.md) rules). Historical records still say `data/round{1,2}.csv(.gz)`, meaning the archive. Their strategies, fits and parameters are hypotheses: re-measure on Round 3 train.
- **Shared benchmark:** expanding walk-forward, 5 folds, initial train fraction 0.375, inside train (validation folds `[1350,1800)` … `[3150,3600)` s), accounts reset per fold; fit only on each fold's prefix. Rolling (`--training-method rolling`) and purged K-fold are supplementary diagnostics ([training guide](experiments/TRAINING.cs.md), `--plan-only` shows the schedule); purged K-fold trains on the future and a full replay including fit data is not OOS. Single-window train/check replays need `--legacy-replay` and are not comparable. Validation/final confirmation needs a frozen candidate and an explicit decision.
- **Noise floor:** fold totals of one run carry `pnl_se` ≈ 16k; paired block differences of two runs are the decision statistic. Changes below the `detectable` value that `paired` prints cannot be resolved on train PnL alone.
- Active strategies with hashes: `strategies/active.json`; older models in [the Round 1 archive](strategies/archive/round1/README.md) and tag `round1-before-cleanup-20261107`. Read [key findings](experiments/KEY_FINDINGS.cs.md) and [FUTURE_STRATEGIES.md](experiments/FUTURE_STRATEGIES.md) before writing a strategy.
- Direct runs: `uv run exchange-simulator --strategy <file> --backtest <csv> --log-dir logs/<run> --no-logs` uses the competition's 5 ms/20-tick/100/1000/10 000 settings; direct `SimulationConfig()` needs explicit limits and penalty. `--no-logs` keeps `metadata.json`, `result.json`, `pnl.csv`; full logs feed `backtest-explorer`. `fills` counts distinct filled user order IDs. Validate chronologically with causal features; reconstruct the book from the tape prefix at window boundaries.

## Toolbox

| Question | Command | Output |
| --- | --- | --- |
| Which baselines exist; which saved variants beat one? | `experiment.py focus [--baseline RUN]` | Compatible cohorts; per variant Δ, paired t, detectable Δ, risk budget, advance/inspect/stop |
| Is a difference real? | `experiment.py paired RUN --baseline RUN` | Block SE, t, 95% CI, calm/volatile split, concentration, worst/best 30 s blocks (`compare` shows the summary line) |
| Where does a run's PnL come from? | `experiment.py explain RUN [--baseline RUN]` | ~10 s replay checked against the record: PnL = spread capture + inventory carry + final mark − penalty; per send-site (strategy method) fills, maker/taker, spread and 0.1/1/5/30 s markouts; with a baseline: per-site deltas, paired markout-PnL t, first order-stream divergence |
| Does a feature predict, after spread and 5 ms latency? | `tools/signal_lab.py --feature COL` or `--features-file F.py [--base A,B]` | Per-fold IC, take edge ticks/lot with train-fitted threshold, incremental IC/ΔR² over base, causality check; seconds |
| Start an experiment from a measured parent | `experiment.py idea ID --baseline RUN --claim … --mechanism … --control …` | `experiments/ID/` with frozen `strategy.py`, `baseline.py`, hypothesis, report |
| Measure variants | `experiment.py try ID --variant NAME:K=V,… [--variant off]` | Publishes hypothesis, registers, runs walk-forward concurrently, reuses identical runs/baselines, control parity, `screens/<id>.md`, catalog |
| Commit in the shared checkout | `tools/commit_paths.py -m MSG PATHS…` | Commit of only those paths via a private index |
| Market overview | `python -m tools.profile_data` | `data/quant/round3-train/AGENT_REPORT.md`, 1 s grid, dips, charts ([guide](data/README.md#quant-parser-a-prehľad-pre-agenta)); descriptive, not evidence |
| Event-level features and pattern lifecycles | `python -m tools.tape_toolbox build/scan/query` | Per-callback causal features (input of `signal_lab`) ([guide](tools/tape_toolbox.md)) |
| Visual inspection | `backtest-explorer --log-dir logs/experiments/RUN` | Needs a run without `--no-logs` |
| Lower-level runner | `experiment.py new/hypothesis/candidate/run/batch/compare/note/list/history` | [WORKFLOW.cs.md](experiments/WORKFLOW.cs.md) |

All paths are `uv run python …` from the repository root.

## Submission constraints

- **Python 3.13; one file ≤1 MiB; 1 CPU; 2 GB RAM; 15 minutes; no network.** Keep state and callback cost bounded.
- Allowed scientific packages: numpy, pandas, scipy, scikit-learn; versions are in `pyproject.toml`. Simulator imports: public `simulator.models` and `from simulator.strategy import BaseStrategy` only.
- No system/file/network/introspection access; prohibited examples include `os`, `sys`, `io`, `pathlib`, `socket`, `subprocess`, `threading`, `importlib`, `inspect`, `gc`, `open`, `eval`, `exec`, `getattr`, `type`, dunder attributes (except permitted `__init__`), and `str.format`.
- **10 submissions per round, one evaluation at a time.** `submit_strategy.py` queues a real evaluation; local research is not submission authorization. Keep tokens secret. Check the dashboard before retrying a timeout and verify the selected final submission.
