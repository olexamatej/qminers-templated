## Start here

- **Read [the agent briefing](CORE-KNOWLEDGE-AGENTIC.md) first**: market, rules, risk, data access and the **toolbox** of commands. Load only task-relevant sections of [CORE_KNOWLEDGE.md](CORE_KNOWLEDGE.md), the authoritative competition reference.
- Keep organizer material, verified changes, source/page references and discrepancies in the full core document; preserve original sources. General quant research stays in a separate private knowledge base. Do not publish its repository identity, access details, or contents here; describe its role only.
- Verify behavior against source/tests. Distinguish organizer claims, observed implementation and research hypotheses.

## Strategy research

For any prediction, signal, execution, risk or parameter work, **load [market-experiment](skills/market-experiment/SKILL.md)** even if the client does not list it. The whole loop:

```bash
uv run python experiment.py focus [--baseline <run>]                # baselines; screen saved variants
uv run python experiment.py explain <run>                           # where a run's PnL comes from
uv run python tools/signal_lab.py --feature ofi_1s                  # predictive after spread + 5 ms?
uv run python experiment.py idea <id> --baseline <run> --claim ... --mechanism ... --control ...
uv run python experiment.py try <id> --variant off --variant on:FLAG=1   # register, run, paired screen
uv run python experiment.py explain <run> --baseline <run>          # why the variant differs
uv run python tools/commit_paths.py -m "test(research): ..." <paths printed by try>
```

- **New research = expanding walk-forward** (5 folds, initial train fraction 0.375) inside the current round's locked train segment; `try` and `run` do this. Validation/test stay closed; no method or result authorizes opening them. Round 3 is current; Rounds 1–2 are historical.
- **A gain counts only with paired t ≥ 2** (`paired`, `focus`, `try`). |t| < 2 is noise: do not widen that grid; look for a different mechanism. Controls (`off`) must reproduce the baseline exactly.
- Every experiment records **hypothesis → mechanism → actual results** and **who ran it** (member, exact model ID, reasoning effort). The runner detects them; check the `attribution:` line and never guess the effort.
- Keep all attempts discoverable on `main`, failures included; promote only demonstrated contributions.

| Rule | Enforcement |
| --- | --- |
| Edit campaign state in its existing `runtime.json`, keep results in runner records, and refresh generated views with `python experiment.py catalog --write` (`try` does it). Do not hand-edit status tables or create `index-row.md`. | `python experiment.py catalog --check`, run in the Experiment catalog CI job; regression checks in `tests/test_experiment_catalog.py`. |

## Backtests

- **Native simulator by default.** After setup or simulator/accelerator edits: `uv run --extra native python build_native.py`. Before long runs: `uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"`. `QMINERS_PYTHON=1` only for parity checks; `--no-logs` for searches.
- Preserve Python-reference equivalence, replay-window support and source-hash invalidation when optimizing ([details](docs/hackathon-workflow.md#optional-native-backtests)).
- Before uploading strategies or comparing HTTP runner PnL, read [the fit-mode guide](runner/README.md#fit-mode-refitted-benchmark-versus-uploaded-weights): default auto refits recognised models; fixed uploaded weights require declared availability. Compare like fit modes.

## Always apply

- Conventional Commits: `type(scope): imperative description`; mark breaking changes with `!` and a `BREAKING CHANGE:` footer. Preserve Git identity.
- **The main checkout and its git index are shared by several sessions.** Commit with `tools/commit_paths.py` (private index, only your paths). Do not `git add`/`git commit` in the shared checkout, never amend, squash, rebase or force-push research history. During active research commit at least every **30 minutes**, failures included.
- Preserve others' uncommitted work and useful research mechanisms; keep reusable alternatives behind parameters/flags.
- Keep the repo private and grant `antoninkriz` Read access; do not assume either is verified.
- Follow sandbox and team-independence rules. AI assistance is allowed; outside-help questions go to organizers on Discord.
- Research/promotion does not authorize submission. Follow the briefing's submission limits, timeout handling and final-selection checks.
