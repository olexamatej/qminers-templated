# HB5 cross-validation

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · medium. Zpětně doplněno v [attribution.json](../attribution.json): Manual CV run request.json files; experiment_tools.attribution.resolve_attribution live-session output before registration.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

All **15/15 validation runs** completed, followed by one frozen final replay. See the [comparison report](COMPARISON.md) for every fold, aggregate tables, regime diagnostics, limitations and reproduction commands. [Selected configuration](selected_configuration.json): unchanged HB5 trading rules with its forecast refitted on eligible observations in [0,9600), using the winning expanding protocol. Final replay PnL: **135233.00**, penalty 50.00, sampled drawdown 502.00. No tuning after final.

All folds were profitable. Expanding averaged 70389.28 per 1200 s versus rolling 69321.60 (four paired wins, one identical first-fold tie). Purged K-Fold averaged 110931.83 per 1920 s and remains supplementary future-training evidence. Forward folds cover [3600,9600), while purged folds cover [0,9600); raw means are not directly comparable. Peak observed development inventory was 200, beyond the ±100 penalty-free band; penalties are included. Official private scores are unavailable.

Decision: **archive** as a completed robustness study; no strategy promotion or competition submission. Earlier policy/feature selection and HB5 whole-tape access prevent claims of a pristine OOS test. The prior exposure cannot be repaired by a new split of the same data.

Validation: 12 native split/replay tests and 9 Python-reference replay tests passed; the final combined split/replay/catalog suite passed 23 tests, and `catalog --check` reported no stale views. Saved audits recompute all training masks, check zero forbidden information overlap, source identity, competition settings, native backend and validation endpoints. Identical first expanding/rolling folds reproduce exactly. The final mask independently excludes every information endpoint at/after 9600 s. Engine source/tests establish prefix replay without strategy callbacks, price-time/FIFO matching, 5 ms pending actions, private inventory accounting, sweep markout and EOF drain; no engine changes were made.

Engine references: `simulator/simulator.py:753` (`run` prefix/window behavior), `OrderBook` and matching methods (FIFO), `_activate_pending_orders_up_to` (latency/action order), `_private_notify` / `_notify_fill` and fill accounting (callbacks/inventory), `_mark_out_value` / `_mark_to_market_pnl` (sweep PnL), and `tests/test_replay_windows.py`. Risk/latency settings are explicit in every `request.json`; the implementation commit and captured policy snapshot identify the measured code. The original registered CSV SHA-256 is unchanged. Feature extraction retained 3528402 valid two-sided callbacks from development only; invalid-book callbacks are excluded consistently with the parent fitter.

Reusable [timestamp split utilities](../../experiment_tools/time_splits.py), [runner](run.py), [method configurations](configs/), [post-evaluation reporter](report.py), [preflight attempts](preflight.json), [extraction metadata](extraction.json), and [run records](runs/20261107T165947217769Z/) are retained. Bulk training arrays remain ignored under `logs/hb5-cv-features/`; regenerate them with the runner. Custom-window records use the skill's manual format because the standard runner deliberately enforces the old partition. The generated index consequently reports zero central-runner runs and points here for the manual records; the immutable original dataset/final records were not altered.

| UTC / attempt | Member / model / effort | Work and result |
| --- | --- | --- |
| 2026-11-07 16:55 / preregistration | olexamatej / gpt-6.1-sol / medium | Registered hypothesis and selection rule before measurements; implementation commit `4c81344`. |
| 2026-11-07 16:59 / development batch | olexamatej / gpt-6.1-sol / medium | 15 successful actual-data runs, all positive. Initial directory-path preflight failure and native build retry retained in `preflight.json`. |
| 2026-11-07 / final replay and audit | olexamatej / gpt-6.1-sol / medium | Expanding selected before opening final; 135233.00 PnL. No subsequent tuning; all masks audited. |

## User-requested continuous full-tape replay (follow-up, registered before run)

Run the already selected configuration in `selected_configuration.json` unchanged on the entire actual CSV, [0,12000), with one account and continuous order/feature/online-calibration state. No refitting or tuning. This combines development and final data and overlaps the forecast's fit interval, so it is an in-sample/exposed full-tape replay, not a replacement OOS estimate. Preserve the prior fold/final records. Attribution: olexamatej / gpt-6.1-sol / medium. Results: **694498.73 PnL**, **57.875/s**, all **4411336 events** processed, sampled DD 638.00, penalty 1019.27. See [full replay report](FULL_REPLAY.md) for metrics, frozen inputs, curves and exact reproduction command.
