# r3-20261108-005942z-feature-sensitivity — Feature-by-feature lifecycle and response sensitivity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T011040899651Z-fe195e781c13](../runs/20261108T011040899651Z-fe195e781c13/outcome.json) | fs-disabled | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T011040902208Z-dfcd3b07347d](../runs/20261108T011040902208Z-dfcd3b07347d/outcome.json) | fs-parent | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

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

Completed **92 unique configurations and 460 scored folds**, retaining every fixed setting. Disabled and flow-center parity passed before economic interpretation. [All values and parameters](sensitivity.json), [CSV](sensitivity.csv), [run identities](run_index.jsonl).

| Feature | Center PnL | Best tested setting | Best PnL | Δ joint6 | Wins | Penalty | Max fold DD | Advancing settings |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [flow](../r3-20261108-005942z-feature-flow/README.md) | 166935 | window-long | 168059 | +2469 | 5/5 | 500 | 6358 | 0 |
| [touch](../r3-20261108-005942z-feature-touch/README.md) | 168388 | window-long | 168419 | +2829 | 4/5 | 500 | 5931 | 0 |
| [depth](../r3-20261108-005942z-feature-depth/README.md) | 167382 | response-more | 168090 | +2500 | 2/5 | 500 | 6598 | 0 |
| [microprice](../r3-20261108-005942z-feature-microprice/README.md) | 168392 | entry-strict | 168647 | +3057 | 4/5 | 500 | 6568 | 0 |
| [ofi](../r3-20261108-005942z-feature-ofi/README.md) | 168004 | entry-loose | 168122 | +2532 | 5/5 | 450 | 6497 | 0 |
| [momentum](../r3-20261108-005942z-feature-momentum/README.md) | 166336 | exit-slow | 168724 | +3134 | 5/5 | 550 | 6488 | 0 |
| [age](../r3-20261108-005942z-feature-age/README.md) | 167336 | response-more | 167581 | +1991 | 4/5 | 500 | 6598 | 0 |
| [burst](../r3-20261108-005942z-feature-burst/README.md) | 165577 | exit-slow | 165634 | +44 | 2/5 | 500 | 6598 | 0 |
| [spread](../r3-20261108-005942z-feature-spread/README.md) | 154216 | response-less | 165590 | +0 | 0/5 | 500 | 6598 | 0 |

The center and paired one-factor changes are the measured mechanisms. A best setting at a tested boundary does not establish an optimum, and independently helpful settings must not be silently stacked. Advance flags apply the original 2%/three-wins/risk/control screen; they are a work filter. This study adds 90 development trials to earlier exposure, so ranking maxima is especially susceptible to selection and concentration effects. No validation/test, final confirmation, private evaluation or submission was opened.


| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08T01:03:23.823669+00:00 | LufyCZ / gpt-6.1-sol / xhigh | Registered 92-evaluation one-factor plan | Not run |

Preflight: a new --no-checkout worktree initially had no populated index; a failed setup command created an empty-tree checkpoint on this isolated branch. The parent tree was restored in a following commit before any measurements; main was unaffected and history was preserved. A hand-calculated microprice fixture was corrected from 0.5 to 0.375 for its two-event mean, before source/configuration freezing.

Operational checkpoint: shared free disk space dropped below the runner guard during flow cases. All completed central records were retained, including cases whose futures finished after the orchestration exception. Resume discovers only exact frozen configs from their canonical requests; no settings changed. Rebuildable, unhashed native .so copies are removed after each completed run to bound scratch storage; hashed sources/results remain intact. The guard is 100 MB before a new case, and every started future is retained before reporting an operational failure.

A second storage guard paused the study after three full families and four microprice cases, before starting the remaining six settings. The user freed space (~4 GB available) and the identical frozen plan resumed, retaining 36 completed configurations with no economic reruns or parameter changes.

## What the one-factor changes established

- **Flow:** 200ms gained 2,469 (five paired wins), 100ms 1,345, 50ms −142. Changing .7 entry to .5/.9 moved PnL much less. Preserve existing queues: pure-opening quote pulls lost 3,242 and raised penalty from 500 to 550.
- **Touch imbalance:** 40ms gained 2,829, 20ms 2,798 and 10ms 2,221. Loose .5 entry lost 427; .7/.9 were better. Standard opening caps beat half-strength and existing-quote pulls. The 40ms setting has four paired wins and lowers maximum sampled fold DD from 6,598 to 5,931.
- **Visible depth imbalance:** best raw gain 2,500 uses stronger pure-opening pulls, but wins only two folds. Several equal aggregate PnLs still have different ordered execution streams. It is weaker evidence than the headline suggests.
- **Microprice offset:** tightening event-mean entry from .35 to .5 ticks gained another 255, reaching +3,057 (four wins; penalty 500, DD 6,568). Loosening to .25 lost 444 overall. This is a risk-compliant tested point, below the 2% gain floor.
- **OFI:** all forward settings were positive against joint6, but reversal gained 2,936 versus at most 2,532 forward. This does not support the assumed directional interpretation in this policy. Keep the control visible.
- **Momentum:** waiting for a small opposite move (exit −.25 ticks) instead of exiting at flat 100ms momentum gained +3,134, versus +746 center. It also raises penalty to 550, failing the risk screen. Entry .25 versus .5 and exit .25 versus 0 have identical action/private streams; half-tick price resolution makes those particular boundaries redundant.
- **Quote age:** center gained 1,746; stronger pure-opening pulls 1,991. A 40ms window and a fast .5 recovery performed worse than the center. The direction control lost 316. Gains remain modest.
- **Bursts:** the best gain was 44, with only two positive paired folds. More persistent/broader gating mostly lost money. No useful incremental quote-cap result was demonstrated.
- **Spread:** forcing one/two ticks of improvement on the event-mean wide-spread condition lost 10,555–17,126 across all eight nonzero-improvement settings. Zero improvement reproduces original actions/private events. The 2s-late control gained 1,873, so this is a failure of the tested conditional price response, not proof that every quote-improvement policy fails.

Practical shortlist for further independent questions: flow at 200ms for consistency, touch imbalance at 40ms for the tested risk/PnL tradeoff, and microprice entry .5 ticks for the largest risk-compliant raw gain. These are uncombined, development-selected settings. **No candidate passed the fixed screen, no active strategy was changed, and no holdout was opened.** The full results are retained rather than relabeled as a successful optimization.

### Reproduce and reuse

`check.py` runs fixture/constructor checks; `check.py <existing feature pack>` repeats the causal full-stream parity check. `run_study.py` reads exact completed frozen records before launching missing cases; after completion it reuses all 92 outcomes. `summarize.py` regenerates the machine-readable sensitivity table, per-feature reports and a local offline chart at `data/tape_toolbox/feature-sensitivity-v1/sensitivity.html`. Replay changed sources or a new engine only through newly registered configs and a matched baseline. The pure-standard-library [feature recorder](feature_state.py) is byte-embedded in [the standalone strategy](strategy.py); `check.py` verifies their identity.

### Final checkpoint

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:34 UTC | LufyCZ / gpt-6.1-sol / xhigh | Completed all 92 frozen configs / 460 folds; compared every setting against the same parent and its family control | All below gain/risk/control screen; retain sensitivity findings and archive fixed grids |
