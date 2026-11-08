# 00 — Research map: Round 3 diagnosis, ranked opportunities, evidence conflicts

**Provenance.** Design-only answer to [PROMPT.md](PROMPT.md) over [CONTEXT.md](CONTEXT.md). Author: Fable (`anthropic/claude-fable-5-1`), 2026-11-08. No experiment was run, no data was opened, no partition was touched. The only repository file read beyond the two inputs was `strategies/hybrid_mm_r3_regime_fv.py` (C003 source, registered SHA `f8857abc…`), used solely to name decision channels and line ranges precisely. Everything below is **design**; nothing is a result.

Labels used throughout: **observed** (copied from CONTEXT evidence IDs), **inferred** (my reading of observed facts or source), **hypothesized** (a claim the later agent must test), **unknown** (declared assumption plus the measurement that resolves it).

Companion documents: [01_strategy_designs.md](01_strategy_designs.md) (family cards), [02_reusable_ideas.md](02_reusable_ideas.md) (component library), [03_execution_handoff.md](03_execution_handoff.md) (first experiments, integrated configuration, unknowns).

---

## 1. Diagnosis: what the incumbent is, where its money comes from, where it leaks

### 1.1 What C003 actually does (observed from source; E04)

Three decision channels, all driven from the public callback:

| Channel | Source location | Rule | Active when |
| --- | --- | --- | --- |
| Passive quotes | `_side` (≈L976) fed by `buy`/`sell` targets (≈L571–605) | `fair = mid + QI adj + .5·(HB25 + FV)`; at spread 1 the decision is binary per side (join touch vs step back/pull) because `floor(fair − edge)` quantizes; improve ≤1 tick at spread ≥2; pull side if `|pred| > .6`; size `min(200, cap)` | **Calm only** (`VG_PULL_ALL` removes all passive quotes when gated) |
| Forecast IOC | `_take` (≈L932), trigger block ≈L688–720 | calm: `t_pred > .85/cal_r`, 200 ms cooldown, ≥100 ms since mid change, opposite touch ≥30; gated: `t_pred = HB25 + FV > .5`, 50 ms cooldown, no wait, calibration off; size `min(200, room)`; slip 0 | Both states |
| Regime gate | `_vol` (≈L738), ≈L636–667 | 5 s event-mid realized vol > 1.5 → cancel all passive; exit when vol falls below (no hysteresis by default) | Continuous |

Consequences that matter for design (inferred):

- **The gated state is a pure taker.** C003 holds ±100 and flips with 200-lot IOCs. 74.4 % of time at |I| ≥ 100 (E05). The money is inventory repricing while held through a cascade (joint6 decomposition E03: −15.6 k fill marking, +182 k repricing). The economic engine is therefore **flip timing** and **holding**, not spread capture.
- **At |I| = 100 the only possible actions are "flip now (IOC)" or "rest the reducing side".** A reducing-side quote of 200 lots is simultaneously 100 closing and 100 opening lots in one order; a sweep that fills it fully flips us at the moment of a large aggressive order (E05 worst loss). This is the single most identifiable structural leak.
- **HB25 uses two price levels only** (`b1, b1−1 / a1, a1+1`), signed taker volume at five windows (tanh-saturated), five mid lags, time since mid change, touch sizes. It does not use: depth beyond two levels, inserted/replenished *volume*, cancellations, aggressor satisfaction, residual reveals, own-IOC shortfall, `modify_order`. FV uses fresh insert *prices* (clipped offsets), not quantities.
- **The gate is reactive by ~1–2 s** (5 s realized vol must accumulate) and **exits ~5 s late** (vol must decay). The first second of a cascade is traded under calm rules (.85 threshold, 100 ms wait, 200 ms cooldown) with passive quotes exposed; the aftermath is traded with no passive quotes.

### 1.2 Where the PnL comes from and where it is lost (observed)

- 70–75 % of continuous PnL in volatile episodes; `[t0−2 s, t0+5 s]` windows around ≥10-tick/2 s peaks hold 68 % of PnL in 27 % of time (E05).
- Oracle: variance-matched future direction in the forecast → +54 % at 1 s, +45 % at .5 s, +17 % at 5 s; ~84 % of the gap sits in episode windows, mostly slow cascades (E05). Size 400 changed nothing, size 50 lost → **the lever is direction quality at .5–1 s inside cascades, under the existing ±100 / 200-lot structure, not sizing.**
- C003 vs C001 gain: 62 % from F3, 45 % from one paired minute, minute-PnL correlation .984 (E05). The FV channel is a selection improvement, not diversification.
- Known failures cluster into: additional order streams that crowd out the existing ones (E07 follow overlays, E10 reserve); blanket risk reductions (E09 caps, release, locks); unconditional model refits (E08); guards that behave like delayed placebos (E06, E09).

### 1.3 Where genuinely new information or a better decision rule can enter (inferred → hypothesized)

