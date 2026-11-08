# HB8 Round-2 Upgrade Plan and Synthetic-Data Strategy

## Executive summary

HB8’s Round-2 problem is not a generic “higher-volatility” problem; it is a **scale-mismatch problem concentrated in the forecast-to-action interface**. The passive engine is operating in a market whose event rate, order lifetime, depth and insert/cancel mix are remarkably similar to Round 1, while 1-second volatility has jumped from 0.93 to 2.90 ticks, wide spreads are materially more frequent, and post-trade continuation is roughly twice as large. That combination argues against rebuilding the maker core and strongly favors recalibrating the take sleeve, forecast gain, expert selection and inventory policy. HB8’s own history supports that diagnosis: passive-policy gains have hit a ceiling, whereas the U blend and R regime switch generated the transferable improvement. fileciteturn0file0

The highest-priority change is to replace the fixed `Z_TAKE_TH = 0.9` decision with a **volatility-normalized, tail-probability gate**, while separating forecast calibration from realized-volatility scaling. Second, enable a clipped online forecast-gain layer and expand R from a binary switch to a small ensemble of deliberately different experts, but only after refitting the Round-2 experts on the [0,3600) training window. Third, make take size and the decision to destroy queue priority functions of expected edge, inventory and queue value rather than binary “take/cancel/requote” actions. Fourth, introduce a state-dependent inventory budget and wide-spread maker policy; the current full-band policy spends too much time at ±100 for a tape with 159.5-tick drawdowns. The synthetic-data investment should be narrow: keep symmetry/price-shift augmentation only if it passes strict walk-forward ablations, invest modestly in **stress-tape generation**, and do **not** spend scarce competition time building realistic endogenous market-impact simulation because the competition replay is explicitly non-reactive. Queue-reactive simulators are well suited to robustness testing because they condition order-flow intensities on LOB state and can generate alternative liquidity regimes, but synthetic data should be treated as a distributional stress tool rather than substitute training truth. citeturn965200search0turn965200search1

## Diagnosis and benchmark

The central empirical asymmetry is unusually clean. Round 2 preserves approximately 365 events/s, near-identical interarrival times, similar depth, nearly the same 51/49 insert/cancel mix and essentially unchanged short order lifetimes, yet 1-second mid volatility is 3.1× higher, wide spreads occur 12.5% of the time, and post-trade continuation is materially stronger. The signal hierarchy also survived: touch order-count imbalance remains materially more predictive than volume imbalance. This means the **microstructure machinery transferred better than the scale of the target variable**. fileciteturn0file0

HB8’s largest fragility is therefore the use of tick-valued point predictions directly inside three absolute-valued policies: fair-price displacement, ENTRY thresholds and the take threshold. The existing `CAL_*` corrects forecast slope but cannot by itself distinguish “the model is well calibrated but volatility tripled” from “the model has become overconfident.” Its regression-through-origin state should remain useful, but it should no longer be the sole scaler of the action threshold. fileciteturn0file0

A second structural issue is queue value. HB8 destroys its own resting priority before sending an IOC. In a FIFO book, queue position has economic value because it changes both expected execution and adverse-selection exposure; published queue-valuation work finds that positional value can be economically material, and latency can erode the usefulness of predictive order placement. citeturn993546search11turn993546search2 This matters especially here because HB8 has unusually valuable queue positions: market orders disappear quickly, and the strategy deliberately rides quotes to the front. fileciteturn0file0

Direct competitors’ algorithms and KPIs are not available, so inventing a five-team competitor comparison would be misleading. The relevant benchmark set is instead the observable strategy frontier plus literature-derived best practices:

| Benchmark | Forecast/action design | Pricing / positioning | Channel / execution | Observed or implied KPI |
|---|---|---|---|---|
| HB5 | Base forecast + calibrated gated taking | Full-band touch maker | LIMIT + IOC | R1 validation 141,107 |
| HB8 | U blend + R expert switch | Forecast-shifted touch quoting | LIMIT + gated IOC | R1 validation 144,073; full tape 724,383 |
| 1 s hindsight IOC | Future-aware taker | No maker queue | IOC only | 285,229 full tape |
| Taker DP bound | Dynamic-programming taker upper bound | No passive spread capture | IOC | 349,084 |
| Perfect-foresight oracle | Full future information | Unattainable benchmark | Idealized | 2,043,723 |
| Queue-reactive best practice | State-dependent order intensities | LOB-state conditional | Simulated LOB | Useful for execution/stress simulation, not direct alpha citeturn965200search0 |
| Queue-value best practice | Hold/cancel based on queue value | Explicit FIFO-position value | LIMIT routing/cancellation | Avoids destroying valuable priority indiscriminately citeturn993546search11 |
| Probabilistic forecast best practice | Conditional quantiles / intervals | Action on tail probability | Model-independent | Better suited than constant-variance assumptions under heteroscedasticity citeturn479171search0turn479171search1 |

