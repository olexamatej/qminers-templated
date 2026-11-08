# 01 — Strategy family cards

Design-only. Author: Fable (`anthropic/claude-fable-5-1`), 2026-11-08. Read [00_research_map.md](00_research_map.md) first. Every number marked *provisional* is a design default, not a measurement. Line numbers refer to `strategies/hybrid_mm_r3_regime_fv.py` at SHA `f8857abc…` and are approximate; the later agent must re-locate them in the frozen parent.

Eight families: **RDF**, **CRX**, **OHC**, **ARD**, **FPT**, **VSR**, **XSP**, **JMP**. Each card is independently implementable from §0 plus its own sections A–G.

---

## 0. Common specification (referenced by every card)

### 0.1 Notation

- `now` = `snapshot.timestamp_us`. All windows are in microseconds in code; written in ms here.
- **Market-only touch**: `b1, a1` = best bid/ask over `owner == 'market'` orders; `qb, qa` their quantities; `spread = a1 − b1`; `mid = (a1 + b1)/2`. Invalid book: `b1 == 0 or a1 == 0 or a1 <= b1` → the parent cancels all and returns; every family treats this as **reset-and-skip** (no feature update, open episodes cleared).
- **Reachable depth** on side `s ∈ {+1 bid, −1 ask}` over `K` ticks: `D_s(K) = Σ quantity of market orders on side s with price within K ticks of that side's best` (bid: `p ≥ b1 − K + 1`; ask: `p ≤ a1 + K − 1`). Own orders excluded. `K ≤ 19` (snapshot window is strictly less than 20 ticks from the best; own quotes at the best shift the window — compute from market-only best).
- **Signed aggressive volume** in this callback: for each trade with `taker_owner == 'market'`: `+q` if `book_side == 'ask'` (aggressive buy), `−q` if `'bid'`. `F⁺_W, F⁻_W` = aggressive buy/sell lots over the trailing window W (clock-weighted deques, pointer trimming as in `_features`).
- **Fresh order**: a market order whose numeric `order_id > hwm` (high-water mark of IDs seen) **or** whose price is strictly better than the previous callback's market-only best on its side (necessarily new). The second rule is the fallback if IDs are ever non-monotone.
- **Depletion** on side s at this callback: `s`-side best moved away from the spread (`a1 > a1_prev` or `b1 < b1_prev`). Eaten volume `V = Σ trade quantity with maker side s at price = prev best` in this callback (own fills included). Kind: `trade` if `V ≥ max(DEP_MIN_Q, 0.5·q_prev)`, else `cancel`. `P_old` = previous best.
- **Refill** of a depletion on side s: fresh market lots on side s at a price at-or-better than `P_old` (ask: `p ≤ P_old`; bid: `p ≥ P_old`). Refilled lots `r`.
- **Acceptance** of a depletion on side s: opposite best reaches `P_old` or beyond (ask depletion: `b1 ≥ P_old`).
- **Continuation**: a new depletion on the same side before refill/acceptance.

### 0.2 One account, one reservation manager

Inventory `I` updated **only** from private fills (`filled_quantity` per match). Same-side reservation `R_s` = live resting + sent-not-yet-accepted + pending-cancel quantities on side s (a pending cancel is fillable until confirmed, E01). Capacity inside the band: `cap_s = max(0, 100 − s·I − R_s)`. The parent is optimistic (`OVERSUB=True`, `TAKE_OVERSUB=True`) and relies on `_guard`/`_unwind`; **every family keeps the parent's accounting unchanged in its disabled control** and, where it adds orders, computes its own capacity conservatively (including pending). A reservation/race fix is a separate measured change ([02 §R-21](02_reusable_ideas.md)).

Closing/opening split at decision or fill inventory `I` for side `s` quantity `q`: `close = min(q, max(0, −s·I))`, `open = q − close`. Recompute at each partial fill.

### 0.3 Labels and fitting

- Default label for forecast-type targets: `y = mid(now + 5 ms + H) − mid(now + 5 ms)` with `H = 1 s`, market-only mid, from a **replay of the parent policy** (visited states) unless a card says no-user tape. The 5 ms shift aligns with activation. Equal-timestamp rows: label origin is the first callback at or after `now + 5 ms`.
- Fits use only `[0, 1350 s)` of train (available before the first scored fold), embedded as literals. A per-fold expanding refit is only allowed if the embedded coefficients are per-fold artifacts whose availability is recorded; the default is one prefix fit.
- Sampling for fits: at most one example per 50 ms per state, event-time origin. Overlapping 1 s labels → report HAC or block-bootstrap SE; a plain OLS t is not the screen.
- Online updates (where any) use matured labels only (`now − 5 ms − H` or older).

### 0.4 Evaluation and controls (current repository rule, E02)

Five expanding folds, initial fraction .375, locked train; paired block differences vs the exact parent; **t ≥ 2** and gain ≥ 2 % of |baseline| unless a card preregisters a different floor; penalty ≤ parent + 500 and worst sampled fold DD ≤ 1.25 × parent unless stated; concentration: largest paired minute < 50 % of the gain, and gain excluding the best fold still > 0. Fold wins are secondary.

Control types used below:

- **Exact parent (`off`)**: flag disabled; must reproduce parent economics and preferably the action trace.
- **Parity control**: new mechanics enabled but with parameters that should leave actions identical (e.g. O-order never removed); detects accidental behavior change.
- **Sign-flip**: same trigger, opposite direction; a mechanism with real direction must lose here.
- **Delayed placebo**: same trigger shifted later by Δ (default 2 s); separates prediction from insurance (E06/E09).

### 0.5 Timing facts every card assumes (E01)

Sends/cancels/modifies activate 5 ms later against the pre-row book; private fills are synchronous at activation; equal-ready actions keep insertion order; `modify_order` only reduces and keeps priority; IOC residual is discarded; EOF runs one pass over pending actions. "Known at decision" always means the snapshot/trades of the current callback plus private events already delivered.

---

## F1 — RDF: Replenishment-deficit forecast term

### A. Mechanism and novelty

