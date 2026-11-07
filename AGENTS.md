## Start here

- **Read [the agent briefing](CORE-KNOWLEDGE-AGENTIC.md) first.** Load only task-relevant sections of [CORE_KNOWLEDGE.md](CORE_KNOWLEDGE.md), the authoritative competition reference; do not load it all by default.
- Keep organizer material, verified changes, source/page references and discrepancies in the full core document; preserve original sources. General quant research stays in [my-quant](https://github.com/olexamatej/my-quant/tree/master/wiki).
- Verify behavior against source/tests. Distinguish organizer claims, observed implementation and research hypotheses.

## Backtests

- **Use the native simulator by default** for local backtests, training and parameter searches. After setup or simulator/accelerator edits, build it with `uv run --extra native python build_native.py`.
- Before long runs, verify the optimized backend is active: `uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"`. A missing or stale build falls back to Python; rebuild before continuing.
- Reserve `QMINERS_PYTHON=1` for reference/parity checks. Normal CLI commands and Python imports select the native engine automatically. Use `--no-logs` for searches; retain full logs when inspecting the explorer.
- Preserve Python-reference equivalence, replay-window support and source-hash invalidation when optimizing. Build and benchmark details are in [the native-backtest instructions](README.md#optional-native-backtests).

## Strategy research

Before prediction, signal, execution or risk work, read the [index](experiments/README.md), related reports and **load [market-experiment](skills/market-experiment/SKILL.md)** even if the client does not list it. Follow its registration, branch, validation, evidence and merge workflow.

Choose the training/evaluation method before measuring; see [training protocols](experiments/TRAINING.cs.md). Keep the default expanding walk-forward unless the hypothesis calls for rolling recent history or supplementary purged K-fold. Use `experiment.py run --training-method ... --plan-only` to inspect the locked train-only schedule without running. Record method, fit recipe, actual feature/label intervals, embargo and account resets. Purged K-fold permits future training; a full-tape replay including fit data is not OOS. Never infer a new tuning/holdout authorization from an optional method. Do not rerun historical experiments merely to change their labels.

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