1. **Replenished volume.** HB25 sees what is taken; FV sees where new quotes are priced; **nothing sees how much liquidity comes back** at or inside the vacated price after a depletion. Net "eaten minus refilled" per side and the age of an unrefilled depletion are observable and unused. → Family **RDF**.
2. **Flow relative to reachable depth.** The same 900 lots of buying move the price 1 tick against a 2000-lot ladder and 5 ticks against a 200-lot ladder. HB25 has flow and touch size but no flow/depth-over-K-ticks interaction. → Component **LAF**, used by **CRX**.
3. **Aggressor demand satisfaction.** Per aggressive order the tape reveals whether it stopped before exhausting a level (demand satisfied), exhausted it (possibly unsatisfied), or **rested a visible residual** (a crossing LIMIT; full size and limit price revealed in the same snapshot). Unused. → Family **ARD**.
4. **The opening half of a passive flip as its own order.** Two orders at the same price keep the closing half's FIFO slot while the opening half can be removed on weak evidence, and are naturally filled only by larger sweeps. → Family **OHC**. This is the targeted successor to `CLOSE_ONLY_IMPROVE` (E09: −.65 % PnL, −64 % DD).
5. **Gated-state decision rule.** Replace threshold-on-1 s-mean with a hysteresis controller that carries an explicit flip cost, persistence, and an **exhaustion exit** (refill resumes on the swept side). C003 never flattens in a cascade; it either holds or flips. → Family **CRX**.
6. **Forecast target aligned with the flip payoff.** First passage of ±K ticks within T with a timeout class separates "likely small drift" from "likely large move"; the ±100 flip only pays for the latter. → Family **FPT**.
7. **Regime-specific / visited-state coefficients** for the gated take forecast only (hook `COEF2`/`VT_PRED2` exists). The unconditional refit failed (E08); the conditional one is untested as far as CONTEXT states. → Family **VSR**.
8. **Rare discontinuities.** The hidden-insert tell is unobservable live and directionless (E06). An honest treatment: an offline gap-attribution classifier to measure the best achievable live precision, a directional-correlate test, and the breach-bet arithmetic. → Family **JMP**, with the expected conclusion that the breach bet is infeasible with current observables.

Everything else I considered (Kalman FV, HMM states, Hawkes-only intensity, queue-option valuation, deep "jump catcher" layers, trade-prediction bots) is either already covered by C003, already failed in the specific tested form with no new observation to revive it, or reducible to one of the eight above. I list those as components or in the "do not repeat" list rather than as families.

---

## 2. The seven tensions, resolved explicitly

1. **Weak directional predictability vs passive sizing.** With the band almost always full, "passive sizing" has exactly one free dimension: whether the opening half of the reducing quote rests. Weak signals (|E[Δ]| < spread) should act on the **O-order** (OHC), strong signals on takes. A weak signal must never add an order stream.
2. **Fresh-value disagreement profitable standalone, worthless added.** Standalone profit came from capacity C003 was already using better (E10: reserving 25 lots costs 44 k). Any new signal at full utilization can only change **flip timing** or **which half rests**. All families below are judged on that, not on standalone PnL; standalone runs are mechanism diagnostics only.
3. **Bad passive markouts but removing fills hurts.** The reducing-side fill is closing (spread capture) and, if large, opening in the aggressor's direction (momentum-aligned). The negative 1 s markout is the opening half being adversely selected on *small* evidence; the closing half supplies the band for the next profitable take. Keep the fills; condition the opening half (OHC); judge the whole account.
4. **Large IOCs informative, follow overlay loses.** HB25's flow terms already respond and a second order stream crowds out capacity (E07). New flow information must be **incremental after conditioning** (ARD satisfaction/residuals, LAF depth interaction) and enter the **existing** take channel, never a new one.
5. **Hidden inserts informative, confounded, directionless.** Treated in JMP: measure the best live precision of gap attribution; test for any directional correlate; if none, the only admissible response is OHC-style insurance, whose expected value is small and must beat a delayed placebo.
6. **Slow cascades vs critical discontinuities.** Cascades are attackable through replenishment failure and depth-normalized flow (RDF, CRX). Discontinuities are left to JMP with an explicit feasibility conclusion. No design here is a schedule of known jumps.
7. **Inventory near ±100 is valuable.** No family reduces utilization as a goal. CRX holds ±100 and adds a flatten only on measured exhaustion; OHC changes *which sweeps* flip us, not how full we are; any variant that lowers |I| time must show PnL, not DD, to pass.

---

## 3. Ranked opportunity map

Ranking is by (expected whole-account effect × plausibility of new information) ÷ cost, under the paired-t ≥ 2 and 2 % floor rule. No probabilities are assigned.

