# 02 — Reusable component library and compatibility matrix

Design-only. Author: Fable (`anthropic/claude-fable-5-1`), 2026-11-08. Components are independent of the family cards in [01](01_strategy_designs.md) unless stated; each lists its kind: **(1) new information**, **(2) better action for known information**, **(3) risk/execution correctness with an economic tradeoff**, **(4) research instrumentation, not alpha**. Defaults are provisional. "Nearest previous attempt" cites CONTEXT evidence IDs.

Format per item: ID · kind · mechanism · hosts · integration point · causal inputs · default / alternatives · nearest attempt · interactions · smallest falsifying comparison · keep/discard reason.

---

## Signals (new information)

### R-1 · (1) Net replenishment volume `rdf_vol`
- **Mechanism.** `tanh(((E_ask − R_ask) − (E_bid − R_bid))/500)` over 500 ms: eaten touch lots minus fresh lots returning at-or-inside the vacated price, per side ([01 §F1.B](01_strategy_designs.md)).
- **Hosts.** C003 gated take (`t_pred`), CRX composite, FPT/VSR feature, OHC condition (reserved).
- **Inputs.** Market-only touch history, trades by maker price, fresh-order test (ID > hwm or price better than previous best).
- **Default / alternatives.** window 500 ms, scale 500 lots / (300 ms, 300 lots) / hazard innovation after U-1.
- **Nearest attempt.** FV extensions (E08, no gain) use insert prices; pressure lifecycle (E08) uses raw flow.
- **Interactions.** Collinear with `last_dir/(1+tsl)` and FV offsets to an unknown degree; do not add to calm `pred` and gated `t_pred` in the same run.
- **Falsifier.** `signal_lab` incremental correlation vs base HB25+FV on gated samples < 2 SE.
- **Keep because** it is the only cheap observable in CONTEXT that measures what *fails* to arrive.

### R-2 · (1) Unrefilled-depletion age flag `rdf_age`
- Signed indicator that the most recent trade-depletion on a side has had no refill/acceptance for 20–500 ms. Host and inputs as R-1. Alternatives: continuous `min(age, 500)/500`. Nearest: `tsl`/`last_dir` in HB25 (unconditional on refill). Falsifier: no gain of RDF-2 over RDF-1. Keep only if RDF-2 > RDF-1; otherwise it duplicates `tsl`.

### R-3 · (1) Reachable depth `D_s(K)` and runway
- **Mechanism.** Market lots within K ticks of each side's best; "runway" = ticks until cumulative depth ≥ Q. Snapshot-only; K ≤ 19.
- **Hosts.** LAF (R-4), OHC runway condition, FPT/VSR features, XSP exhaustion.
- **Default.** K = 3; log-transform for fits; quantile thresholds from prefix (q75, min 1000 obs, frozen).
- **Nearest.** Depth cap/pull (E08, +2500, 2/5 folds) used depth as an *action cap* on joint6; HB25 uses two levels only.
- **Interactions.** Own quotes at the best shift the window — compute from market-only best; stale walls inflate depth (R-23 weighting is the alternative).
- **Falsifier.** Incremental correlation of `log D_ask − log D_bid` after `qi, qid` < 2 SE.
- **Keep because** R3 is thin at the touch and deep beyond (E03): the shape beyond two levels is unobserved by the incumbent.

### R-4 · (1)/(2) Liquidity-adjusted flow `LAF`
- `K·(F⁺_W/max(D_ask(K),50) − F⁻_W/max(D_bid(K),50))`, clipped ±2K: implied ticks of movement if recent flow continued against current depth. Hosts: CRX, FPT, VSR, OHC. Default W = 300 ms, K = 3. Nearest: `qi·f1s` interaction in HB25 (touch only); large-IOC follow (E07, size-only). Interactions: superset of HB25's 300 ms flow — a fit including both must regularize. Falsifier: incremental correlation after `f300, log bq, log aq` < 2 SE. Keep because impact per lot is what moves prices in cascades, and it is dimensionless across depth regimes.

### R-5 · (1) Aggressor satisfaction class
- Per aggressive order: satisfied (stopped before exhausting a level) / visible residual / ambiguous ([01 §F4.B](01_strategy_designs.md)). Hosts: ARD, CRX exhaustion (satisfied share rising ⇒ exhaustion), FPT. Inputs: trades grouped by taker ID, previous snapshot quantity at the deepest price, own activations. Default window 500 ms. Nearest: trade-history predictor (E11, no satisfaction feature); large-IOC follow (E07). Interactions: "ambiguous" ≈ "trade moved the mid" (in HB25 via lags). Falsifier: `u_buy·F⁺ − u_sell·F⁻` adds nothing after `f300, lags`. Keep because it is cheap; discard the ambiguous class if it equals mid-move.

