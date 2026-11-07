# HB5 cross-validation

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypothesis (registered before measurement)

HB5's unchanged trading policy with train-only refitting of its existing linear forecast will earn positive penalty-adjusted PnL in all five folds of each requested validation protocol. Failure in any fold refutes this narrow stability criterion; this is not a significance test.

Member / exact model / effort: olexamatej / gpt-6.1-sol / medium (session attribution resolver).
Branch: `experiments/r1-20261107-165500z-hb5-cross-validation`.
Parent: [HB5 promotion](../r1-20261107-164500z-hb5-promotion/README.md), source `strategies/hybrid_mm_hb5.py`, SHA-256 `f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58`.
Baseline: that exact HB5 execution policy and parameters; no competing strategy or parameter search.

User-requested protocol supersedes ordinary research window restrictions for this task only: five 1920-second purged blocks over [0,9600), five expanding and five rolling 1200-second validations beginning at 3600 seconds. The immutable original dataset manifest is preserved. [9600,12000) remains closed to this experiment until a final configuration has been selected. Prior team and HB5 whole-tape access is documented in the parent and [exposure audit](../../research/experiment_alignment_20261107/exposure-audit.json): this cannot be called an unseen holdout.

## 2. Mechanism and protocol

HB5 is not purely rule-based: shipped linear coefficients were fitted on [0,4740), and its take threshold adapts causally from matured one-second outcomes. Refit only the existing 25-feature de-meaned-target least-squares forecast for each training set, as in [fit_v2.py](../r1-20261107-135000z-hybrid-mm/research/fit_v2.py). Keep every trading constant fixed. Online calibration remains part of the deployed algorithm, reset to its prior at each validation start; it sees only already matured observations within that run.

Training feature/label intervals must remain inside one training component. Maximum finite feature lag is 60 s; target endpoints are +0.005 s and +1.005 s. Purging also accounts for last-mid-change features with potentially longer dependency by tracking the actual prior mid change used by the 60-second lag. Add a 0.005 s execution embargo on each side of validation. Strategy orders and inventory have unbounded possible lifetimes, so a finite embargo cannot sanitize carried strategy state: no such state is carried. Reconstruct external market/FIFO history from time zero without strategy callbacks, then use a new strategy/account for each run. Training feature extraction uses only market replay, with no synthetic data or fitted transforms. Validate all dependency intervals before fitting.

Selection rule fixed before results: choose the forward-only method with the larger mean PnL/s on their identical validation windows, tie breaks to expanding for greater training coverage. Fit once more on that method's final training interval (expanding [0,9600), rolling [6000,9600)); then run the requested final interval once, with no tuning afterwards. Purged K-fold is supplementary because it permits future training data. Historical policy/feature selection on this tape prevents claims of wholly independent OOS research even after coefficient refitting.

Use the native simulator with CLI competition settings, its prefix reconstruction, EOF pending-action drain, sweep liquidation markout, and penalty-adjusted PnL. Official private competition score is unavailable locally; report local objective PnL separately. No core strategy or matching changes. Custom window runs use the skill's manual evidence format because the standard runner enforces the original immutable partitions.

## 3. Results after running

Not run. Preserve all 15 attempts, training coefficients/masks, source/data identities, sampled curves, metrics, failures, environment and exact commands. Report per-fold/aggregate results and distinguish duration effects. No strategy promotion or competition submission.
