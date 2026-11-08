---
name: market-experiment
description: Design, run, compare, document and archive Qminers Arena market prediction and trading strategy experiments in this repository. Use for new signals, model or execution variants, risk changes, parameter sweeps and promotion of measured improvements.
---

# Market experiment

## Default evaluation for new work

**Required for all new research:** use `python experiment.py run --config <published candidate>` without `--split`: five expanding walk-forward folds inside locked train only. Follow [the evaluation contract](../../experiments/WALK_FORWARD.cs.md) and [key findings](../../experiments/KEY_FINDINGS.cs.md); active source identities are in `strategies/active.json`. Compare only runs with identical protocol/plan using `compare`. Single-window train/check reproduction requires `--split train|check --legacy-replay`; never use it as a new development benchmark. Rolling and purged K-fold are supplementary diagnostics; expanding remains the shared benchmark. Separate validation/final confirmation requires a frozen concrete model and does not open automatically. Use the current Round 3 dataset; Rounds 1 and 2 are historical only. Preserve historical reports and immutable runs; do not delete failed mechanisms or relabel them as walk-forward.

Read `CORE-KNOWLEDGE-AGENTIC.md`, `AGENTS.md` and `experiments/README.md` from the repository root first. Load only task-relevant sections of `CORE_KNOWLEDGE.md` for deeper context or source references; do not load it all by default. Follow the competition constraints there. This skill lives in the repository and is explicitly routed from `AGENTS.md`; no global skill installation is needed.

## Find the previous evidence

For fast local iteration, start with `python experiment.py focus` to find separate compatible train cohorts, then `focus --baseline <run-id>` for paired screening, risk and concentration reasons, repeats and excluded evidence. Use `idea <id> --baseline <run-id> --claim ... --mechanism ... --control ...` to copy the exact measured standalone parent and draft a short hypothesis with fixed criteria. See [the iteration guide](../../experiments/ITERATION.cs.md). These commands do not register, run, promote, open holdouts or change campaign state. A failed screen is a reason to stop expanding that parameter grid; a different mechanism needs its own hypothesis.

Use the main index to find related reports, archived source, failed attempts and reusable mechanics. Read the relevant reports before implementing. Name the parent and explain what this experiment changes. For general research, the `my-quant` interface in the root README is optional background; its results do not establish an Arena edge.

If a strategy already exists without a report, register its provenance and evidence as unknown, then measure it. Do not silently classify it as successful. Leave other agents' uncommitted work alone.

## Record who did it

