# C006: port hidden-insert quote guard

Attribution: Dominik Huml / gpt-6.1-sol / medium.

Hypothesis → mechanism → actual results: a narrower unexplained-market-ID trigger may reduce the passive insurance premium on C006. Port LufyCZ's guard verbatim from `r3-sprint/experiments/r3-20261108-005100z-gap-pull/variants/hold200.py` onto the provided frozen C006, retaining the delayed placebo. No fitting or additional tuning. Verdict is exclusively the shared harness's printed rule; no promotion or submission is performed.

Scope: this worktree branch only, `research/r3x_gappull/`; explicit task instructions supersede the normal main registration/experiment-runner workflow. `C006.py` is the untouched parent copy. Candidates differ only in GAP_PULL, GP_MIN, GP_HOLD_US and GP_SHIFT_US; GP_WIN_US is 30,000 throughout. Grid: gp_off (off), gp_h50 (1/50ms), gp_h200 (1/200ms), gp_h200m2 (2/200ms), gp_h200shift (1/200ms/2s delay).

Verification plan: L0 shared-harness disabled parity on train [0,3600) and validation [3600,4800), followed by all five grid evaluations with --jobs 2 and five shared walk-forward folds. No test [4800,6000), full tape or custom evaluator. Native readiness is asserted by the harness's run_curve.py. Check load before runs; at most two simultaneous harness invocations.

Port caveats: joint6 already supplies fresh visible-order tuples and has `_cancel_quotes`; C006 has independent R3/FV trackers and `_side` quoting. The hook supplies all visible market orders to unchanged `_gaps` (already-seen IDs cannot exceed g_max, so they do not alter gap counts). It runs before invalid-book early returns. The pull hook is after all existing IOC/unwind paths and immediately before `_side`, using C006's `_cancel_all`, which cancels only passive kinds <8 and skips cancel-pending orders. Existing IOC, unwind, FV and regime logic remain unchanged. The original guard's missed-IOC ambiguity, callback-based hold extension and causal delayed-placebo queue remain unchanged.

Results: not run at registration. Shared receipts will be `/tmp/qm-paired/harness/runs/<name>.summary.json`; stdout will be retained here.