- **ID** `RDF`. **Name** Replenishment-deficit term. **Type** incumbent extension (additive term in the gated take forecast; optional calm fair-skew term). **Parent** C003.
- **Hypothesis (falsifiable).** The signed balance of eaten versus replenished touch liquidity over 300–500 ms, plus the age of an unrefilled depletion, predicts the 1 s post-activation mid change incrementally to HB25+FV on gated-state samples, and adding it to the gated `t_pred` raises paired fold PnL by ≥2 % with t ≥ 2 against an exact parent, while a sign-flipped version loses.
- **Inefficiency.** In a slow cascade, takers exhaust levels faster than passive participants replace them; the market's refill population arrives late and loses to subsequent flow (E07, observed). The absence of a refill is information about continuation that C003 does not read.
- **Who supplies the profit.** Late refillers (E07's "trap refill" class, hypothesized generator population) and late takers who buy after the price has moved; also avoided whipsaw: fewer flips on transient depletions that refill fast.
- **Information not in C003.** HB25 has aggressive flow (what is taken) and mid lags; FV has fresh insert *prices*; neither has the *volume* that returns at or inside the vacated price, nor the elapsed time of an unrefilled depletion. Partial overlap: `last_dir/(1+tsl)` encodes a mid move that has not reverted, which is correlated with "not refilled" (inferred). The incremental test decides.
- **Closest prior work.** FV weight/horizon/smoothing extensions (no gain, E08); pressure lifecycle (+1345, below floor, E08); deep-insert residuals (C006). Different: volume accounting conditional on depletion events rather than insert prices or raw flow. Would revive if `signal_lab` shows incremental correlation on gated samples with ≥2 SE and the post-5 ms cost screen is positive.
- **Frequency / effect size.** Depletions occur several times per second in R3 (E07: ~4.8 refill arrivals/s at vacated levels, observed); broadly repeated. Effect size **unknown**; the design target is a shift of marginal gated takes across the .5 threshold, so the relevant magnitude is ±.25–.5 ticks on the forecast.

### B. Causal observations and state

Per side `s`, maintain:

- `dep_s`: deque of `(t, V)` trade-kind depletions within `RDF_W`; `E_s = Σ V`.
- `ref_s`: deque of `(t, r)` refills within `RDF_W`; `R_s = Σ r`.
- `open_s`: the most recent depletion `(t_dep, P_old, V)` not yet refilled/accepted/continued/timed out, or `None`.
- `hwm`: max numeric market ID seen (shared with FV's `fv_maxid`; read-only reuse).

Update per callback (after the parent's touch scan, before `_features` is consumed):

1. If invalid book or `now − last_cb > 1 s`: clear deques and `open_s`; return `rdf = 0`.
2. Detect depletion on each side (§0.1). If kind `trade` (or `RDF_CANCEL_DEP` and kind `cancel`): push `(now, V)` to `dep_s`; if `open_s` exists mark outcome `continue`; set `open_s = (now, P_old, V)`.
3. For each side with `open_s`: scan market orders on side s at prices at-or-better than `P_old`; sum fresh lots `r` (fresh by §0.1). If `r > 0`: push `(now, r)` to `ref_s`; outcome `refill`, latency `now − t_dep`; clear `open_s`. Else if acceptance (opposite best ≥ `P_old`): outcome `accept`; clear. Else if `now − t_dep > RDF_T1`: outcome `timeout`; clear.
4. Trim deques to `RDF_W`.
5. Features:
   - `rdf_vol = tanh( ((E_ask − R_ask) − (E_bid − R_bid)) / RDF_SCALE )` (ask depletion without refill is bullish → positive).
   - `rdf_age = 1[open_ask with age ∈ [RDF_T0, RDF_T1]] − 1[open_bid with age ∈ [RDF_T0, RDF_T1]]`.
   - `rdf = rdf_vol + RDF_AGE_W · rdf_age`, clipped to ±1.5.

Warmup: none beyond `RDF_W` of history; `rdf = 0` until the first depletion. Refresh clock: every public callback. Private fills are included in `V` (our own quote being eaten is a depletion of market liquidity at that price only if market lots were eaten; compute `V` from `trades` with `maker_owner == 'market'` to exclude our own filled lots from "market liquidity eaten"; variant `RDF_OWN_FILLS=1` includes them).

Known at decision: everything above from the current callback. Equal-timestamp rows each produce a callback; depletion/refill are evaluated per callback, so a depletion and its refill in two tied rows are seen as two callbacks with latency 0 → counted as refill (`RDF_T0 > 0` keeps it out of `rdf_age`).

Indistinguishable in principle: a refill order at `P_old` that was inserted outside the window and became visible (reappearance) vs a genuinely new order — both count as refill (by the price-better-than-previous-best rule both are "fresh"); this is the desired economic meaning (liquidity is back).

### C. Forecast, fitting and decision target

- **Cheapest version**: fixed weight `RDF_W_TAKE` on `rdf`, no fitting.
- **Fitted version** (`RDF_FIT=1`): on `[0,1350)` gated-state samples (parent regime flag from a parent replay), regress residual `y − (HB25 + FV)` on `[rdf_vol, rdf_age]`, ridge λ = 1 on standardized features, coefficients clipped to `[0, 1.5]`, embedded. Target: 1 s mean (direction channel). Path to PnL: marginal gated takes cross `.5` earlier when liquidity is not returning; takes are suppressed when it is.
- **Richer alternative** (`RDF_HAZARD=1`): per-side EWMA refill probability `p̂_s` of `1[refill latency ≤ RDF_T0']` (α = .05, prior .6, `n_min` = 20); innovation `inn_s = 1[open_s, age ≥ RDF_T0'] · p̂_s − 1[refilled in last RDF_W with latency ≤ RDF_T0'] · (1 − p̂_s)`; `rdf_hz = inn_ask − inn_bid`. Justified only if the refill-latency distribution is bimodal or drifts within the session (**unknown U-1**, measured by the first diagnostic). Without that observation the hazard adds a parameter, not information.

### D. Trading policy and order lifecycle

- **Channel.** In the gated branch after `t_pred += self.fv_signal` (≈L706–707): `t_pred += RDF_W_TAKE * rdf`. Nothing else changes: `_take` sizing, cooldown, `OPPQ`, slip, calibration-off, passive pull all as parent.
- **Variant channel (calm fair skew)**: after `pred += self.fv_signal` (≈L537): `pred += RDF_W_FAIR * rdf` — affects passive join/step-back/pull and calm takes. Off in the first batch.
- Already long/short/full, partial fills, pending takes, cancel races, exits, terminal valuation: **identical to parent** (`_take` returns if a take is pending; `_guard`/`_unwind` unchanged).
- **Numerical example (success).** Gated. Asks at 101 (120 lots), 102 (90), 103 (200). Over 350 ms, buyers eat 101 and 102 (`E_ask = 210`); fresh asks at ≤101: none; at ≤102: a 30-lot ask (`R_ask = 30`); `open_ask` age 180 ms. `rdf_vol = tanh(180/500) = .35`, `rdf_age = +1` → `rdf = .35 + .25 = .60`. Parent `t_pred = .38` (below .5, no take). With `RDF_W_TAKE = .25`: `.38 + .15 = .53 > .5` → buy IOC 200 at 103, 200 of 200 filled (touch had 200). Mid 1 s later 106.5 → +3 ticks on 200 lots; the parent would have taken 60 ms later at 104 after `t_pred` rose on its own (illustrative).
- **Numerical example (failure, partial fill + cancel race).** Same trigger, but a 180-lot refill arrives at 102 within 5 ms of our send: our IOC activates against 103 (touch now 40 lots) → 40 filled, 160 discarded; the parent's `_take` cooldown (50 ms) then blocks; `rdf` drops to ≈0 as `R_ask` rises; the next callback's `t_pred` is .31 → no re-take. We hold +40 opening lots bought at 103 while the mid reverts to 101.5: −1.5 × 40 = −60. The parent without RDF would not have taken at all.

### E. Parameter table

| Name | Meaning | Units | Domain | Default | First-stage values | Spacing | Rationale | Mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `RDF_W` | window for `E_s, R_s` | ms | 100–2000 | 500 | 500 only | — | matches FV's long window; lagged flow beyond 1 s is in HB25 | fixed |
| `RDF_SCALE` | tanh scale for net lots | lots | 100–3000 | 500 | 500 only | — | ≈ median R3 touch (E03); saturates on multi-level sweeps | fixed |
| `RDF_T0` | min age for `rdf_age` | ms | 0–200 | 20 | 20 only | — | lets the fast refill subpopulation arrive; 90 % of refills ≥5 ms (E07) | fixed; revisit after U-1 |
| `RDF_T1` | max age / episode timeout | ms | 200–2000 | 500 | 500 only | — | beyond ~1 s the mid lags already encode it | fixed |
| `RDF_AGE_W` | weight of age indicator inside `rdf` | — | 0–1 | .25 | 0, .25 | linear | separates volume balance from the open-episode flag | fixed |
| `DEP_MIN_Q` | min eaten lots for a trade depletion | lots | 5–100 | 20 | 20 only | — | ignores dust levels; also ½ of previous touch rule | fixed |
| `RDF_CANCEL_DEP` | count cancel-kind depletions | bool | — | 0 | 0 | — | cancel residuals were small (E08); variant reserved | fixed |
| `RDF_OWN_FILLS` | count own filled lots in `V` | bool | — | 0 | 0 | — | market liquidity is the quantity of interest | fixed |
| `RDF_W_TAKE` | weight in gated `t_pred` | ticks/unit | −1–1 | .25 | .25, .5, −.25 (control) | linear | gated threshold is .5; `rdf` ∈ ±1.5 → ±.375 at .25 | fixed → fitted in RDF-F |
| `RDF_W_FAIR` | weight in calm `pred` | ticks/unit | 0–.5 | 0 | 0 (reserved .25) | — | calm passive decision is quantized; effect would be via pull/step-back | fixed |
| `RDF_HAZARD` | use hazard innovation | bool | — | 0 | 0 | — | only after U-1 | fixed |
| `RDF_FIT` | prefix-fitted weights | bool | — | 0 | 0, then 1 | — | fixed weight first; fit tests whether magnitude matters | offline |

Behavioral equivalence: `RDF_W_TAKE` values that never move `t_pred` across `.5` on any gated callback give identical traces; check with the action-trace hash ([02 §R-17](02_reusable_ideas.md)) before paying for a run. `RDF_AGE_W=0` with `RDF_W_TAKE=.25` and `RDF_AGE_W=.25` with the same weight can coincide if open episodes are rare in gated state — the diagnostic counts them.

### F. Variants and first batch

| ID | Change from parent | Question | Control | Expected failure signature |
| --- | --- | --- | --- | --- |
| RDF-0 | flag off | parity | exact parent | must reproduce 217012 / folds / 350 penalty |
| RDF-1 | `RDF_W_TAKE=.25, RDF_AGE_W=0` | does volume balance alone help | RDF-0 | \|t\|<2 |
| RDF-2 | `RDF_W_TAKE=.25, RDF_AGE_W=.25` | does the open-episode flag add | RDF-1 | no difference from RDF-1 → age is redundant with `tsl` |
| RDF-3 | `RDF_W_TAKE=.5, RDF_AGE_W=.25` | magnitude | RDF-2 | worse than RDF-2 → over-triggering (more takes, lower taker markout) |
| RDF-C1 | `RDF_W_TAKE=−.25, RDF_AGE_W=.25` | sign-flip control | RDF-0 | must lose; if it gains, the mechanism is not what is claimed (cf. OFI reversed, E08) |
| RDF-C2 | RDF-2 with `rdf` delayed 2 s | insurance placebo | RDF-0 | must not match RDF-2's gain |
| RDF-F | RDF-2 with prefix-fitted weights | reserved | RDF-2 | only if RDF-2 passes |

First batch = 6 runs (RDF-0…C2). Prerequisite: `signal_lab --feature rdf_vol` (and `rdf_age`) with base HB25+FV on gated samples and all samples: incremental OOS correlation ≥ 2 SE above zero and positive post-5 ms cost screen. Stop: if RDF-2 vs RDF-0 has |t| < 2, close the family; do not sweep `RDF_W`/`RDF_T0`/`RDF_SCALE`. A later attempt must change mechanism (e.g. hazard innovation after U-1 shows a bimodal latency).

### G. Feasibility, failure modes, priority

- O(levels within K of touch) per callback on top of the parent's scan; three bounded deques per side; no fitting at runtime.
- Dependencies: none new; reads `fv_maxid` for `hwm`. `signal_lab` needs the feature as a causal adapter (one new feature function) and a **gated-state sample mask** derived from a parent replay (small adapter; see [03 §4](03_execution_handoff.md)).
- Minimum diagnostic to falsify cheaply: distribution of refill latency and refill ratio `R/E` per depletion in `[0,1350)` and the incremental correlation table. If the refill ratio is ≈1 within 20 ms for >80 % of depletions in gated state, the signal has no support.
- Failure modes: collinearity with `last_dir/tsl` and FV offsets; own quotes at `P_old` distorting "market liquidity returned" (excluded by owner filter); window-boundary depletions (>20 ticks) — ignored.
- Priority **1**: cheapest genuinely new observable aimed at the identified lever; complements OHC (different channel) and CRX (input).

---

## F2 — CRX: Cascade rider (gated-rule replacement; standalone diagnostic)

### A. Mechanism and novelty

- **ID** `CRX`. **Type** replacement of the gated take rule (≈L688–720 inside `if gated:`) by a hysteresis position controller; standalone mode (`CRX_STANDALONE=1`) for mechanism diagnosis only. **Parent** C003.
- **Hypothesis.** Inside the gated state, a position controller with (i) a liquidity-adjusted flow and replenishment composite `S`, (ii) entry persistence, (iii) exit hysteresis and (iv) an exhaustion flatten, produces higher paired fold PnL than threshold-on-mean takes (`t_pred > .5`, 50 ms cooldown), with the same ±100 band and 200-lot IOCs.
- **Inefficiency.** During a cascade `t_pred` oscillates around .5 (calibration off, FV added) → whipsaw flips, each costing ≈ spread + impact on 200 lots; and C003 holds through the reversal because it has no exhaustion concept (it only flips on an opposite signal). Observed support: 84 % of the oracle gap lies in episode windows (E05); momentum-lifecycle slow recovery +3134 but with penalty (E08) shows recovery logic matters.
- **Profit supplier.** As RDF; plus removed whipsaw cost (an avoided cost, not a counterparty).
- **Not in C003.** LAF (flow ÷ reachable depth over K ticks); explicit flip cost in the entry threshold; persistence; exhaustion flatten. The `FLIP/LIM_K/TAKE_SLOW` hooks are hysteresis on a slow EMA of the *same* `pred`; `VM_MODE` is a 28-tick/10 s momentum target. CRX-3 (controller with old signal) isolates what is new.
- **Closest prior.** Follow overlays (E07, lose: additional orders); `VM_MODE`; `FLIP`. Different: replacement, not addition; inputs; exhaustion exit.
- **Frequency.** ~150 episodes/hour ≥10 ticks within 2 s (E05); gated time ≈30 % (E03 on joint6, inferred similar for C003). A rare-but-repeated bet with large per-episode stakes; effect size unknown, bounded above by the oracle gap in episodes.

### B. Causal observations and state

Inputs per callback (market-only):

- `LAF = clip( K · ( F⁺_W / max(D_ask(K), D_MIN) − F⁻_W / max(D_bid(K), D_MIN) ), −2K, 2K )` — "ticks the recent flow would move the price if it continued against current reachable depth".
- `rdf` from F1 (shared code).
- `dm = clip(mid − mid(now − 300 ms), −4, 4)` (parent's lag `lags[1]`).
- `S = w_laf·LAF + w_rdf·rdf + w_dm·dm`.
- Exhaustion on the ridden side (long: ask side): `R_ask(200 ms) ≥ ρ_exh · E_ask(200 ms)` with `E_ask(200 ms) ≥ DEP_MIN_Q`, i.e. refills have caught up with depletions.

Controller state `pos_tgt ∈ {−1, 0, +1}`, `n_conf`, `t_first_conf`, `t_last_conf`, `t_entry`.

Transitions (evaluated once per callback when gated; in standalone mode when the onset detector is on):

- `FLAT → LONG`: `S ≥ S_in` on `N_CONF` consecutive callbacks spanning ≥ `T_CONF` → `pos_tgt = +1`, `t_entry = now`. Symmetric for SHORT.
- `LONG → FLAT`: `S ≤ S_out` **or** exhaustion **or** `now − t_last_conf > T_MAX` (no reconfirmation `S ≥ S_in` within `T_MAX`). Variant `CRX_HOLD=1`: instead of FLAT, keep inventory and set `pos_tgt = 0` meaning "no new orders" (only flips on the opposite signal), which is the parent's behavior.
- `LONG → SHORT`: `S ≤ −S_in` with persistence (direct flip).
- On gate exit (parent's `gated` turns false): controller resets to FLAT without trading; the parent's calm policy handles the inventory (same as parent today).

Known at decision: `S`, inventory, pending take. Only after activation: fill quantity (private) → `pos_tgt` is not reached until the next callback's re-take.

### C. Forecast / learning

Rule-based; weights fixed in the first batch. The richer alternative is to replace `S` with the FPT classifier's `P(up) − P(down)` (F5/F6 share the channel; separate experiment). The extra observation that would justify learning weights: the conditional reversal rate as a function of `S` sign changes (diagnostic D-2 in [03](03_execution_handoff.md)); if reversals follow `S` sign changes with a lead of ≥100 ms, fit `w` by logistic regression on prefix episodes; otherwise keep fixed.

### D. Trading policy and order lifecycle

- **Execution.** When `pos_tgt·100 − I − pending_same_side ≥ CRX_MIN_Q`: IOC at the touch (`a1` for buys) ± `CRX_SLIP`, `qty = min(TAKE_MAX, room)` with the parent's `room` (band, same-side exposure); cooldown `CRX_COOL` between IOCs; re-take after partials until target reached or state changes. Flatten orders are IOCs sized to `|I|` only (closing), never crossing to the other sign. Uses the parent's `_take` with the `_TAKE` tag so `_guard`/`_unwind` and `pending_take` guard apply.
- **Precedence.** Unwind > flatten > flip > entry. The parent's `t_pred` rule is **disabled** in gated state when `CRX_MODE=1` (the control CRX-0 keeps it).
- **Already long and S flips sign**: persistence applies to the opposite entry; between `S_out` and `−S_in` the controller is FLAT-or-hold per `CRX_HOLD`.
- **Partial fill**: `I` moves part-way; the next callback re-takes if the state persists; if the state has flipped, the residual target is the new one (no chase of the stale target).
- **Exit latency/costs**: flattening 100 lots at the touch; terminal: sweep-valued (unchanged).
- **Example (success).** Gated at t=0 after a 3-tick drop. `D_ask(3)=260`, `F⁺_300=720`, `F⁻_300=40`, `D_bid(3)=900` → `LAF = 3·(720/260 − 40/900) = 8.2 → clip 6`; `rdf = .5`; `dm = +2` → `S = 6 + .25 + .5 = 6.75 ≥ S_in=1`. Two callbacks 12 ms apart confirm (≥`T_CONF`=10 ms) → buy IOC 200 at 104 (I = −100 → touch 150 lots → I = +50), 50 ms later buy 50 at 105 (I = +100). Mid rises to 110 over 2.4 s; `R_ask(200ms)=310 ≥ .8·E_ask(200ms)=.8·340` → exhaustion → sell IOC 100 at bid 109. Realized ≈ (109−104.2)×100 ≈ +480 on the entry lots plus the −100→0 closing leg; the parent would hold +100 into the reversal unless `t_pred < −.5` fired.
- **Example (failure, transient sweep).** `S` jumps to 1.3 on a 2-level sweep; confirmed; buy 200 at 104 (full fill). 120 ms later 200 lots refill at 102–103 → `rdf` → −.3, `LAF` → .4, `S = .55 ≤ S_out`? With `S_out=.25` not yet; exhaustion fires (`R ≥ .8E`) → flatten sell 100 at 102: −2 × 100 = −200, and the −100→0 leg bought at 104 vs. prior short entry — whipsaw. The parent would have taken too (`t_pred` likely > .5) but held; whether holding was better depends on the next second. **Cancel-race case**: our flatten IOC is pending when the gate turns off; it still activates (IOCs cannot be recalled in time) → inventory 0 at calm resumption, the parent re-quotes both sides.

### E. Parameter table

| Name | Meaning | Units | Domain | Default | First-stage | Spacing | Rationale | Mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `CRX_MODE` | 0 off, 1 replace gated rule, 2 standalone | cat | — | 1 | 0, 1 (2 as diagnostic) | — | replacement is the economic question | fixed |
| `CRX_K` | reachable-depth ticks | ticks | 2–5 | 3 | 3 | — | R3 thin touch, deep beyond (E03); 3 covers a 2-level sweep + 1 | fixed |
| `D_MIN` | depth floor in LAF | lots | 20–200 | 50 | 50 | — | avoids division blow-up on empty levels | fixed |
| `CRX_W` | flow window for LAF | ms | 100–1000 | 300 | 300 | — | HB25's 300 ms flow exists; LAF differs by depth normalization | fixed |
| `w_laf, w_rdf, w_dm` | composite weights | ticks/unit | — | 1, .5, .25 | fixed | — | LAF already in ticks; `rdf` ±1.5; `dm` ±4 | fixed (fit later if D-2 supports) |
| `S_in` | entry threshold | ticks | .5–2 | 1.0 | 1.0, 1.5 | linear | ≈ spread + half impact of a 200-lot take at thin touch | fixed |
| `S_out` | exit threshold | ticks | 0–S_in | .25 | .25 | — | hysteresis; must be < `S_in` | fixed |
| `N_CONF` | persistence callbacks | count | 1–5 | 2 | 2 | — | one callback can be a single row artifact | fixed |
| `T_CONF` | persistence time | ms | 0–100 | 10 | 10 | — | ≈ 4 events at 401/s; longer loses the move | fixed |
| `T_MAX` | hold without reconfirmation | ms | 1000–5000 | 3000 | 3000 | — | cascades are multi-second (E06) | fixed |
| `ρ_exh` | refill/eaten ratio for exhaustion | — | .5–1.2 | .8 | .8 | — | liquidity restored ⇒ pressure spent | fixed |
| `CRX_HOLD` | 0 flatten on exit, 1 hold (parent-like) | bool | — | 0 | 0, 1 | — | materially different action mapping | fixed |
| `CRX_COOL` | IOC cooldown | ms | 20–200 | 50 | 50 | — | parent's gated value | fixed |
| `CRX_SLIP` | ticks through touch | ticks | 0–1 | 0 | 0 | — | +1/+2 lost on C006 (E09) | fixed |
| `CRX_MIN_Q` | min lots to act | lots | 1–50 | 10 | 10 | — | avoid dust IOCs | fixed |
| Standalone only: `ON_DM`, `ON_NDEP` | onset: \|dm\| ≥ ticks and ≥ depletions in 300 ms | ticks, count | — | 2, 2 | 2, 2 | — | diagnostic mode | fixed |

Equivalence note: `S_in` values between consecutive attainable `S` levels (LAF is discrete at thin depth) can be behaviorally identical; detect with the action-trace hash.

### F. Variants and first batch

| ID | Change | Question | Control | Failure signature |
| --- | --- | --- | --- | --- |
| CRX-0 | `CRX_MODE=0` | parity | exact parent | reproduces parent |
| CRX-1 | replace, flatten on exit | full mechanism | CRX-0 | \|t\|<2 or penalty > parent+500 |
| CRX-2 | replace, `CRX_HOLD=1` | is the flatten the value or the cost | CRX-1 | if CRX-2 > CRX-1: exhaustion exit is wrong/too early |
| CRX-3 | controller with `S = t_pred` (parent signal, `S_in=.5`, `S_out=.1`) | controller vs signal | CRX-0, CRX-1 | if CRX-3 ≈ CRX-1: the new signal adds nothing; if CRX-3 ≈ CRX-0: the controller adds nothing |
| CRX-4 | CRX-1 with `S_in=1.5` | threshold sensitivity (single point) | CRX-1 | — |
| CRX-C1 | CRX-1 with sign-flipped LAF and rdf | direction control | CRX-0 | must lose |
| CRX-S | standalone (`CRX_MODE=2`), flat in calm | mechanism PnL inside gated windows vs parent's gated-window PnL (via `explain`) | — | diagnostic only; not a promotion candidate |

First batch = 6 runs + CRX-S. Prerequisite: none beyond RDF code; LAF is a few lines. Stop: CRX-1 vs CRX-0 |t| < 2 **and** CRX-3 ≈ CRX-0 → close. If CRX-3 > CRX-0 with t ≥ 2 but CRX-1 ≈ CRX-3, keep the controller and drop the new signal (a legitimate partial result). Do not sweep `S_in/S_out/T_MAX` grids.

### G. Feasibility, failure modes, priority

- O(levels within K) per callback; constant state.
- Dependencies: RDF code; `explain` for gated-window attribution (exists).
- Cheap falsification: D-2 diagnostic (conditional reversal rate after `S` sign change in prefix episodes) and the count of parent gated flips per episode (whipsaw count). If the parent flips < 1.5× per episode on average, there is no whipsaw cost to remove.
- Failure modes: exhaustion false positives in cascades with intermittent refills (loses the hold); entry too late relative to the parent's .5 rule (persistence costs 10–20 ms); gate exit interplay.
- Transfer risk: `K`, `D_MIN`, `ρ_exh` depend on R3's depth profile; the mechanism (refill ratio) is dimensionless and more portable than the thresholds.
- Priority **2**; the strongest "different decision rule" candidate; competes for the same channel as FPT/VSR (run separately).

---

## F3 — OHC: Opening-half control of passive flips

### A. Mechanism and novelty

- **ID** `OHC`. **Type** incumbent extension on the passive channel (`_side`, ≈L976–1017). **Parent** C003 (calm state only; passive quotes are pulled when gated).
- **Hypothesis.** Splitting each reducing-side quote into a closing order (size `−s·I`) and a separately managed opening order (size `100`) at the same price, and removing only the opening order under weak or adverse evidence while keeping the closing order's FIFO slot, raises paired fold PnL ≥ 2 % with t ≥ 2 and reduces worst-fold DD, against an exact parent and against a parity control that never removes the O-order.
- **Inefficiency.** A single 200-lot order flips us at the moment of a large aggressive order on weak evidence (E05 worst loss). `CLOSE_ONLY_IMPROVE` showed the opening half of *improved* quotes is the DD source (−64 % DD for −.65 % PnL, E09) — a tradeoff, not an improvement, because it removed the opening half unconditionally on `pred < PULL_TH`.
- **Profit supplier.** Avoided adverse opening fills on sweeps that precede continuation; retained closing captures. No new counterparty.
- **Not in C003.** Two-order structure; conditional O-order; FIFO retention of the closing half; `modify_order` for the priority-preserving guard ([02 §R-9](02_reusable_ideas.md)).
- **Closest prior.** `CLOSE_ONLY_IMPROVE` (E09), flow opening cap +2469 (E08, joint6, below floor), touch-imbalance cap +2829 (E08). Different: closing-half priority preserved; same-price FIFO means the O-order fills only when the sweep exceeds the closing quantity plus all market lots ahead; conditions include a runway (depth) term not previously used. Revives the "opening cap" family because those caps resized or pulled *both* halves.
- **Frequency.** Every calm reducing-side quote (thousands per hour); broadly repeated. Effect size: bounded by the opening-half fill PnL; `CLOSE_ONLY_IMPROVE` moved 1.4 k on improved quotes only (observed); OHC addresses touch quotes as well — **unknown** magnitude, plausibly 1–3 %.

### B. Causal observations and state

- `s_red` = reducing side sign (`−sign(I)`); when `I = 0` both sides are pure opening: O-orders only (closing 0). The parent quotes both sides at `I=0` with 100 lots each (cap = 100).
- O-order adverse condition `adv_O` (variants, evaluated per callback for the reducing side only):
  - (a) **forecast**: `s_O·(pred + fv_signal) < −OHC_TH` where `s_O = s_red` is the direction the O-order opens; note the parent pulls the whole side at `|pred| > .6`, so `OHC_TH ∈ [.2, .45]` acts in the band the parent ignores.
  - (b) **runway**: the O-order opens a position that profits if the price moves in direction `s_O`... (a sell O-order opens a short, profits if price falls: needs thin **bid** side). `adv_O_runway = D_{−s_O}(OHC_K) > Q_RUN` where `Q_RUN` is the prefix 75th percentile of `D_s(3)` (min 1000 observations; fallback: condition off).
  - (c) **alarm**: ID-gap burst (≥3 IDs within 30 ms, E06) within the last `OHC_ALARM_HOLD` — insurance variant, requires the delayed placebo.
- State per side: `c_oid` (closing order), `o_oid` (opening order), `o_removed_at`.

Known at decision: `I`, `pred`, `fv_signal`, depth, pending orders. Fill roles recomputed at each private fill: a C-order of size `−s·I` always equals current closing capacity as it fills (each fill reduces `|I|` and the remaining C quantity equally); an O-order of 100 is the opening capacity. When the *other* side fills (|I| grows), closing capacity grows by the filled amount: send a top-up C-order (back of queue) if the gap ≥ `OHC_TOPUP_MIN`.

### C. Forecast / learning

None in the first batch (rule). The richer alternative is a prefix-fitted logistic model of "O-order fill followed by adverse 1 s markout" on `[pred+fv, D_{−s}(3), qi, sweep size]` — i.e. conditional adverse selection of the opening half. It needs the diagnostic of O-fill markouts by condition (cheap from a parent replay by tagging which lots of a 200 fill were opening). Only worth it if (a)/(b) rules show the effect is there but thresholds are unstable.

### D. Trading policy and order lifecycle

- In `_side`, when `OHC_MODE ≥ 1` and the side is reducing (or `I = 0`): target price `target` as parent; closing qty `c = min(ORDER_SIZE, max(0, −s·I))`; opening qty `o = min(100, cap − c)`.
  - Ensure C-order of `c` at `target` (kept while within `[lo, hi]` exactly as the parent keeps orders); if the existing C-order is at `target` keep it (priority); if `c` grew, top-up as above.
  - If `not adv_O` and `now − o_removed_at ≥ OHC_REARM`: ensure O-order of `o` at `target` (`OHC_MODE=1`) or at `target − s·1` (one tick worse, `OHC_MODE=2`), sent **after** the C-order in the same callback (insertion order → FIFO behind it at equal price).
  - If `adv_O`: cancel the O-order only (never the C-order); record `o_removed_at`.
  - `MAX_ORDERS` counts both; the parent's 5 is enough for 2 per side plus a take.
- All other channels unchanged. In gated state nothing rests (parent).
- **Parity control** (`OHC_MODE=1, adv_O ≡ False`): C+O at the same price in the same batch should fill identically to one 200 order (FIFO within our two consecutive activations). Verify with the action/fill trace; a discrepancy means the simulator orders equal-ready actions differently than assumed and must be understood before any OHC result is read.
- **Example (success).** `I = +100`, spread 1, `a1 = 101` (qa 480). Parent would rest 200 at 101. OHC: C 100 at 101, O 100 at 101 behind it. `pred+fv = +.35`, `OHC_TH = .3` → `adv_O` (bullish forecast; opening a short is adverse) → O canceled. A 700-lot sell sweep hits 101: market 480 + our C 100 fill (I → 0); the O would have filled 100 more at 101 (I → −100) and the mid then rises 3 ticks within 1 s: avoided −300. The C fill is kept: +.5 capture.
- **Example (failure).** Same book; `pred+fv = −.1` (not adverse) → O rests. A 600-lot sell sweep fills C and O: I = −100 at 101; the price falls 4 ticks → +400, same as parent. Then `pred+fv` turns +.4 → O condition would cancel, but the O has already filled: OHC does nothing different from the parent here. **Capacity race**: both C and O live (200 reserved), a 150-lot take is requested by the forecast on the same side: parent `TAKE_OVERSUB` cancels C and O and sizes the IOC ignoring them — unchanged; the 5 ms double-exposure risk is the parent's.
- **Gap scenario**: callback gap > 1 s → parent re-quotes; O-order state resets (`o_removed_at = 0`).

### E. Parameter table

| Name | Meaning | Units | Domain | Default | First-stage | Spacing | Rationale | Mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `OHC_MODE` | 0 off; 1 C+O same price; 2 O one tick behind | cat | — | 1 | 0, 1, 2 | — | 2 is a materially different action (O fills only after the level is swept) | fixed |
| `OHC_TH` | forecast adverse threshold for O | ticks | .1–.6 | .3 | .3, .45 | linear | must be < `PULL_TH` .6; .2 would act on noise (`ENTRY_ZHI` −.1 zone) | fixed |
| `OHC_RUN` | enable runway condition | bool | — | 0 | 0, 1 | — | separate mechanism from forecast | fixed |
| `OHC_K` | runway depth ticks | ticks | 2–5 | 3 | 3 | — | as CRX | fixed |
| `Q_RUN` | runway quantile threshold | lots | prefix q75 of `D_s(3)` | fitted | fitted | — | freezes at prefix; min 1000 obs; fallback off | offline |
| `OHC_ALARM` | enable ID-burst alarm condition | bool | — | 0 | 0 (reserved) | — | insurance; needs placebo | fixed |
| `OHC_ALARM_HOLD` | alarm hold | ms | 100–1000 | 500 | 500 | — | E06 pull was 100 ms; longer for the opening half only | fixed |
| `OHC_REARM` | min time before re-sending O | ms | 50–500 | 100 | 100 | — | avoid cancel/resend churn at threshold | fixed |
| `OHC_TOPUP_MIN` | min closing top-up | lots | 5–50 | 20 | 20 | — | avoid dust orders | fixed |

Equivalence: `OHC_TH` ∈ (.45, .6) rarely binds separately from `PULL_TH`; `OHC_MODE=2` at spread 1 places O at `b1−1`/`a1+1`, which is inside the parent's `MAX_DEPTH=2` — allowed.

### F. Variants and first batch

| ID | Change | Question | Control | Failure signature |
| --- | --- | --- | --- | --- |
| OHC-0 | off | parity | parent | reproduces |
| OHC-P | mode 1, `adv_O ≡ False` | two-order parity | OHC-0 | must reproduce economics (ideally trace) |
| OHC-1 | mode 1, forecast `.3` | core | OHC-0, OHC-P | \|t\|<2; or DD down with PnL down (tradeoff, fail) |
| OHC-2 | mode 2, forecast `.3` | O one tick behind | OHC-1 | fewer O fills, lower PnL → the sweeps that fill O are the valuable ones |
| OHC-3 | mode 1, forecast `.3` + runway | does depth add | OHC-1 | — |
| OHC-C1 | mode 1, condition sign-flipped (remove O when forecast *supports* opening) | direction | OHC-0 | must lose |

First batch = 6. Stop: OHC-1 and OHC-3 both |t| < 2 → close; reserved: alarm condition (only after JMP diagnostic), learned adverse-selection model.

### G. Feasibility, failure modes, priority

- O(1) extra state per side; two orders instead of one.
- Dependencies: none; the fill trace comparison for OHC-P needs `explain`'s first-divergence output (exists).
- Cheap falsification: from a parent replay, tag opening lots in each reducing-side fill and compute their 1 s/5 s markout conditional on `pred+fv` and `D_{−s}(3)`. If opening-lot markout is not worse when `adv_O` holds, the condition has no support.
- Failure modes: simulator equal-ready ordering differs from assumption (caught by OHC-P); `MAX_ORDERS` saturation; churn.
- Priority **3**: cheapest action-side change at the identified leak; complementary to RDF/CRX (different state and channel).

---

## F4 — ARD: Aggressor demand satisfaction and visible residual

### A. Mechanism and novelty

- **ID** `ARD`. **Type** new observable feeding the gated take forecast (overlay term) and OHC's runway; standalone signal screen first. **Parent** C003.
- **Hypothesis.** The share of aggressive volume from orders that exhausted a level without resting (possibly unsatisfied demand) and the signed volume of visible residuals (crossing LIMITs resting after sweeping) predict 1 s continuation incrementally to HB25+FV; a positive residual on the bid after a buy sweep marks persistent demand (and a visible floor), while predominantly satisfied flow marks exhaustion.
- **Inefficiency.** Takers whose demand exceeds available liquidity continue; the market's refill population does not condition on this. C003 treats 300 lots from one unsatisfied sweeper and 300 lots from ten satisfied 30-lot orders identically (tanh of signed volume).
- **Who supplies the profit.** Late refillers and late takers as above.
- **Not in C003.** Per-aggressor satisfaction class; residual size and limit price. Partial overlap: "exhausted a level" ≈ "trade moved the mid", which HB25 sees via mid lags; the **residual reveal** is the genuinely new part.
- **Closest prior.** Large-IOC follow (E07: markout +.5 to +1.16 for ≥300 lots but overlays lose) — different: no new order stream; conditioning on satisfaction rather than size. Trade-history predictor (E11): different target and no satisfaction feature.
- **Frequency.** Aggressive orders: thousands per hour. Visible residuals: **unknown U-3** (count taker IDs reappearing as makers in the same callback); if < 1/min the residual term is dropped and only the satisfaction share remains.

### B. Observations

Per callback, group `trades` by `taker_order_id`. For aggressor X with side σ (ask book side → buy), executed `E_X`, deepest price `p_k`, pre-row available at `p_k`: `A(p_k)` = market quantity at `p_k` from the previous snapshot adjusted by our own activations (we know our own sends) — approximate; errors only affect the class boundary.

- `sat` if `E_X,k < A(p_k)` (stopped before exhausting the level ⇒ fully filled ⇒ size = `E_X`).
- `res(R, P_lim)` if X's `order_id` appears in this callback's snapshot as a resting order on X's side: `R` = resting quantity, `P_lim` = its price; original size `E_X + R`.
- `amb` otherwise (level exhausted, nothing rests: IOC with unknown residual ≥ 0 or exactly filled LIMIT).

Features over window `ARD_W = 500 ms`:

- `u_s = Σ_{amb or res} E / Σ_all E` per side (unsatisfied share; 0 if no flow).
- `res_net = tanh( (Σ_{buy res} R − Σ_{sell res} R) / ARD_RES_SCALE )` over `ARD_RES_W = 2 s`, decayed by removal when the residual order disappears (filled/canceled — observable by ID).
- `ard = w_u·(u_buy·F⁺_W − u_sell·F⁻_W)/ARD_SCALE` (clipped ±1) `+ w_r·res_net`.

Known at decision: all from the current callback (the residual rests in the same row). Confounds: own orders hit by X (private fill) are part of `A`; a cancel of X's residual later is visible by ID.

### C. Fitting

Signal screen first (`signal_lab` adapter: `u_s`, `res_net`, `ard`). Then the fitted weight as in RDF-F. Richer alternative: none needed; the observable is the content.

### D. Policy

- Channel 1: gated `t_pred += ARD_W_TAKE · ard` (same site as RDF; run separately from RDF, then combined as its own matched experiment).
- Channel 2 (reserved): OHC runway input — a visible residual bid of `R ≥ ARD_FLOOR` at or above `b1` lowers the risk of an opening long (floor) → `adv_O` false for the buy O-order; symmetric.
- Example: buy LIMIT sweeps 101 (120) and 102 (90), rests 180 at 102 as the new best bid (`b1 = 102`, `a1 = 103`). `res_net = tanh(180/300) = .54`; `u_buy = 1`. `ard ≈ .4 + .27`. Gated `t_pred .3 + .25·.67 = .47` → no take at `.5`; with the next 40-lot satisfied buy → `u_buy` falls, `ard` falls. Failure: the residual is canceled 30 ms later (the bidder withdraws) → `res_net` → 0; if we took on it, we hold +100 into a reversal.

### E. Parameters

| Name | Meaning | Units | Default | First-stage | Rationale | Mode |
| --- | --- | --- | --- | --- | --- | --- |
| `ARD_W` | satisfaction window | ms | 500 | 500 | matches RDF | fixed |
| `ARD_SCALE` | lots scale for `u·F` | lots | 500 | 500 | ≈ touch | fixed |
| `ARD_RES_W` | residual memory | ms | 2000 | 2000 | residuals rest seconds | fixed |
| `ARD_RES_SCALE` | tanh scale for residual lots | lots | 300 | 300 | half a touch | fixed |
| `w_u, w_r` | component weights | — | 1, .5 | fixed | — | fixed → fitted |
| `ARD_W_TAKE` | gated weight | ticks/unit | .25 | .25, −.25 | as RDF | fixed |
| `ARD_FLOOR` | residual floor for OHC | lots | 150 | reserved | — | fixed |

### F. Variants

ARD-0 off; ARD-1 `ARD_W_TAKE=.25` (satisfaction only, `w_r=0`); ARD-2 full; ARD-C1 sign-flip; ARD-C2 2 s delay. First batch 5 runs after the signal screen. Stop on |t| < 2 for ARD-2.

### G. Feasibility

O(trades + levels) per callback; small dicts keyed by residual IDs with expiry. Diagnostic to falsify: U-3 count; satisfied share distribution calm vs gated; incremental correlation. Failure: `A(p_k)` reconstruction errors at tied timestamps; rarity. Priority **4**; cheap screen, shares the channel with RDF.

---

## F5 — FPT: First-passage flip target

### A. Mechanism and novelty

- **ID** `FPT`. **Type** forecast-target replacement for the gated take trigger (optional calm). **Parent** C003.
- **Hypothesis.** A prefix-fitted multinomial model of the first ±K-tick passage within T (classes up / down / timeout) on HB25's feature vector plus RDF/LAF/depth features, used as the gated trigger `P(up) − P(down) > θ`, beats `HB25 + FV > .5` on paired fold PnL because the ±100 flip pays only for moves larger than its round-trip cost and the mean target cannot separate "likely +.6" from "20 % chance of +4".
- **Not in C003.** Target class; timeout class (explicitly "no move": in quiet gated moments a .55 mean with high timeout probability is a wasted spread).
- **Closest prior.** Archived quantile/distribution-take registrations (status unknown, E12) — the later agent checks the archive for an actual run; opening-quality learner (E11, failed: on-policy fill labels) — FPT labels are market-only path outcomes, not fill-selected.
- **Evidence against.** The oracle shows the *mean direction* at 1 s is the lever; a classifier's sign may equal the sign of the linear forecast most of the time. FPT's gain, if any, comes from calibration and the timeout class, i.e. fewer takes with equal or better taker markout.

### B. Observations and labels

Features: HB25's 25 (`x` in `_features`), `fv_x` (4), `rdf_vol, rdf_age, LAF, log D_bid(3), log D_ask(3), regime flag`. Label at origin `t0 = now + 5 ms`: `up` if `mid` first reaches `≥ mid(t0) + K` before `≤ mid(t0) − K` within T; `down` symmetric; else `timeout`. Market-only mid from a parent replay (visited states). Sampled every ≥50 ms; purge: no example whose label window overlaps the OOS boundary (purge 2T at fold edges).

### C. Fitting

Multinomial logistic, L2 λ ∈ {1, 10, 100} chosen by 3-fold purged CV inside `[0,1350)`; class weights none; features standardized by prefix mean/sd; coefficients embedded (3×34 numbers). Runtime: two dot products and a softmax per callback. Fit separately for gated samples (`FPT_GATED_ONLY=1`) vs all.

### D. Policy

Gated trigger replaced: take buy if `P(up) − P(down) > FPT_TH` and `P(up) > FPT_PMIN`; symmetric. Everything else as parent (`OPPQ`, cooldown, size). Calm trigger unchanged in the first batch. Example: `P = (.52, .18, .30)` → margin .34 > .25 → take; the parent's `t_pred` is .42 → no take. Failure: `P = (.40, .10, .50)` margin .30 → take, but timeout 50 %: the spread is paid for a non-move — `FPT_PMIN=.45` blocks it.

### E. Parameters

| Name | Meaning | Default | First-stage | Rationale | Mode |
| --- | --- | --- | --- | --- | --- |
| `K` | passage distance (ticks) | 2 | 2 | ≈ round-trip cost of a 200-lot flip at thin touch (spread 1 + impact ~1) | fixed |
| `T` | horizon (ms) | 2000 | 2000 | cascades are multi-second; 1 s would mostly time out at K=2 | fixed |
| `λ` | L2 | CV | {1,10,100} | — | offline |
| `FPT_TH` | margin threshold | .25 | .25, .35 | linear | fixed |
| `FPT_PMIN` | min directional probability | .45 | .45 | blocks timeout-dominated takes | fixed |
| `FPT_GATED_ONLY` | fit on gated samples | 1 | 1 | the trigger is gated-only | fixed |

### F. Variants

FPT-0 parent; FPT-1 margin .25; FPT-2 margin .35; FPT-3 linear-sign control: `sign(HB25+FV)` with threshold chosen so the take count matches FPT-1 (isolates calibration from feature content); FPT-C1 class-permuted coefficients (should lose). First batch 5 after the offline classification report (OOS log loss and directional accuracy vs sign of linear). Stop on |t| < 2.

### G. Feasibility

Offline fit minutes; runtime trivial. Falsification: if OOS directional accuracy on non-timeout samples equals the linear sign's accuracy within 1 pt, drop. Failure modes: fitted on ~400 s of gated prefix (small); R3-only coefficients lose the historical HB25 sample (refit failure prior, E08). Priority **5**; shares the gated channel with CRX/VSR — separate experiments.

---

## F6 — VSR: Regime-specific, visited-state refit of the gated take forecast

### A. Mechanism

- **ID** `VSR`. **Type** estimation change; uses the parent's existing `COEF2`/`VT_PRED2` hook so the refit affects **only** the gated take trigger. **Parent** C003.
- **Hypothesis.** A linear 1 s forecast fitted on gated-state samples from a parent replay (visited states, market-only features) has higher OOS correlation on gated samples than the fixed HB25, and using it as `pred2` in gated state only raises paired PnL ≥ 2 %; the unconditional refit failure (E08) was caused by diluting cascade dynamics with calm-state samples and/or by fitting on the no-user tape.
- **Not novel in tooling, novel in conditioning**: E08 refits were per-fold and unconditional. E12 #2 proposed visited-state fitting; this card makes it a concrete two-by-two: {calm, gated} × {no-user tape, visited states}.

### B–C. Observations and fitting

Features: HB25's `x` (25) + FV `fv_x` (4) + optional RDF/LAF (variant). Label §0.3. Four fits on `[0,1350)`: (gated | all) × (visited | no-user). Ridge λ ∈ {1, 10, 100} by purged CV; min 50 k gated samples (**unknown U-4**: gated prefix sample count; if < 50 k, λ = 100 and report). Report OOS correlation on `[1350,3600)` gated samples from a parent replay — this is a research read of train, permitted.

### D. Policy

`COEF2/INTERCEPT2` set to the gated-visited fit; `VT_PRED2=1` so `t_pred = pred2 (+ fv_signal if FV_MODE&1)` in gated state. Calm untouched. Variants: VSR-0 parent; VSR-1 gated-visited; VSR-2 gated-no-user (isolates visited-state effect); VSR-3 VSR-1 + RDF/LAF features; VSR-C1 coefficients fitted on calm samples used in gated (should be worse than VSR-1 if conditioning matters).

### E. Parameters

`λ` {1,10,100} offline; `VSR_FEATS` {base, base+rdf+laf}; sample weight equal; nothing online.

### F. Batch and stop

Offline report first; trading batch only if the gated OOS correlation of VSR-1 exceeds fixed HB25 by ≥ .02 absolute with block-bootstrap CI excluding 0. Then 4 runs. Stop on |t| < 2.

### G. Feasibility and priority

Needs a feature/label logger inside a parent replay (small tooling; also serves FPT and the signal screens — [03 §4](03_execution_handoff.md)). Failure: overfit; coefficient instability across folds. Priority **6**.

---

## F7 — XSP: Exhaustion-conditioned provider at vacated levels

### A. Mechanism and novelty

- **ID** `XSP`. **Type** overlay on C003's spread ≥ 2 improvement channel (`buy = min(a1−1, b1+MAX_IMPROVE, floor(fair − eb))`, ≈L571–605) and a small standalone for diagnosis. **Parent** C003.
- **Hypothesis.** Opening improvements at spread ≥ 2 are profitable only when the depletion that widened the spread is exhausted (no same-direction aggression and no further depletion for `T_E` ms, LAF below `L_E`); conditioning opening improvements on exhaustion while keeping closing improvements recovers the DD reduction of `CLOSE_ONLY_IMPROVE` without its PnL loss.
- **Inefficiency / who pays.** Inside-spread non-crossing IOC probes (+1.6/lot at 1 s, E07 observed on a small probe) and ordinary spread capture at 2+ tick spreads; the cost is the acceptance population (crossing LIMITs arriving at the vacated level: −2.44 at 1 s against stale quotes, E07). The hitter mix after an exhaustion wait is **unknown U-5** and decides the family.
- **Mechanism specific to this tape**: FIFO means the first new order at a vacated price is at the front; refills arrive ≥5 ms later in 90 % of cases (E07), so a 5 ms-latency order sent on the exhaustion callback is usually first. This is observable and fragile: it changes which market order gets filled next (our fill displaces a market refill's fill), which is exactly the kind of state change the strategy causes and the tape does not respond to.
- **Closest prior.** `CLOSE_ONLY_IMPROVE` (E09), conditional spread improvement forcing aggression (E08, loses), vacated-level guards (E09, lose: they remove stale quotes, the opposite action). Different: a *permission* condition for opening improvements, not forced aggression nor a guard.

### B. Observations and state

- Trigger: depletion on side s with new spread ≥ 2; episode `(t_dep, P_old, s)`.
- Exhaustion at callback `now`: `now − t_dep ≥ T_E`; no aggressive volume in direction of the depletion in `(t_dep, now]` beyond `Q_E` lots; no further depletion on s; `|LAF| ≤ L_E`; `rdf` on side s not open with age > `T_E` (i.e. this episode is the open one — fine) — simply: no continuation evidence.
- Permission flag `xsp_ok_s = 1` for `T_OK` ms after exhaustion, cleared on any new depletion on s.

### C. Learning

None. Diagnostic D-5 (zero-trade): hypothetical fresh quote at `P_old` placed at `t_dep + T_E + 5 ms` as front-of-queue: first hitter class (IOC probe vs crossing LIMIT vs sweep) and 1 s markout, by `T_E ∈ {30, 100, 300}`. The family trades only if the mixed markout is positive at some `T_E` with ≥ 200 events.

### D. Policy

- Overlay (`XSP_MODE=1`): at spread ≥ 2, an opening improvement (`buy > b1` with `I ≥ 0`, as in `CLOSE_ONLY_IMPROVE`) is allowed only if `xsp_ok_{ask}` (for a buy improvement the relevant vacated level is on the ask side? — no: a buy improvement rests at `b1+1`; the spread widened because the **bid** side was depleted (sellers hit bids) or the ask side stepped up. Use: permission requires exhaustion of the depletion that created the current spread, whichever side; `xsp_ok = xsp_ok_bid or xsp_ok_ask` restricted to the most recent depletion). Closing improvements unchanged. Size as parent (OHC split if combined).
- Standalone (`XSP_MODE=2`, diagnostic): quote `Q_X` lots at `P_old` on exhaustion, exit passive at `P_old ± 1` for `T_X`, then IOC; max open 50; no other trading.
- Example (success): bids 100 (300 lots) eaten → `b1 = 98`, `a1 = 101`, spread 3. 80 ms pass, no more selling, LAF .2 → `xsp_ok`. Parent's `fair − .75` gives `buy = 99` (improve 1); allowed → rest 100 at 99 (front). A 60-lot non-crossing IOC sell at 99 hits us: bought at 99 vs mid 99.5 → +.5 immediately; 1 s later mid 100 → +1 on 60 lots. Failure: a crossing LIMIT sell at 98 (acceptance of the lower price) arrives 20 ms after our rest, eats our 100 at 99 and continues; mid 97.5 at 1 s → −1.5 × 100 = −150.

### E. Parameters

| Name | Meaning | Units | Default | First-stage | Rationale | Mode |
| --- | --- | --- | --- | --- | --- | --- |
| `T_E` | exhaustion wait | ms | 100 | 30, 100, 300 (diagnostic only; trading uses the diagnostic's best single value) | log | fixed |
| `Q_E` | max same-direction aggression during wait | lots | 20 | 20 | dust tolerance | fixed |
| `L_E` | max \|LAF\| | ticks | .5 | .5 | below a tick of implied move | fixed |
| `T_OK` | permission hold | ms | 500 | 500 | one refill cycle | fixed |
| `Q_X, T_X` | standalone size, exit timeout | lots, ms | 25, 1000 | 25, 1000 | E10 packet | fixed |

### F. Variants

XSP-0 parent; XSP-P (`CLOSE_ONLY_IMPROVE=True`, the known tradeoff reference: 215608, DD 3494); XSP-1 overlay `T_E` = diagnostic best; XSP-C1 placebo: permission granted at `t_dep + T_E + 2 s` regardless of exhaustion; XSP-S standalone (diagnostic). Batch 4 after D-5. Stop on |t| < 2 vs XSP-0; a result between XSP-P and XSP-0 in PnL with DD like XSP-P is a tradeoff, not a pass.

### G. Feasibility and priority

Trivial state. Falsified by D-5. Failure: toxicity dominates; displacement of market refills changes later matching. Priority **7**.

---

## F8 — JMP: Rare discontinuities — alarm attribution and the breach bet

### A. Mechanism and honest framing

- **ID** `JMP`. **Type** (a) research classifier + insurance response through OHC; (b) speculative breach design with explicit arithmetic. **Parent** C003.
- **Observed (E06)**: hidden LIMIT inserts ≥20 ticks behind their side precede ≥15-tick same-direction jumps (30/30 on R3 train raw tape); live, a numeric ID gap is 1.5 % precise; ≥3-ID/30 ms bursts 23 % overall (53 % early, 7 % later); direction is not observable; gap-confirmed size-up lost 286 k; 100 ms gap pull +1.4 % with placebo recovering half.
- **Hypothesis (a)**: a classifier over live gap features (gap size, Δt since last trade, Δt since last visible insert, Δt since previous gap, burst count in 30 ms, spread, 5 s vol, touch sizes, time since mid change, session-relative base-rate estimate) can reach precision ≥ .5 at recall ≥ .3 for hidden-LIMIT vs non-trading-IOC attribution; **and** the hidden insert's side correlates with observable state (FV skew, depth asymmetry, 10 s drift) at ≥ 65 % accuracy. Both must hold for any directional use; the second is the one I expect to fail (hypothesized).
- **Hypothesis (b)**: no live-observable state has `P(|Δmid over next 1 s| ≥ 25 ticks | state) ≥ .4` with ≥400 lots reachable within 3 ticks on the move's side, which is roughly the condition for a 1 s band breach of 400 lots to be positive-EV (below). Expected conclusion: infeasible.

### B. Observations

- ID bookkeeping: `hwm` of visible market IDs and taker IDs; a gap `g = new_id − hwm − 1 > 0` at the first callback where `new_id` is seen. Each gap event yields a feature row. Labels (research only, raw tape): hidden LIMIT vs non-trading IOC vs cancel-of-hidden. Cancel rows do not consume IDs (E01) — verify (**unknown U-6**).
- Direction correlates: sign of `fv_signal`, `D_bid(5) − D_ask(5)` normalized, 10 s mid change, last 3 depletion sides.

### C. Fitting

Logistic / small tree on `[0,1350)` with labels from raw tape; report precision-recall on `[1350,3600)` by session third (the 53 %→7 % shift means a single threshold will not hold; include the online base-rate estimate as a feature). Directional test: accuracy of each correlate on the hidden-LIMIT subset.

### D. Policy

- Response (a-insurance): if precision ≥ .5 at the operating point: `OHC_ALARM=1` (remove O-orders for 500 ms) and, in gated state, raise `S_in`/threshold by `JMP_TH_INC=.25` for 500 ms. Control: delayed placebo 2 s. Expected value sketch: per true alarm, avoided adverse opening ≈ 100 lots × ~15 ticks × P(wrong side .5) ≈ 750; per alarm cost ≈ displaced baseline + missed closing ≈ 50–150; at precision .23 the EV/alarm ≈ .23·750 − 100 ≈ +70, at ~10 true alarms/hour ≈ +700/h ≈ .2 % — below the floor even if everything works (illustrative arithmetic, not a measurement). So insurance is only worth a run if precision ≥ .5 **and** the response is restricted to the opening half.
- Response (a-directional): only if the direction test passes: in gated state treat the alarm as `S += JMP_DIR_W·dir` (CRX) — reserved.
- (b) Breach bet arithmetic: extra exposure `q` beyond the band for duration `τ` with signal precision `p`, expected favorable move `Δ` on true events, entry+exit cost `c_in + c_out` (≈ 2 levels each way at thin touch ≈ 4 ticks for 400 lots), adverse move `a` on false events:
  `EV = p·q·(Δ − c_in − c_out) − (1 − p)·q·(a + c_in + c_out) − 10000·τ − displaced baseline`.
  With `q = 400, τ = 1 s, c = 4, a = 3`: `EV > 0 ⇔ p·(Δ − 4) − (1−p)·7 > 25`. At `p = .5`: `Δ > 61` ticks. At `p = .9`: `Δ > 33`. Threshold-30 episodes occur ~10/hour (E05). Hence the bet needs ≥ 90 % precision on ≥30-tick moves at onset with 400 reachable lots — no live observable in CONTEXT approaches this (E06). **Conclusion: infeasible; do not trade.** The only admissible follow-up is the offline conditional-distribution table (D-7) that would overturn this if some state shows `Δ`'s conditional median ≥ 30 at `p ≥ .9`.

### E. Parameters

| Name | Meaning | Default | First-stage | Mode |
| --- | --- | --- | --- | --- |
| `JMP_BURST_N`, `JMP_BURST_W` | burst definition | 3, 30 ms | fixed (E06) | fixed |
| classifier threshold | operating point | precision ≥ .5 | reported, not tuned on the fly | offline |
| `JMP_HOLD` | response hold | 500 ms | 500 | fixed |
| `JMP_TH_INC` | gated threshold increase during alarm | .25 | .25 | fixed |

### F. Variants

JMP-D (offline classifier + direction report; no trading); JMP-1 insurance via OHC alarm (only if precision ≥ .5); JMP-C1 2 s-delayed placebo; JMP-C2 random alarms at the same rate. Breach: no trading variant unless D-7 overturns the conclusion; then a separate preregistered design with a penalty budget.

### G. Feasibility and priority

Offline work; small. Priority **8** (diagnostic value: it closes the question with numbers). Main risk: spending effort on a directionless alarm whose best-case value is below the floor.

---

## Cross-family notes

- RDF, ARD, FPT, VSR and CRX all touch the **gated take decision**. They are alternatives for that channel; combinations are separate matched experiments after single-family results, never stacked by default.
- OHC and XSP touch the **calm passive channel**; they can be combined with any gated-channel family, but the combination is also its own experiment.
- All flow-type families (RDF, ARD, CRX, FPT) carry a sign-flip control because OFI-type actions showed ambiguous sign at the account level (E08).
- No family changes `MAX_POS`, `ORDER_SIZE`, `TAKE_MAX`, the regime gate or the FV channel. Those stay fixed so that paired differences isolate the mechanism.