Every experiment records the **team member**, the exact **AI model ID** and the **reasoning effort**. The runner fills these automatically for `new`, `run`, `final` and `note` from a Claude Code or Codex session (live model/effort first, then the agent's configured defaults; member from Git `user.name`) and prints them as `attribution: …` on stderr. Check that line; if it is wrong or the command reports a missing value, pass `--member/--model/--effort` or set `QMINERS_MEMBER/QMINERS_MODEL/QMINERS_REASONING_EFFORT`. Never guess the effort; ask the user. A human without an AI assistant records `none`. `catalog --write` shows them per run and per experiment; pre-runner experiments are backfilled in `experiments/attribution.json` (`confidence: guess` marks estimates, correct them there). Copy the same values into the report's progress-table row for each attempt; when another member, model or effort continues, add a row and never rewrite earlier attribution.

## Register, then isolate

Choose an ID `r<round>-<UTC timestamp>-<method>`, for example `r3-20261108-010000z-order-flow-imbalance` (current round is 3); use `r0` for playground. Before measuring, register its initial `experiments/<id>/README.md` on `main`, copied from `experiments/TEMPLATE.md`. Fill the hypothesis, causal mechanism, baseline, data windows and success criterion. Run `python experiment.py catalog --write` to include the report in the generated index. Do not hand-write live status fields.

Use `python experiment.py doctor` to check environment/data, then `new <id> --dataset <hash> [--baseline <run-id>]` to generate editable drafts. `new` does not register claims, update the catalog, create branches or run anything. Fill the empty hypothesis fields, run `python experiment.py catalog --write`, commit report/index on main, develop the strategy on its experiment branch, then publish hypothesis/candidate drafts. Use `compare <candidate-run-id> --baseline <baseline-run-id> [--json]` for a table or machine-readable comparison of completed development runs; incompatible conditions and final/test runs are rejected. Keep strategy-level risk changes explicit even when engine settings match.

A materially different hypothesis gets a new ID linked to its parent; parameter sweeps for the same hypothesis may share a report with separate run IDs. Develop and run experiment code on `experiments/<id>`, with registration/report metadata going directly to `main`.

Check the current branch, worktrees and status. In a clean main worktree, stage only the index and your initial report and commit them, for example `docs(research): register order-flow imbalance experiment`. If `main` is being used elsewhere, make the registration in a separate worktree/branch and merge that documentation with `--no-ff`; do not switch or reset someone else's checkout. Do not stash or commit their files.

Then create the experiment worktree from the registered `main`, adapting this example:

```bash
id=r1-20261107-130000z-order-flow-imbalance
git worktree add -b "experiments/$id" "/tmp/qminers-$id" main
cd "/tmp/qminers-$id"
cp strategies/template_strategy.py "experiments/$id/strategy.py"
```

Use a parent snapshot instead of the empty template when appropriate. Record its commit/hash. Ignored `data/`, `logs/` and virtual environments are not copied into worktrees: pass the absolute shared input path and prepare/use a compatible Python 3.13 environment. Do not assume `data/sample.csv` exists or that the compressed sample is official round data.

## Implement a testable mechanism

Keep one standalone strategy file and one no-argument `BaseStrategy` subclass. Reusable local analysis helpers are allowed, but the submitted file must remain independent of them. Put tunable constants and mechanisms behind explicit parameters/flags; record every tested setting. Verify public API and simulator behavior in source when a method depends on them.

For prediction experiments define the label and horizon, causal feature timestamps, training and online-update rules, chronological splits and label purge at boundaries. Fit all transforms on training data. Record prior access to data and reserve validation before tuning. Explain warm-up and book/order/inventory state at split boundaries; do not cut an event tape midstream and assume an empty book recreates its state. If a clean holdout is unavailable, say so and limit the claim.

Connect predictions to a concrete execution policy, accounting for spread, 5 ms latency, pending orders/cancels, fills and inventory penalty. Evaluate the signal against a naive predictor and the trading result against an explicit trading baseline. Use an ablation when needed to distinguish signal benefit from execution/risk changes. A single focused experiment need not become a large model search.

## Run and retain the evidence

Commit the implementation before measuring, or preserve an exact diff as well as source snapshots. Allocate a new run ID for each candidate, baseline and sweep configuration; never overwrite an earlier run.

**Prefer the repository runner:** follow `experiments/WORKFLOW.cs.md`. Keep this skill's report/index registration, experiment branch, baseline comparison and `--no-ff` closure. Use the report ID as the immutable hypothesis ID. Register its revision and candidate before running; dataset registration locks one partition by canonical CSV hash. `experiment.py run` creates shared `experiments/runs/<run-id>/` records and executes captured source through the existing engine. Reference these records from the report; do not duplicate them under the report directory. `request.json` contains command, hashes, Git state, parameters and environment; `source/` captures code and explicit artifacts; successful runs retain original small `result.json`/`metadata.json`; `outcome.json` contains metrics/runtime/exit status or failure plus bounded stderr. Append interpretations with `note`, revisions with parent/reason/evidence links. Changing code/parameters requires a new candidate; `--from` replays the frozen inputs on the next locked segment. The runner does not fit ML, purge labels, enforce tuning budgets or create a strategy branch. Document those responsibilities in the report.

The steps below remain the manual alternative for legacy workflows. Do not maintain a second archive for a runner-managed attempt.

1. Create `experiments/<id>/runs/<run-id>/`. Copy the exact measured strategy there as `strategy.py` and run **that snapshot**.
2. Write `command.txt` with literal reproducible paths/arguments. In `provenance.md`, record team member, AI model and reasoning effort, UTC time, source SHA-256, code commit, data SHA-256 and origin/round/window, role/baseline run ID, parameter values, simulator settings, Python/dependencies or lockfile hash. Hash before running; record actual elapsed time and exit code afterwards. The settings include public depth, latency, position limits and penalty configuration; defaults must be explicit too.
3. Run the existing CLI, adapting the paths below. Capture stdout/stderr and exit status under the run directory. The flags shown are supported by `simulator/main.py`; check source if settings change.

   ```bash
   uv run exchange-simulator --strategy experiments/<id>/runs/<run-id>/strategy.py --backtest /absolute/path/to/round.csv --log-dir logs/<id>/<run-id> --public-depth 20 --no-logs
   ```

4. For a successful run, copy the original `result.json` and `metadata.json` from `logs/<id>/<run-id>/` into the run directory. For failure, keep the error, exit status and attempt/outcome note; do not create a fake result. Keep bulk logs/data ignored. If a conclusion depends on a curve, markout or diagnostic, preserve the compact supporting evidence too. Explorer diagnostics require a separate run without `--no-logs`.
5. Measure the baseline on identical data/settings and link its run ID. Existing evidence may be reused only if its hashes, source and settings establish an exact match. Report the candidate/baseline PnL and delta, penalty, fills/volume, inventory and runtime; add prediction metrics for a predictive model. Record all sweep outcomes, not just the winner. A synthetic smoke run checks integration only.

Complete the report's three required sections: **(1) hypothesis**, written before seeing results, with a baseline and falsifiable success criterion; **(2) what works and how**, including parameters, execution/risk behavior, reusable parts and failure modes; **(3) results after running**, with evidence and a decision. Keep intended mechanisms, observed measurements and proposed explanations distinct. Until measured, write `not run`; papers or another simulator do not substitute for this run. A positive local PnL is development evidence; the `pnl_se` field does not establish significance, and public validation is not private competition scoring. Follow the 30-minute checkpoint rule in `AGENTS.md` even when the run fails or the method does not improve.

## Decide and bring the record back to main

Compare against the criterion written before the run. Choose `archive` for failed or inconclusive attempts and describe reusable findings. Choose `promote` only for a demonstrated contribution on appropriate round data. If only sample/development evidence exists, record that limit rather than claiming robustness.

For promotion, copy/integrate the implementation into `strategies/<name>.py` on this experiment branch. If it is byte-identical to the tested snapshot, verify the hashes; otherwise validate the changed artifact again. Link its source/run and limitations in the report and strategy index. Do not delete useful alternatives solely for one round's outcome.

For **every** completed experiment, update the index with report, parent/baseline, branch, local code/evidence links, measured result and decision; stage only owned paths and commit. In the main worktree, merge the experiment with `git merge --no-ff experiments/<id>` and a Conventional Commit message, preserving all commits. Resolve concurrent index additions by keeping all rows. Keep the branch and archived snapshots. Verify from `main` that all strategies and experiment directories are indexed and that the source/evidence links resolve. An unfinished/blocked attempt retains its registration and checkpoint; do not manufacture a completed decision.

This makes all attempts readable and testable from `main`, while only demonstrated contributions enter the active strategy directory. Research setup does not authorize a dashboard submission, final selection, or automatic publication of branches; follow the current user task for those actions.

## Keep generated views current

Campaign phase state has one owner in the existing `research/<campaign>/runtime.json`; runner records own run status and metrics. After state changes or integration, run `python experiment.py catalog --write` before committing. `catalog --check` in CI rejects stale generated views. Do not create `index-row.md` or hand-edit generated blocks. Keep interpretation and decisions in report prose, with evidence links. Missing worker evidence is shown as awaiting integration rather than as an available completed result.