The observed benchmark figures and HB8 mechanics come from the supplied strategy record. fileciteturn0file0

## Ranked HB8 upgrades

The PnL ranges below are **priors for prioritization, not claimed backtest results**. They assume isolated testing against the 144,073 validation bar; interactions mean the deltas are not additive. The HB5 reference is 141,107. fileciteturn0file0

| Rank | Upgrade | Layer | Expected isolated Δ vs HB8 | Δ vs HB5 bar after change | Risk |
|---|---|---|---:|---:|---|
| 1 | Vol-normalized probabilistic take gate | 3 | +5k to +12k | +8.0k to +15.0k | Medium |
| 2 | Gain shrinkage + Round-2 multi-expert R | 4–5 | +3k to +9k | +6.0k to +12.0k | Medium |
| 3 | Edge/inventory/queue-aware take sizing and take-vs-keep | 1, 3 | +2k to +7k | +5.0k to +10.0k | Medium |
| 4 | Dynamic inventory budget rather than permanent full-band saturation | 1–2 | +2k to +6k | +5.0k to +9.0k | Medium-high |
| 5 | Explicit wide-spread maker regime | 2, 5 | +1.5k to +5k | +4.5k to +8.0k | Low-medium |
| 6 | Round-2 refit + U-feature ablation | 4 | +1.5k to +5k | +4.5k to +8.0k | Low |
| 7 | Regime-adaptive cooldown/freshness | 3 | +1k to +4k | +4.0k to +7.0k | Low |
| 8 | Terminal inventory schedule | 1–3 | +0.3k to +2k | +3.3k to +5.0k | Low |

### Vol-normalized probabilistic take gate

Replace the current comparison

`abs(pred) >= 0.9 / cal_r`

with a standardized edge:

\[
z_t=\frac{\hat\mu_t}{\hat\sigma_t},
\]

where `sigma_t` is a causal EWMA or rolling RMS of 1-second mid moves. Keep a floor so `sigma_t` cannot collapse in quiet periods. The first cheap implementation is not a full probabilistic model:

\[
\text{take if } \operatorname{sign}(\hat\mu_t)\text{ aligned and }
\frac{|\hat\mu_t|-\text{crossing cost}-\text{queue option value}}
{\hat\sigma_t} > z^*.
\]

Fit `z*` only on [0,3600), with a small grid such as 0.25, 0.35, 0.45, 0.60. Preserve `CAL_*` as a **separate calibration multiplier**:

\[
\mu_{\rm action}=g_{\rm cal}\hat\mu,\qquad
g_{\rm cal}=\operatorname{clip}(\widehat{\beta},0,1.25).
\]

Do not divide the threshold by calibration slope. A volatility shift and a forecast-calibration failure are distinct events and need distinct state variables.

A stronger version fits linear conditional quantiles, for example q=.70/.80/.90, offline on the Round-2 train split. `QuantileRegressor` is available in scikit-learn and explicitly targets conditional quantiles using pinball loss; quantile regression is useful when errors are heteroscedastic or non-normal, precisely the failure mode created by the regime change. citeturn479171search0turn479171search1 Ship only coefficients. At runtime the cost is three dot products, and take when the relevant directional quantile clears the one-tick economic hurdle.

Why this is not refuted: the prior threshold sweep was flat over 0.80–0.90 **within the old scale**; it never tested a 3× volatility jump. fileciteturn0file0

Success criteria: positive validation Δ, take volume not more than ~2× HB8 absent commensurate PnL improvement, no material rise in penalty time, and acceptable performance under `pred×1.3` and `pred×1.6`.

### Gain shrinkage and a small multi-expert R

Enable the already-computed skill slope, but use it as a clipped soft gain rather than a binary trust flag:

\[
g_t=\operatorname{clip}(\widehat{\beta}_{EWMA},0,1.1),
\quad
pred_t=g_t\,pred^{mix}_t.
\]