| Rank | Family | Target opportunity | Novelty vs our work | Expected overlap with C003 | Complexity | Evidence weakness | Risk | Decisive first test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **RDF** replenishment-deficit term (extension) | cascade continuation / early reversal, broadly repeated | New observable (refilled volume, unrefilled age) | Partial with `last_dir/tsl` and FV | Low | No measurement of refill latency or incremental correlation yet | Collinearity → null | `signal_lab` incremental corr on gated samples; then gated `t_pred += w·rdf` paired vs exact parent, sign-flip and 2 s-delayed controls |
| 2 | **CRX** cascade rider as gated-rule replacement | whipsaw and late-exit cost inside cascades (70 % of PnL) | New action mapping (hysteresis, persistence, exhaustion flatten) + LAF | High by construction (replaces the rule) | Medium | Controller-vs-signal confound; exhaustion definition untested | Whipsaw at S_in; losing the hold through intermittent refills | CRX-3 (controller with old signal) vs CRX-1 (controller with new signal) vs parent |
| 3 | **OHC** opening-half control (extension) | worst-loss mechanism; broadly repeated passive flips | Two-order split + conditional O-order; nearest `CLOSE_ONLY_IMPROVE`, flow opening cap (E08/E09) | High on closing half (kept), low on opening half | Low | Prior relatives were −.65 % / +1.1 % (below floor) | Small effect; DD-only "win" is not a pass | OHC-1/2 vs exact parent with "always keep O" parity control |
| 4 | **ARD** aggressor satisfaction & residual reveal | cascade persistence vs exhaustion | New observable (residual size/limit; satisfaction class) | Partial with mid-change features | Low–Medium | Frequency of visible residuals unknown | Rarity | Tape count of taker IDs reappearing as makers; satisfied-share incremental corr |
| 5 | **FPT** first-passage flip target | better calibrated flip trigger in gated state | Target change aligned with payoff; archive has registrations only | High | Medium | Oracle says mean direction at 1 s is already the lever | Classifier adds nothing over sign of linear | Classification OOS on prefix vs sign(HB25+FV); then gated trigger swap |
| 6 | **VSR** regime-specific, visited-state refit | gated forecast quality | Conditional refit on policy-visited states; unconditional refit failed | High | Low | Refit failure prior (E08) | Overfit on ~400 s of gated prefix | OOS gated-sample corr vs fixed HB25; use only in `pred2` |
| 7 | **XSP** exhaustion-conditioned provider | ordinary wide-spread captures after sweeps | Conditional opening improvement, FIFO-first at vacated level | Medium (C003 already improves) | Low | E07 toxicity of vacated-level quotes vs +1.6 probes: hitter mix unknown | Toxic fills | Zero-trade markout-by-hitter-class diagnostic before any trading |
| 8 | **JMP** alarm classifier + breach arithmetic | rare ≥15–30 tick repricings | Classifier of live gap features; explicit breach EV | n/a | Medium (offline) | Base rate 1.5 %; direction unobservable | Insurance ≈ placebo (E06/E09) | Offline precision/recall of gap attribution; directional-correlate test; breach conditional-distribution table |

Families 1–3 are the recommended first three experiments ([03](03_execution_handoff.md)). Families 4–6 are forecast-side alternatives that share the gated take channel and must be run as separate matched experiments, not stacked. 7–8 are cheap diagnostics first, trading only on a positive diagnostic.

---

## 4. Novelty and evidence conflicts the later agent must hold in mind

- **C003 vs C006.** C006 (+1.85 %, 3/5) did not clear the screen; a later report argues for it with exposed validation data. Every family here uses **C003** (`f8857abc…`, run `20261108T014214795881Z-2280d24274f4` or its current-tooling reproduction) as parent. If a family is later tried on C006, it is a new experiment with its own control.
- **Oracle horizon ordering (1 s > .5 s > 5 s) vs "joint6 correlation up, execution down" (E03).** Both say: the policy is tuned to a ~1 s horizon and converts forecasts to PnL only through its specific trigger. A longer-horizon or better-calibrated signal plugged into the .5 threshold is not expected to help by itself; it needs its own action (CRX, FPT). Conversely a 1 s-targeted additive term (RDF, ARD) can be plugged in.
- **OFI forward +2532 vs reversed +2936 (E08).** Flow-derived *actions* have ambiguous sign at the account level even when the signal has positive correlation. Every flow-type family here carries a **sign-flipped control** in its first batch.
- **Stale quotes at vacated levels are toxic (−.95 at 5 ms, −2.44 at 1 s) while inside-spread probes pay +1.6 (E07).** These are two hitter populations. XSP's viability is entirely the hitter mix after an exhaustion wait, which is unknown and cheap to measure.
- **"Never improve" +5.4 % aggregate but loses 3 folds, one jump dominates (E09).** Any DD improvement in OHC/XSP must pass the concentration check (largest paired minute < 50 % of gain) and the paired t, not the aggregate.
- **Refit failed (E08) while forecast quality is the lever (E05).** Both can be true: the historical HB25 encodes a larger sample than 1350 s of R3 prefix, and an unconditional refit trades that for recency. The two remaining routes are new observables (RDF, ARD, LAF) and conditional fits restricted to the state where the coefficients plausibly differ (VSR), each with the refit failure as its prior.
- **Insurance-like guards recover half their gain under a 2 s-delayed placebo (E06).** Every guard-like variant (JMP responses, OHC alarm condition, XSP waits) must include the delayed placebo as a control; a gain not exceeding the placebo is not a predictive gain.
- **Numeric ID consecutiveness** (E01) is an empirical feed property. RDF/ARD use IDs only to distinguish new from pre-existing orders at a price, with a fallback (price better than the previous best is necessarily new) that does not depend on consecutiveness.
