## Knowledge base

- **Read [CORE_KNOWLEDGE.md](CORE_KNOWLEDGE.md) first.** It is the shared, HIGH PRIORITY source of essential competition knowledge for this hackathon.
- Ingest essential organizer presentations, dashboard rules and verified repository changes into that single document, with source/page references and explicit discrepancies. Keep it concise; preserve original source files.
- General quantitative research remains in the [my-quant repository](https://github.com/olexamatej/my-quant/tree/master/wiki), but core competition knowledge belongs here per the user's current instruction.
- Verify claims about current behavior against source and tests; distinguish organizer claims, observed implementation and research hypotheses.

## Market prediction and strategy experiments

- Before proposing or changing a prediction method, signal, execution policy or risk rule, read the [experiment and strategy index](experiments/README.md), relevant earlier reports and the repository [market-experiment skill](skills/market-experiment/SKILL.md). Load that skill from this path even when it is not listed by the agent client. General research sources inform hypotheses; this repository's runs establish Arena evidence.
- Give each experiment an ID such as `r1-20261107-130000z-order-flow-imbalance` (round, UTC timestamp, short method name). Use branch **`experiments/<id>`** and directory **`experiments/<id>/`**. A materially different hypothesis gets a new ID linked to its parent; parameter sweeps for the same hypothesis may share a report with separate run IDs.
- **Register before running:** put a row in the index and an initial report copied from [the template](experiments/TEMPLATE.md) on `main`. This makes work in progress discoverable. Only registration/report metadata belongs directly on `main`; implement and run the experiment on its own branch, preferably in a separate Git worktree. Do not switch another agent's working directory or commit its files.
- Every report must contain **(1) hypothesis**, written before seeing results, with a baseline and a falsifiable success criterion; **(2) what works and how**, describing the mechanism, causal inputs, parameters, execution/risk behavior, reusable parts and failure modes, distinguishing intended behavior from verified behavior; **(3) results after running**, including commands, evidence and the decision. Until executed, write `not run`; never infer a result from a paper, another simulator, or a planned command.
- Keep a standalone `strategy.py` in the experiment directory. For each measured run, retain an immutable source snapshot, source/data hashes, code commit, environment/configuration, exact command, simulator `result.json` and `metadata.json` under `runs/<run-id>/`. Failed runs retain their exit status/error and attempt/outcome note. Keep large tapes, full logs and generated bulk output under ignored `data/` or `logs/`; a link to an ignored local log alone is insufficient evidence.
- Compare the candidate to an explicit baseline on identical data, time windows and simulator settings. Record PnL and delta, inventory/penalties, fills/volume and runtime. For prediction models also record target, horizon, causal feature timing, prediction metrics and the rule turning predictions into orders. Use chronological validation; purge labels crossing split boundaries and fit transformations on training data only. Already inspected data is development evidence, never a fresh holdout. The synthetic sample is a smoke test.
- **Close every experiment, including failures, on `main`:** commit the report, isolated code and compact evidence on its branch, update its index row and merge with **`git merge --no-ff`**. `experiments/<id>/` on `main` is the research archive, not an endorsement. Retain the branch; preserve all experiment commits. Resolve index conflicts by keeping every entry.
- **Promote only demonstrated contributions:** when the predeclared criterion is met, copy/integrate the tested standalone implementation into `strategies/<name>.py` on the experiment branch, verify the promoted artifact and link it in both report and index before merging. Record the exact validated source/run and limitations; sample-only gains do not justify promotion. Archive unsuccessful/inconclusive attempts with reasons and reusable findings. Preserve useful mechanisms behind parameters/flags.
- Keep the main index complete: link every experiment report, branch, code, baseline/parent, evidence and decision, and every `strategies/*.py` file with its provenance and evidence status. Audit existing entries before starting new work; do not repeat a failed attempt without naming what changed. Discovering an unregistered legacy strategy requires registering it with evidence marked unknown, not inventing results or taking ownership of another agent's uncommitted work.
- Local research and promotion do not perform a submission or select a final. Follow the competition limits and final-verification rules separately.

## Commit messages

- Use semantic commit messages following Conventional Commits: `type(scope): description` (scope is optional).
- Choose the appropriate type, such as `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `build`, `ci`, `perf`, or `style`.
- Write a concise, imperative description. Mark breaking changes with `!` and explain them in a `BREAKING CHANGE:` footer.

## Qminers competition — HIGH PRIORITY

Read [the competition requirements](CORE_KNOWLEDGE.md) before research, strategy work, submissions, or Git history changes.

- During active research, commit at least every 30 minutes, including failed experiments with a short attempt/outcome note. Preserve configured Git identity and use Conventional Commits.
- Never squash, rebase, or force-push competition research history.
- Keep potentially reusable research mechanics behind parameters or flags across rounds rather than deleting them solely for poor results in one round.
- Keep the team repository private; organizers require `antoninkriz` to have Read access. Do not assume those settings have been verified.
- Respect submission limits (10 per round, one evaluation at a time), verify the selected final submission, and distinguish public validation PnL from private scoring.
- Follow sandbox and team-independence rules; AI assistance is allowed. Ask organizers on Discord for outside help.