### R-6 · (1) Crossing-LIMIT residual reveal
- When a taker ID rests in the same callback's snapshot, its original size and limit price are known; the residual is a visible, sized floor/ceiling at the new touch. Hosts: ARD `res_net`, OHC runway (residual as floor), XSP (a large residual on the opposite side means the vacated level is already "accepted" — do not provide). Default scale 300 lots, memory 2 s, removal on disappearance. Nearest: none in CONTEXT. Falsifier: U-3 count < 1/min, or `res_net` incremental correlation < 2 SE. Keep because it is the only source of *unfilled demand size*; discard on rarity.

### R-7 · (1) Level-acceptance event
- First fresh order at a vacated price is on the *opposite* side (bid at the old ask) ⇒ repricing accepted; same side ⇒ rejected. Signed count over 500 ms. Hosts: RDF (already closes episodes on acceptance; can export the count), XSP (acceptance ⇒ never provide at that level). Nearest: FV offset captures the acceptance insert as a high-offset bid (E04) — overlap is high. Falsifier: incremental correlation after FV < 2 SE (likely). Keep as an XSP veto only.

### R-8 · (1) Own-IOC shortfall (private)
- `shortfall = requested − filled` on our IOC vs the touch quantity seen at decision: liquidity vanished in 5 ms. Hosts: C003 `_take` (re-take logic), CRX (treat shortfall ≥ 50 % as continuation evidence: immediate re-take at the new touch after cooldown instead of waiting for `t_pred`). Inputs: private fill events and the decision-time snapshot. Default: shortfall ratio ≥ .5 triggers one re-take at cooldown with slip 0; alternative slip 1 **only** on shortfall (the unconditional +1 slip lost 19.7 k, E09 — conditional is a different population). Nearest: none. Falsifier: 1 s markout of shortfall-conditioned re-takes ≤ ordinary takes. Keep because it is free private information about the 5 ms gap.

### R-9 · (1) Same-timestamp batch and mass-cancel detector
- Count of rows with identical microsecond timestamps (tied callbacks) and of cancel-kind depletions on one side within a tie batch: a multi-order action by one agent (hypothesized). Hosts: FPT/VSR feature; OHC alarm-type condition. Default: ≥3 same-side cancels in a tie ⇒ signed flag for 300 ms. Nearest: big visible cancellations drift .2–.5 ticks, ≤.2 % big-move incidence (R2, E06); cancel residuals small (E08). Falsifier: U-7 (tie frequency) ≈ 0, or incremental correlation < 2 SE. Weak; keep as a feature candidate only.

### R-10 · (1) ID-gap rate as invisible-IOC activity proxy
- Gaps per minute ≈ non-trading IOC rate (E06: 32/min base). Hosts: XSP (probe intensity high ⇒ inside-spread improvements more likely hit by profitable probes), OHC. Default EWMA α = .1 per minute. Nearest: gap pull (E06, insurance-like). Falsifier: hitter-class diagnostic D-5 shows probe share independent of gap rate. Weak; keep only with D-5.

---

## Better actions for known information

### R-11 · (2) Two-order closing/opening split (OHC core)
- See [01 §F3](01_strategy_designs.md). Integration: `_side`. Nearest: `CLOSE_ONLY_IMPROVE` (E09), opening caps (E08). Interactions: `MAX_ORDERS`, `TAKE_OVERSUB` cancels both; equal-ready ordering assumption (verify with OHC-P). Falsifier: OHC-P fails parity (tooling issue) or OHC-1 |t| < 2. Keep because it is the only action that targets the opening half without touching the closing half's priority.

### R-12 · (2) Hysteresis flip controller with explicit flip cost
- Entry threshold ≈ spread + half impact of a 200-lot IOC at current touch (`S_in = 1 + 100/max(qa,100)` as a depth-aware alternative to a constant), exit at `S_out < S_in`, persistence. Hosts: C003 gated (CRX), any taker. Nearest: `FLIP/LIM_HYST` hooks on EMA of `pred` (R1/R2 era); `VM_MODE`. Interactions: replaces the `.5` rule; do not run with `TAKE_SLOW_TH`. Falsifier: CRX-3 ≈ CRX-0. Keep because threshold-on-mean has no notion of the cost it is about to pay.

### R-13 · (2) Exhaustion flatten
- Flatten (closing only) when refill ratio `R_s(200 ms)/E_s(200 ms) ≥ .8` on the ridden side. Hosts: CRX; could be a standalone C003 variant in gated state (`VG_FLAT`-like but conditional; the existing `VG_FLAT` flattens on gate alone). Nearest: `VG_FLAT` (unconditional), release of unsupported inventory after 1 s (E09, −8.45 %). Interactions: competes with the parent's hold-through behavior; losing the hold is the main risk. Falsifier: CRX-2 (hold) ≥ CRX-1 (flatten). Keep only if CRX-1 > CRX-2 with t ≥ 2.