Use a faster τ than the current 180 s initially—test 30, 60 and 120 s on the training window—because a 15-minute opening sell-off makes a 60-second warm-up economically significant. Do not remove the warm-up completely: make the first 30–60 seconds use `g=0.5` or take-disabled rather than `g=1`.

Then replace the two-expert R system with only **three or four meaningfully heterogeneous experts**:

| Expert | Purpose |
|---|---|
| E0 | Round-2 refit of the lean base features |
| E1 | Round-2 refit of the U-rich features |
| E2 | Short-horizon 100–250 ms flow/trade-impact expert |
| E3 optional | Old-tape alternate retained solely as cross-regime insurance |

Use exponential loss weighting,

\[
w_k\propto\exp(-\eta L_{k,t}),
\]

with EWMA losses, preferably standardized by realized target variance. Exponential expert aggregation is designed to reweight models online and shorter windows allow faster adaptation to non-stationarity; regime-dependent forecast combinations have a long theoretical basis. citeturn993546search4turn993546search12

The critical change is that both primary experts should be **refit on Round-2 train**, rather than asking the old-tape alternate to solve a new regime accidentally. Keep the old-tape expert only because it already demonstrated useful failure-mode diversity. fileciteturn0file0

### Queue-aware take sizing and take-vs-keep

The current take operation treats a 200-lot IOC as the default response after crossing a threshold. Replace this with:

\[
q_{\rm take}
=
\min(q_{\max},
q_{\rm free},
q_{\rm touch})
\times
s_{\rm edge}
\times
s_{\rm inventory}.
\]

A simple implementation is three bins:

`edge_z < 0.45 → 0`, `0.45–0.8 → 50–100`, `0.8–1.2 → 100–150`, `>1.2 → up to 200`.

Increase size if the take reduces dangerous inventory; cut size sharply if it extends inventory toward the ±100 penalty-free boundary.

Before cancelling a front-of-queue quote, estimate its rough hold value from four cached quantities: lots ahead, recent opposite IOC flow, recent cancellations ahead, and forecast direction. If the quote is close to the front and the take is only marginal, **keep the resting quote and skip the IOC**. FIFO queue priority has measurable option value, and queue position interacts strongly with adverse selection and inventory management. citeturn993546search11turn993546search8

The cancel race should not automatically be “fixed.” A fill during the 5 ms cancel latency can be beneficial if it reduces inventory or occurs before the predicted move. Track these races explicitly:

`cancel_sent → fill_before_cancel`, signed 1 s markout, inventory effect, and PnL contribution.

Only add a special race guard if the empirical race markout is negative.

Deeper multi-level taking should be a **second-stage experiment**, triggered only when both `z` and calibrated expected move exceed the cost of crossing the additional level. Do not deploy it just because Round-2 volatility is higher.

### Dynamic inventory budget

The empirical fact that |I| is at 100 through most of the distribution means the current system is not “inventory neutral”; it is usually carrying the maximum penalty-free directional exposure. fileciteturn0file0 That was tolerable under roughly one-tick 1-second volatility but becomes materially more dangerous under 159.5-tick peak-to-trough movement.

Define a target soft band:

\[
I_{\max,t}
=
100
\times
f(\sigma_t,\;|pred_t|,\;\text{expert confidence}).
\]

Initial candidate:

`Imax = 100` when forecast confidence is high and aligned with current inventory; `70` in ordinary state; `40–50` when volatility is top-quartile and forecast confidence is low or experts disagree.

The mechanism should modify **quote size**, not continuously cancel and reprice, because destroying queue priority is expensive. Reduce replenishment on the inventory-increasing side; preserve or enlarge the inventory-reducing side.

A cleaner policy is:

\[
q_{side}=q_0
\cdot
\operatorname{clip}
\left(
1-\lambda\frac{sI}{I_{\max,t}},
0.15,
1.5
\right).
\]

This directly addresses the weakness without replacing the proven full-band structure.

### Explicit wide-spread maker regime

HB8 currently reduces forecast fair-shift strength when spread ≥2, but wide spreads now occur 12.5% of seconds rather than being a corner case. fileciteturn0file0 Treat this as a separate maker state.

Do **not** begin taking across wide spreads. Instead test three passive policies on training data:

`W0`: current behavior;  
`W1`: join one tick inside only when standardized forecast points toward that side and touch depth is large;  
`W2`: asymmetric inside-spread improvement only on the inventory-reducing side.

This is one of the lowest-risk experiments because a wider spread creates passive margin but also exposes the maker to selection. Prediction-aware limit-order placement is consistent with the broader literature on using expected flow to reduce adverse selection, but latency reduces the value of aggressive repositioning. citeturn965200search5turn993546search2

