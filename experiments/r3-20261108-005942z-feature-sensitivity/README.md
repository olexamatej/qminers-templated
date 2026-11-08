# r3-20261108-005942z-feature-sensitivity — Feature-by-feature lifecycle and response sensitivity

Member / model / effort: LufyCZ / gpt-6.1-sol / xhigh. Registered 2026-11-08T01:03:23.823669+00:00 before measurements. Branch `experiments/r3-20261108-005942z-feature-sensitivity`. Shared source implementation; each materially different feature has its own registered hypothesis/report.

## 1. Hypothesis and authorization

User explicitly requested continuing with each feature, narrower/wider detection and stronger/weaker reactions after [the previous pressure test](../r3-20261108-003623z-pressure-lifecycle/README.md). The old failed 2% screen remains archived; this is a newly authorized study, not an outcome-informed relabeling of that experiment.

Fixed budget: **92 evaluations / 460 scored folds**: exact original joint6 replay, disabled parity check, and nine separate features × ten fixed one-factor settings. Families run in the listed order; no stacking, adaptive expansion or combinations. [Exact plan](plan.json). All original and failed attempts remain discoverable. Review per-fold consistency and controls, not just the largest observed PnL among 90 settings. Selection on these already exposed train folds carries substantial multiple-testing/overfitting risk.

- [flow](../r3-20261108-005942z-feature-flow/README.md): Signed matched volume / total matched volume in the trailing window. Positive means buyer pressure.
- [touch](../r3-20261108-005942z-feature-touch/README.md): Event-mean best-level (bid lots-ask lots)/(bid lots+ask lots).
- [depth](../r3-20261108-005942z-feature-depth/README.md): Event-mean visible 20-tick depth imbalance; no full-book claim.
- [microprice](../r3-20261108-005942z-feature-microprice/README.md): Event-mean queue-weighted microprice minus midpoint, in ticks.
- [ofi](../r3-20261108-005942z-feature-ofi/README.md): Trailing sum of best-level OFI divided by current total touch depth.
- [momentum](../r3-20261108-005942z-feature-momentum/README.md): Midpoint change from the last valid observation at/before now-window, in ticks.
- [age](../r3-20261108-005942z-feature-age/README.md): Event-mean (ask quote age-bid quote age)/(age sum+1000us). Direction is an unproved hypothesis; reversal is the control.
- [burst](../r3-20261108-005942z-feature-burst/README.md): Number of callbacks changing either market touch in the trailing window; nondirectional.
- [spread](../r3-20261108-005942z-feature-spread/README.md): Event-mean spread in ticks; improve valid parent quotes inside the current spread, never cross.

## 2. Method

[Parent request](../runs/20261108T004538745514Z-085af8d52af4/request.json); byte-preserved `baseline.py`, hash `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`. Newly replay this baseline on the identical native five-fold expanding plan: train [1095,3600000000) us only; initial fraction .375; fixed historical weights with model availability 1us; execution observer. No new coefficient-fitting claim. Flat/cold strategy and account resets, prefix market warmup; no validation/test or submissions.

The default flow detector/action must reproduce the old pressure run `20261108T004710779212Z-1779a2c3ec4e` (166935 PnL) exactly. Disabled augmentation must match original parent metrics, curves and ordered streams. These are correctness checks, not new independent evidence. No economic results before source and configurations are committed.

Direction, window, enter, exit and response parameters are explicit. Quote/depth/microprice/age/spread use trailing event means; flow is matched-volume ratio; OFI is trailing best-level OFI normalized by current total touch depth; momentum is an as-of midpoint lag; burst counts touch-changing callbacks. All windows are left-open/right-closed in original event order. Timeout/cooldown, empty-book and callback-gap handling are causal. The event-mean convention can weight busy periods more heavily; it is not a time-weighted mean.

Cap response levels preserve the parent's cancel/send latency and oversubscription/race handling. Stronger pull applies only when that whole side opens inventory; it does not cancel reducing-side quotes. Spread responses preserve parent target=0 and never cross. IOC policy and hard/soft inventory settings are held fixed; their realized path can still change when quotes alter matching.

Criterion for a feature candidate: >=2% gain vs newly replayed joint6, >=3/5 wins, no higher aggregate penalty or maximum sampled fold drawdown, and better aggregate PnL than its predeclared reversal/timing control. An `advance` is development triage, never automatic promotion. Unmatched 2s timing controls have a different activation distribution. No p-value or private-data robustness claim.

## 3. Results

Not run. Preserve results in central runner records and refresh generated catalog views on main. Decision pending.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Registered 92-evaluation one-factor plan | Not run |

Preflight: a new --no-checkout worktree initially had no populated index; a failed setup command created an empty-tree checkpoint on this isolated branch. The parent tree was restored in a following commit before any measurements; main was unaffected and history was preserved. A hand-calculated microprice fixture was corrected from 0.5 to 0.375 for its two-event mean, before source/configuration freezing.

Operational checkpoint: shared free disk space dropped below the runner guard during flow cases. All completed central records were retained, including cases whose futures finished after the orchestration exception. Resume discovers only exact frozen configs from their canonical requests; no settings changed. Rebuildable, unhashed native .so copies are removed after each completed run to bound scratch storage; hashed sources/results remain intact. The guard is 100 MB before a new case, and every started future is retained before reporting an operational failure.

A second storage guard paused the study after three full families and four microprice cases, before starting the remaining six settings. The user freed space (~4 GB available) and the identical frozen plan resumed, retaining 36 completed configurations with no economic reruns or parameter changes.