### R-14 · (2) Event-based gate onset
- Enter the volatile state on `|Δmid_300| ≥ 2` **and** ≥2 trade-depletions in 300 ms, in addition to the 5 s RV rule; exit by the RV rule (unchanged). Hosts: C003 regime. Nearest: `VG_JUMP` (single-update jump), threshold/cooldown recalibration (E08, no plateau). Difference: depletion count is a liquidity event, not a price-size event. Interactions: earlier `_cancel_all` of passive quotes (costs calm captures when false). Falsifier: paired PnL vs parent |t| < 2, or delayed placebo matches. Keep as a single-config test, not a grid.

### R-15 · (2) Early gate exit on exhaustion
- Leave the gated state when exhaustion (R-13 condition on both sides) holds for 500 ms, re-enabling passive quotes earlier than the 5 s RV decay. Hosts: C003 regime (`RS_EXIT_TH` analogue, conditional). Nearest: momentum-lifecycle slow recovery (+3134, penalty, E08). Interactions: with R-14 forms a full lifecycle; passive quotes re-enter into refills (XSP's population — toxicity risk). Falsifier: paired |t| < 2 or maker markout of re-entry quotes < 0. Keep as a single-config test after CRX.

### R-16 · (2) First-passage target with timeout class
- See [01 §F5](01_strategy_designs.md). Integration: gated trigger. Nearest: archived quantile/distribution registrations (status unknown, E12); opening-quality learner (E11, failed on fill-selected labels — FPT uses market-path labels). Falsifier: OOS directional accuracy ≈ sign of linear. Keep as the richer alternative to R-12's `S` once a controller exists.

### R-17 · (2) Take size by reachable liquidity (residual waste)
- `qty = min(room, TAKE_MAX, qa + δ)` so the IOC does not request far more than the visible touch; residual IOC quantity is discarded anyway, but a smaller request changes nothing economically *unless* `TAKE_OVERSUB` cancels resting quotes to make room — then over-requesting cancels quotes for lots that never fill. Hosts: `_take`. Nearest: none. Falsifier: action trace shows no difference (most takes have `qa ≥ 200`) → equivalence; or paired |t| < 2. Low value; keep as a cheap correctness check.

---

## Risk / execution correctness with a tradeoff

### R-18 · (3) Priority-preserving guard via `modify_order`
- `_guard` cancels the newest same-side quotes until worst-case exposure fits; instead reduce the newest order's quantity with `modify_order(id, remaining − excess)` (keeps FIFO priority) and cancel only if the reduction would hit zero. Hosts: C003 `_guard`, OHC top-ups. Inputs: private fill, live quantities. Tradeoff: a reduced order can still be partially filled before the modify activates (same 5 ms as a cancel). Nearest: faster rejoin (<.3 %, E08) addresses a different latency. Falsifier: paired |t| < 2 (expected small, possibly < floor; report anyway as execution hygiene). Keep because it is strictly better priority at equal risk; verify `modify_order` parity in the native backend (**U-8**).

### R-19 · (3) Pending-exposure accounting (OVERSUB fix) as a measured change
- Count pending-cancel and in-flight quantities in capacity (`OVERSUB=False`-like) and report PnL, penalty and DD. Nearest: parent's optimistic setting, penalty 350 (E05). Tradeoff: less capacity, fewer flips. Falsifier: paired PnL loss > penalty saved. Keep as a separately reported control; never bundle into another experiment.

### R-20 · (3) Shortfall-conditional slip
- `TAKE_SLIP = 1` only on a re-take after an own-IOC shortfall ≥ 50 % (R-8). Nearest: unconditional +1/+2 slip lost 19.7–23.4 k (E09). Tradeoff: pays a tick on a subpopulation where the touch has just vanished. Falsifier: markout of those re-takes at 1 s < 1 tick. Keep as a one-config test.

### R-21 · (3) Opening-half insurance on alarms
- Remove O-orders for 500 ms on a JMP alarm; never touch C-orders or takes. Nearest: 100 ms gap pull (E06, placebo recovers half). Tradeoff: missed opening fills on false alarms (77 % at burst precision .23). Falsifier: delayed placebo and random-alarm controls match. Keep only after JMP-D precision ≥ .5.

### R-22 · (3) Depth-floor opening permission (ARD→OHC)
- Allow the opening O-order on side s only if a visible residual or wall ≥ 150 lots rests within 1 tick on the side that would stop an adverse move (a floor under an opening long). Nearest: none. Tradeoff: fewer opening fills in thin books (where the move is largest both ways). Falsifier: opening-lot markout conditional on floor presence is not higher. Keep as an OHC-3 alternative.

---

## Instrumentation (not alpha)

### R-23 · (4) Visited-state feature/label logger
- A parent replay that writes per-callback market-only features, regime flag, inventory, and matured labels (1 s mean, first-passage classes) to a research table. Serves RDF/ARD screens, FPT, VSR, OHC diagnostics. Not deployable state. Nearest: `signal_lab` (causal features on the no-user tape; needs an adapter for visited states and the gated mask). Keep: prerequisite for three families; small.

### R-24 · (4) Action-trace hash and first-divergence check
- Hash the ordered sequence of `(callback index, action type, side, price, qty)`; identical hashes mean behavioral equivalence → skip the run. `explain` reports first divergence already; the hash makes the pre-check O(1). Keep: prevents paying for inert parameter values (E09: many knobs inert).

### R-25 · (4) Opening-lot tagging in fills
- Tag each fill's lots as closing/opening at fill-time inventory (parent replay) and report markouts by tag and by condition (`pred+fv`, `D_{−s}(3)`, sweep size, alarm). Directly falsifies OHC conditions before any trading run. Keep.

### R-26 · (4) Hitter-class markout for hypothetical fresh quotes
- For each depletion, simulate a front-of-queue quote at `P_old` placed at `t_dep + T_E + 5 ms`; record first hitter class (non-crossing IOC / crossing LIMIT / sweep) and 1 s markout, by `T_E`. Falsifies XSP (D-5). Keep.

### R-27 · (4) Delayed-placebo and random-trigger controls as standard
- Any guard/alarm/permission variant ships with a `+2 s` delayed trigger and a rate-matched random trigger. Nearest: E06/E09 placebos. Keep: it is the only way to separate prediction from insurance.

### R-28 · (4) Refill-latency and refill-ratio profile (U-1)
- Histogram of refill latency (ms) and `R/E` per depletion, calm vs gated, by session third. Decides RDF's `T0`, whether the hazard version has any reason to exist, and CRX's `ρ_exh`. Keep: one pass over the prefix.

---

## Compatibility matrix (most promising components)

Legend: **+** complementary (different channel or state), **=** duplicate signal (do not stack without a matched ablation), **×** conflicting order intents or shared capacity, **?** untested combination deserving its own matched experiment.

| | R-1 rdf | R-4 LAF | R-5/6 ARD | R-11 OHC | R-12 ctrl | R-13 flatten | R-14/15 gate | R-16 FPT | R-18 modify | R-21 alarm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **R-1 rdf** | — | ? (both flow-derived; LAF uses eaten only) | = (ambiguous class ≈ depletion) | + (calm vs gated) | + (input) | + (shares deques) | ? | = (feature inside) | + | + |
| **R-4 LAF** | | — | ? | + | + (input) | + | ? | = | + | + |
| **R-5/6 ARD** | | | — | ? (residual as floor) | + (input) | + (satisfied share ⇒ exhaustion) | ? | = | + | + |
| **R-11 OHC** | | | | — | + | + | × (gate pulls passive; OHC only calm) | + | + (top-ups) | + (host) |
| **R-12 ctrl** | | | | | — | + (same state machine) | ? (onset feeds entry) | = (alternative `S`) | + | ? |
| **R-13 flatten** | | | | | | — | ? (exit vs flatten ordering) | + | + | + |
| **R-14/15 gate** | | | | | | | — | + | + | ? |
| **R-16 FPT** | | | | | | | | — | + | + |
| **R-18 modify** | | | | | | | | | — | + |
| **R-21 alarm** | | | | | | | | | | — |

Reasonable combinations that deserve a **separate matched experiment** (never assumed additive):

1. **RDF + OHC** (gated term + calm opening control): different states and channels; the cleanest pairing. Experiment: parent / RDF-2 / OHC-1 / both; report the interaction term (both − RDF − OHC + parent).
2. **CRX with LAF+rdf vs CRX with FPT margin as `S`**: same controller, two signals; CRX-3 (old signal) is the shared control.
3. **R-14 onset + CRX**: an earlier gated state hands the first second of a cascade to the controller; test only after CRX-1 passes alone.
4. **ARD residual floor (R-22) as OHC-3 alternative** vs the depth-quantile runway: same slot, two conditions.
5. **R-18 modify guard + OHC**: OHC's top-up logic benefits from priority-preserving reductions; measure R-18 alone first.

Duplicates to avoid stacking: R-1 with R-7 (acceptance is already an RDF episode outcome); R-4 with HB25's `f300` in an unregularized fit; R-16 features already including R-1/R-4 if they are also added to `t_pred` separately.

Conflicts: any component adding resting orders in gated state (none proposed) vs `VG_PULL_ALL`; XSP overlay and OHC both decide opening improvements at spread ≥ 2 — define precedence (XSP permission first, then OHC split) if ever combined.
