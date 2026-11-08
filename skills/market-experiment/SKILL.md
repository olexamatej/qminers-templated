---
name: market-experiment
description: Design, run, compare, document and archive Qminers Arena market prediction and trading strategy experiments in this repository. Use for new signals, model or execution variants, risk changes, parameter sweeps and promotion of measured improvements.
---

# Market experiment

Read `CORE-KNOWLEDGE-AGENTIC.md` (rules, data, toolbox) and `AGENTS.md` first. All commands run from the repository root as `uv run python …`.

## 1. Orient (minutes)

- `experiment.py focus` lists compatible train cohorts; pick the baseline run of the incumbent (`strategies/active.json` names it). `focus --baseline <run>` screens every saved variant against it with paired t-statistics, so check what was already tried before proposing anything.
- `experiment.py explain <baseline run>` shows where its PnL comes from: spread capture vs inventory carry, calm vs volatile, and fills/markouts per send site (the strategy method that sent the order). Use it to choose *which* part to attack.
- Read [key findings](../../experiments/KEY_FINDINGS.cs.md), [FUTURE_STRATEGIES.md](../../experiments/FUTURE_STRATEGIES.md) and grep the [index](../../experiments/README.md) for related reports instead of reading it whole.

## 2. Check the information before the strategy (seconds)

For a predictive idea, screen the feature with `tools/signal_lab.py`: IC per walk-forward fold, take edge after the spread and the 5 ms latency, incremental value over the features the strategy already uses (`--base`), and a causality check. Write derived features in a small `features.py` (`def features(f, e)`); see the module docstring. A feature with no out-of-sample edge or residual IC is not worth a strategy run. Never use the event payload (order IDs, cancels, IOC flags) as if a live strategy could see it unless you reconstruct it from public callbacks.

## 3. Draft, implement, measure

```bash
uv run python experiment.py idea r3-<UTC yyyymmdd-hhmmss>z-<method> --baseline <run> \
  --claim 'If X, PnL improves vs the baseline because Y' --mechanism '...' --control 'FLAG=0 reproduces the baseline'
# edit experiments/<id>/strategy.py: one mechanism, exposed as constructor keywords, default = parent behavior
uv run python experiment.py try <id> --variant off --variant on:FLAG=1 --variant wide:FLAG=1,WIDTH=3
uv run python experiment.py explain <best variant run> --baseline <baseline run>
```

- `idea` copies the parent's frozen source into `strategy.py` and `baseline.py` and drafts `hypothesis.json` and a short report. Fill the criterion before measuring.
- `try` publishes the hypothesis record (its timestamp is the pre-registration), registers each variant as `<id>-<name>`, reuses the measured baseline when the evaluator is unchanged (otherwise measures `baseline.py`), runs all new variants concurrently on the baseline's walk-forward plan, checks that controls (`off`/`control`/`disabled`) reproduce the baseline exactly, writes `experiments/<id>/screens/<id>.md` and refreshes the catalog. Re-running is cheap: identical variants reuse their runs; an edited `strategy.py` gets fresh `-v2` IDs. Overrides must be constructor keyword arguments (validated before running).
- Sweep variants deliberately: decide the grid and screen (`--min-gain-pct`, `--min-t`, `--max-penalty`, `--max-drawdown`) before measuring.

## 4. Decide

- `advance` = gain ≥ 2% of |baseline|, **paired t ≥ 2**, penalty and drawdown within budget. Development evidence only; not promotion, not validation.
- |t| < 2 means the change is inside train noise. Do not widen the same grid. Check `explain --baseline`: if markout-PnL t is strong while PnL t is not, the mechanism works but its PnL effect is too small to resolve; otherwise look for a different mechanism.
- Look at the regime split and concentration in the screen file: a gain made in one 30 s block (one crash) is not a mechanism.
- A failed control means the default path changed behavior. Fix it before reading any variant.

## 5. Record and commit

- Write the decision under `## Results` in `experiments/<id>/README.md`: what was measured, numbers with run IDs and screen links, interpretation kept separate from observation, decision `archive` / `promote` / `pending`. Optionally `experiment.py note --run <run> --text ... --conclusion supported|refuted|inconclusive`.
- Commit with the command `try` prints (`tools/commit_paths.py -m "test(research): …" <paths>`); it commits only those paths through a private index. Commit at least every 30 minutes, failures included.
- Experiments live in `experiments/<id>/` on `main`; no branch or worktree is needed. Use a branch only when changing shared code (`strategies/`, `simulator/`, `experiment_tools/`, `tools/`), in a worktree under `<repo parent>/.worktrees/<repo name>/<name>`, merged with `--no-ff`.

## Promotion

Copy the tested source to `strategies/<name>.py` byte-identically (or re-measure the changed file), add it to `strategies/active.json` with its SHA-256 and purpose, run `experiment.py catalog --write`, and link the report. Promotion does not authorize validation, final/test runs or a submission; those need the user's explicit decision.

## Rules that do not bend

- Train only, expanding walk-forward by default; never open validation/test from research. Rounds 1–2 are historical.
- Causal features, prefix-only fitting, purged labels at fold boundaries; reconstruct book state from the tape prefix.
- Attribution (member, exact model ID, reasoning effort) is recorded automatically; check the `attribution:` line on stderr, pass `--member/--model/--effort` if wrong, never guess the effort.
- Never relax comparability checks to reuse an incompatible score; re-measure the baseline instead (`try` does).
- Do not edit runner records, `runtime.json` status by hand beyond its owner campaign, or generated catalog blocks. Leave other sessions' uncommitted files alone.
- External artifacts, learned-model fit recipes (`--fit …`), rolling/purged diagnostics and legacy replays use the lower-level `experiment.py run` workflow: [WORKFLOW.cs.md](../../experiments/WORKFLOW.cs.md), [TRAINING.cs.md](../../experiments/TRAINING.cs.md).
