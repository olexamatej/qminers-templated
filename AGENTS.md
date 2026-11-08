## Start here

- **Read [the agent briefing](CORE-KNOWLEDGE-AGENTIC.md) first.** Load only task-relevant sections of [CORE_KNOWLEDGE.md](CORE_KNOWLEDGE.md), the authoritative competition reference; do not load it all by default.
- Keep organizer material, verified changes, source/page references and discrepancies in the full core document; preserve original sources. General quant research stays in [my-quant](https://github.com/olexamatej/my-quant/tree/master/wiki).
- Verify behavior against source/tests. Distinguish organizer claims, observed implementation and research hypotheses.
- For a descriptive market overview, follow [the quant data pack guide](data/README.md#quant-parser-a-prehľad-pre-agenta): `uv run python -m tools.profile_data` builds `data/quant/round3-train/AGENT_REPORT.md`, typed grids, dips and offline charts from Round 3 train only. Read its `manifest.json` for scope, hashes and retrospective fields before using it; the pack is not strategy evidence.

## Backtests

- **Use the native simulator by default** for local backtests, training and parameter searches. After setup or simulator/accelerator edits, build it with `uv run --extra native python build_native.py`.
- Before long runs, verify the optimized backend is active: `uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"`. A missing or stale build falls back to Python; rebuild before continuing.
- Reserve `QMINERS_PYTHON=1` for reference/parity checks. Normal CLI commands and Python imports select the native engine automatically. Use `--no-logs` for searches; retain full logs when inspecting the explorer.
- Preserve Python-reference equivalence, replay-window support and source-hash invalidation when optimizing. Build and benchmark details are in [the native-backtest instructions](README.md#optional-native-backtests).
- Before using, deploying or troubleshooting the HTTP strategy upload runner, read [the runner guide](runner/README.md) for the API, required attribution, Round 3 evaluation protocol and Barbora2 lifecycle.

## Strategy research

Start local iteration with `python experiment.py focus` and select a precise baseline within one compatible train cohort. Use `focus --baseline <run-id>` to separate promising variants, risk/concentration concerns, repeats and failed screens before widening a grid. Use `idea <id> --baseline <run-id> --claim ... --mechanism ... --control ...` to draft one mechanism from its exact measured parent. Fix screening budgets before measurement; `advance` is a development screen, not promotion. Read [the short iteration guide](experiments/ITERATION.cs.md). Campaign state and registration remain in the existing workflow.

- **All new research uses expanding walk-forward inside the current round’s locked train segment**, through `python experiment.py run --config <candidate.json>` without `--split`. Use five folds and initial train fraction 0.375 unless a different forward-only plan is specified before measurement; remeasure the baseline on the identical plan. Round 3 is current; Rounds 1 and 2 are historical only.
- Single-window train/check runs are historical reproduction only and require `--legacy-replay`. Rolling or purged K-fold are supplementary diagnostics, never replacements for the expanding benchmark. Validation and final/test remain separate frozen-candidate confirmations; walk-forward does not authorize opening them.

Before prediction, signal, execution or risk work, read the [index](experiments/README.md), related reports and **load [market-experiment](skills/market-experiment/SKILL.md)** even if the client does not list it. Follow its registration, branch, validation, evidence and merge workflow.

Choose the training/evaluation method before measuring; see [training protocols](experiments/TRAINING.cs.md). Use expanding walk-forward as the shared benchmark; a hypothesis may additionally request rolling recent history or purged K-fold diagnostics. Use `experiment.py run --training-method ... --plan-only` to inspect the locked train-only schedule without running. Record method, fit recipe, actual feature/label intervals, embargo and account resets. Purged K-fold permits future training; a full-tape replay including fit data is not OOS. Never infer a new tuning/holdout authorization from an optional method. Do not rerun historical experiments merely to change their labels.

Every experiment records **hypothesis → mechanism → actual results** and **who ran it: team member, exact AI model ID and reasoning effort**. Keep all attempts discoverable on `main`; promote only demonstrated contributions. Detailed procedures and the report template live with the skill/index.

| Rule | Enforcement |
| --- | --- |
| Edit campaign state in its existing `runtime.json`, keep results in runner records, and refresh generated views with `python experiment.py catalog --write`. Do not hand-edit status tables or create `index-row.md`. | `python experiment.py catalog --check`, run in the Experiment catalog CI job; regression checks in `tests/test_experiment_catalog.py`. |

## Always apply

- Use Conventional Commits: `type(scope): imperative description`; scope is optional. Mark breaking changes with `!` and a `BREAKING CHANGE:` footer. Preserve Git identity.
- During active research, commit at least every **30 minutes**, including failed attempts and their outcomes. **Never squash, rebase or force-push research history.**
- Preserve others' uncommitted work and useful research mechanisms; retain reusable alternatives behind parameters/flags.
- Keep the repo private and grant `antoninkriz` Read access; do not assume either is verified.
- Follow sandbox and team-independence rules. AI assistance is allowed; outside-help questions go to organizers on Discord.
- Research/promotion does not authorize submission. Follow the briefing's submission limits, timeout handling and final-selection checks.