Re-express ENTRY thresholds in σ units as well. The current `[−0.6,−0.1)` interval is meaningful only in the Round-1 prediction scale. Test something like `side*pred/sigma ∈ [−0.30,−0.05)` rather than scaling the old tick values mechanically by 3.1.

### Round-2 refit and U-feature ablation

Do this before inventing more features. The ~103-feature U block should be ranked by **incremental walk-forward value**, not in-sample coefficient magnitude.

Use time-ordered folds inside [0,3600), for example:

`train 0–1200 → test 1200–1800`,  
`train 0–1800 → test 1800–2400`,  
`train 0–2400 → test 2400–3000`,  
`train 0–3000 → test 3000–3600`.

For each feature family, measure:

1-second MSE, high-|move| pinball/Brier loss, take-trigger precision, and downstream PnL using frozen action logic.

The objective is not maximum R². Round-2’s crude OLS R² is only 0.008, while the strategy’s economic edge is concentrated in tails. fileciteturn0file0 A feature that improves ordinary squared error but degrades extreme-move ranking should be removed from the taking expert.

### Regime-adaptive cooldown and freshness

Keep the 100 ms post-mid-change freshness gate as the default because it has already transferred across two tapes. fileciteturn0file0 Modify the 200 ms take cooldown instead.

Use a state schedule:

`300–500 ms` when experts disagree or calibration is deteriorating;  
`200 ms` normal;  
`100 ms` only when standardized edge is extreme, liquidity is deep, and recent take markout is positive.

Track realized post-take 100 ms / 1 s markout by edge bucket. This lets the cooldown respond to **economic decay**, not raw event rate.

### Terminal inventory schedule

Because final inventory is swept against opposite-side market liquidity, a large terminal position has asymmetric liquidation cost. fileciteturn0file0 Starting 60–120 seconds before the known tape end, progressively reduce the soft band and favor inventory-reducing passive fills. Avoid unconditional final-second IOC liquidation: compare the known markout sweep cost with the cost of crossing before expiry.

A simple schedule is `Imax 100 → 60 → 30 → 10` over the last 120/60/20/5 seconds, with active IOC only if projected terminal sweep is worse than current executable liquidity.

## Prioritization and validation protocol

The best sequencing is determined less by theoretical importance than by **interaction risk**. Change one forecast/action interface at a time before altering the passive core.

| Initiative | Impact | Effort | Cost | Model risk | Priority |
|---|---:|---:|---:|---:|---:|
| Vol-normalized take gate | Very high | Low | Low | Medium | P0 |
| Round-2 refit + gain shrinkage | High | Low | Low | Medium | P0 |
| Tail/quantile expert | High | Medium | Low | Medium | P0 |
| Queue-aware sizing / hold-vs-take | High | Medium | Low | Medium | P1 |
| Dynamic inventory budget | High | Medium | Low | Medium-high | P1 |
| Wide-spread regime | Medium-high | Low | Low | Low-medium | P1 |
| Adaptive cooldown | Medium | Low | Low | Low | P2 |
| Terminal schedule | Low-medium | Low | Low | Low | P2 |
| Full synthetic queue simulator | Medium | High | Medium | High | P3 |

Every candidate should pass the same frozen ladder:

**Train selection:** tune only on [0,3600).  
**Validation:** one shot on [3600,4800).  
**Test:** untouched until candidate freeze.  
**Cross-market:** old tape versus HB5 and HB8.  
**Stress:** `pred×1.3`, `pred×1.6`, 10 ms latency, flow×2.  
**Operational invariants:** no risk-limit violations, runtime comfortably under 15 minutes, controlled take count, penalty incidence and terminal inventory. fileciteturn0file0

A candidate should not be promoted merely because validation PnL is higher. Require at least three of four: higher total PnL, higher take PnL per lot, lower downside under `pred×1.6`, and no degradation on the old tape larger than roughly 2–3%.

The key diagnostic dashboard should separate:

| KPI | Definition | Why it matters |
|---|---|---|
| Take precision | `% takes with signed 1 s markout > crossing cost` | Tests tail model |
| Take PnL/lot | Realized sleeve PnL / IOC lots | Separates quantity from quality |
| Calibration slope | EWMA `Σ pred·y / Σ pred²` | Detects gain error |
| Standardized residual RMS | RMS `(y−pred)/sigma` | Separates vol from calibration |
| Expert entropy | `−Σw log w` | Shows regime uncertainty |
| Inventory exposure | `E|I|`, p95/p99, time at ±100 | Measures risk concentration |
| Queue destruction rate | Cancel-front-for-take events / takes | Quantifies lost queue option |
| Cancel-race markout | 1 s markout of fills after cancel sent | Determines whether races hurt |
| Wide-spread maker PnL | PnL while spread ≥2 | Validates special regime |
| Penalty seconds | Time outside ±100 | Hard downside KPI |

## Synthetic-data verdict

### Forecast augmentation: small, controlled investment

Your block-level **constant price shift** is economically sensible because it tests translation invariance without changing relative book geometry. Mirroring is also reasonable because the underlying flow is reported as strongly buy/sell symmetric. fileciteturn0file0 However, neither transformation creates new predictive information; they primarily regularize representation.

Keep them only if the augmented model beats a **size-matched null augmentation** under time-ordered validation. Recent financial synthetic-data research emphasizes exactly this bias–variance issue: synthetic samples can reduce estimation variance but can also shift the effective training distribution and hurt directional prediction when synthetic realism is imperfect. citeturn993546search0

Add at most two cheap augmentations:

**Volume jitter:** multiply whole-level or order volumes in a block by a lognormal factor near 1, then round and preserve signs/ranks. Do not jitter rows independently; that destroys queue/lifetime structure.

**Mild time warp:** scale all event-time gaps within a block by a constant 0.8–1.25 while keeping event ordering and computing labels from the unwarped source before transformation. Use only for feature families expressed in event flow or normalized rates; otherwise it silently changes the prediction horizon.

Avoid random queue shuffling. FIFO queue position is economically meaningful, so arbitrary permutations can erase exactly the structure HB8 exploits. citeturn993546search11

The honest test is nested walk-forward:

real-only model versus real+augmentation versus size-matched duplicated-real control. Promote augmentation only if it improves tail loss and strategy PnL across several temporal folds, not merely aggregate MSE.

**Verdict: worth a few hours, not a major workstream.**

### Synthetic tapes: worthwhile as policy stress tests

This is the most attractive synthetic-data use case.

The simplest useful generator is not a neural generator. Fit a **queue-reactive event model** to training data. Queue-reactive models treat order arrivals, cancellations and liquidity consumption as state-dependent point processes and were developed specifically to reproduce LOB dynamics and support market simulation and transaction-cost analysis. citeturn965200search0 The older Cont–Stoikov–Talreja framework is even simpler and can compute short-term execution and price-move probabilities from an estimated stochastic LOB. citeturn965200search1

For a hackathon implementation, use an empirical semi-parametric generator:

1. Estimate event-type probabilities conditioned on spread bucket, touch-depth bucket and imbalance bucket.
2. Estimate size distributions separately for LIMIT, cancel and IOC.
3. Estimate level displacement from the touch.
4. Estimate cancellation lifetime distributions by depth bucket.
5. Add an exogenous reference-price regime process controlling drift and volatility.
6. Replay sampled events through your exact matching engine.

Then deliberately create regimes rather than pretending to generate “realistic future markets”:

| Synthetic regime | Change |
|---|---|
| High-volatility | 1 s σ ×2, ×3, ×4 |
| Wide-spread | Force 20–35% time spread ≥2 |
| Trend | Persistent negative or positive reference drift |
| V-reversal | Trend sign change after 10–20 min |
| Thin touch | Reduce touch depth 50–75% |
| Heavy-tail size | Increase p99 LIMIT/IOC size |
| Fast flow | Interarrival ×0.5 |
| Weak signal | Attenuate imbalance → future-move relationship |
| Inverted signal | Flip part of forecast relationship |

The acceptance criterion is **not synthetic PnL level**. It is whether strategy ranking and failure modes behave sensibly:

HB8 versus candidate rank stability, expert-weight trajectory, calibration-gain response, take firing rate, PnL/lot, time at ±100, penalty seconds and terminal inventory.

This is precisely where synthetic data adds value: the expert selector can be tested against constructed distribution shifts before Round 3/4 arrives.

**Verdict: highest-value synthetic investment after the immediate Round-2 upgrades.**

### Market-reaction simulation: do not build for optimization

The competition’s replay explicitly does not respond to your actions. fileciteturn0file0 An endogenous agent-based impact simulator would therefore optimize the strategy against a market mechanic that is absent from scoring.

There is academic value in agent-based and endogenous-impact models, and richer LOB models can preserve price-time consistency and market-order effects. citeturn965200search2turn965200search3 But for this competition that model mismatch makes them poor candidates for parameter selection.

Use one crude adverse-selection stress only: after each large IOC, shift the synthetic future reference path adversely by 0–1 tick with a configurable probability. If HB8 survives, useful. Do not tune to it.

**Verdict: stress-testing only; near-zero expected competition payoff from a full market-reaction simulator.**

## Implementation roadmap and experiments

A literal 6–12-month roadmap is not decision-relevant for a 24-hour competition with new tapes arriving within hours; the appropriate implementation horizon is the next **6–12 hours / submission cycles**. fileciteturn0file0

```mermaid
gantt
    title HB8 Round-2 upgrade sequence
    dateFormat HH:mm
    axisFormat %H:%M

    section P0
    Round-2 base/U refit + diagnostics    :a1, 00:00, 90m
    Vol EWMA + normalized CAL separation  :a2, 00:30, 90m
    Take-threshold grid                   :a3, after a2, 75m
    Enable clipped skill gain             :a4, after a1, 60m

    section Tail model
    Quantile models q70/q80/q90           :b1, 02:00, 90m
    Tail-probability take test            :b2, after b1, 60m

    section Execution
    Edge/inventory size schedule          :c1, 03:00, 75m
    Queue hold-vs-take diagnostic         :c2, 03:30, 90m
    Wide-spread maker variants            :c3, after c1, 60m

    section Risk
    Dynamic soft inventory band           :d1, 05:00, 75m
    Terminal unwind schedule              :d2, after d1, 45m

    section Freeze
    Old-tape + stress battery              :e1, 06:30, 90m
    Locked validation selection            :e2, after e1, 45m
```

The most valuable A/B tests are:

| Test | A | B | Primary metric |
|---|---|---|---|
| Vol scaling | Absolute 0.9 | z-threshold | Take PnL/lot |
| Calibration | `0.9/cal_r` | `pred×gain`, independent σ | PnL under ×1.6 forecast stress |
| Tail forecast | Point prediction | q80/q90 gate | Precision of profitable takes |
| Gain | Forced 1.0 | EWMA clipped gain | Validation + old-tape PnL |
| Expert | 2-way hard switch | 3-way exponential mix | Tail loss + PnL |
| Size | Fixed 200 | edge/inventory bins | PnL/lot + |I| |
| Queue policy | always cancel | hold marginal front quotes | Net take+maker PnL |
| Inventory | full-band 100 | dynamic 50/70/100 band | PnL and drawdown |
| Wide spread | current K=0.3 | dedicated passive policy | PnL while spread≥2 |
| Terminal | none | decaying Imax | terminal sweep cost |

Do not use validation to iterate through all combinations. Select each component on train folds, form at most two or three composite candidates, then expose them once to validation.

## Do-not-bother list and reading list

Do not spend the remaining competition time on: generic signal-overlay quote tweaks, because the passive perfect-forecast experiment already indicates a ceiling; another narrow search around `TAKE_TH` or `FAIR_K`, because prior parameter sensitivity was flat; naive cost-gated taking that ignores uncertainty and queue value; CNNs or GBMs, because your own OOS tests already rejected them and the runtime/implementation complexity is misplaced here; taking at spread ≥2 before the passive-wide-spread regime has been tested; Avellaneda–Stoikov or GLFT transplanted as-is, because their state/control assumptions do not match this fixed replay, FIFO queue-value and hard inventory setup; elaborate market-reaction simulators; or unconstrained synthetic augmentation that increases sample count without a size-matched control. fileciteturn0file0

For implementation-oriented reading, the most relevant sequence is Huang, Lehalle & Rosenbaum’s **Queue-Reactive Model** for a practical state-dependent tape generator; Cont, Stoikov & Talreja for parsimonious queue dynamics and execution probabilities; the queue-position valuation literature for the hold/cancel decision; Lehalle & Mounjid for prediction, adverse selection and latency; quantile regression documentation for the cheap tail model; and adaptive/expert aggregation work for faster regime switching. citeturn965200search0turn965200search1turn993546search11turn993546search2turn479171search0turn993546search4

The highest-value next submission is therefore **not HB8 with every component retuned**. It is HB8 with three controlled changes: Round-2-refit forecasts, independent forecast-gain and volatility normalization, and a standardized tail gate. Only after that passes should queue-aware sizing, dynamic inventory and wide-spread policies be layered in.