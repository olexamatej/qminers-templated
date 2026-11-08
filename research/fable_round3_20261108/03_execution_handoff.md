# 03 — Execution handoff: first experiments, integrated design, dependencies, stop rules, unknowns

Design-only. Author: Fable (`anthropic/claude-fable-5-1`), 2026-11-08. The later agent executes under the current repository protocol (E02, E13): Round 3 locked train, five expanding folds (initial fraction .375), prefix-only fitting on `[0,1350 s)`, matched parent C003 (`f8857abc…`; reproduce `217012`, folds `27010/41347/71905/29355/47395`, penalty 350 with current tooling before anything else), exact disabled parity, paired block t ≥ 2, 2 % gain floor unless preregistered otherwise, penalty/DD budgets, concentration review. Nothing here authorizes opening validation/test, replaying R1/R2, promotion or submission. Record attribution exactly as detected by the runner.

---

## 1. Ranked family table

| Rank | Family | Novelty vs our work | Target opportunity | Overlap with C003 | Complexity | Evidence weakness | Risk | Decisive first test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | RDF | new observable (refilled volume, unrefilled age) | cascade continuation / early reversal, repeated | partial (`tsl`, FV) | low | no incremental measurement yet | collinearity → null | `signal_lab` gated incremental corr; RDF-2 vs RDF-0 paired |
| 2 | CRX | new action mapping + LAF | whipsaw/late-exit cost in gated state | replaces the gated rule | medium | controller/signal confound | whipsaw, lost holds | CRX-1 vs CRX-3 vs CRX-0 |
| 3 | OHC | two-order opening-half control | worst-loss mechanism; repeated passive flips | high on closing half | low | relatives were −.65 % / +1.1 % | small effect | OHC-1 vs OHC-0 with OHC-P parity |
| 4 | ARD | satisfaction class + residual reveal | persistence vs exhaustion | partial (mid-move) | low–medium | residual frequency unknown (U-3) | rarity | U-3 count, then screen |
| 5 | FPT | payoff-aligned target | gated trigger calibration | high | medium | oracle says mean direction is the lever | no gain over linear sign | OOS accuracy vs linear sign |
| 6 | VSR | conditional, visited-state refit | gated forecast quality | high | low | refit failure prior | overfit | gated OOS corr vs fixed HB25 |
| 7 | XSP | exhaustion permission for opening improvements | wide-spread captures | medium | low | hitter mix unknown (U-5) | toxic fills | D-5 markout by hitter class |
| 8 | JMP | live gap attribution + breach arithmetic | rare repricings | n/a | medium offline | 1.5 % base rate, no direction | insurance ≈ placebo | JMP-D precision/direction report |

---

## 2. The three highest-value first experiments

All three use parent C003 at the frozen SHA; register with `experiment.py idea … --claim … --mechanism … --control …` then `try` with the configuration lists below; commit with `tools/commit_paths.py`. Maximum first-batch runs across the three: **19** (6 + 7 + 6), plus the zero-cost diagnostics.

### X1 — RDF in the gated take forecast

- **Parent.** C003 exact. **Change.** Gated branch only: `t_pred += RDF_W_TAKE·rdf` after the FV addition ([01 §F1.D](01_strategy_designs.md)). No other behavior differs.
- **Prerequisite (zero trading).** (i) U-1 profile (refill latency, `R/E`) from a parent replay or the no-user tape over `[0,1350)`; (ii) `signal_lab` with a new causal feature adapter for `rdf_vol`, `rdf_age` on base HB25+FV, reported on all samples and on gated samples (gated mask from a parent replay — small adapter, see §4). Proceed only if the gated incremental OOS correlation ≥ 2 SE > 0 and the post-5 ms cost screen is non-negative.
- **Fixed configuration list.** RDF-0 (off), RDF-1 (`.25`, age 0), RDF-2 (`.25`, age `.25`), RDF-3 (`.5`, age `.25`), RDF-C1 (`−.25`, age `.25`), RDF-C2 (RDF-2 with `rdf` delayed 2 s). Everything else frozen: `RDF_W=500 ms, RDF_SCALE=500, RDF_T0=20 ms, RDF_T1=500 ms, DEP_MIN_Q=20, RDF_CANCEL_DEP=0, RDF_OWN_FILLS=0, RDF_W_FAIR=0`.
- **Controls.** RDF-0 must reproduce the parent (economics and trace). RDF-C1 must lose. RDF-C2 must not match RDF-2.
- **Outputs.** Paired block t and gain for RDF-1/2/3 vs RDF-0; `explain RDF-2 --baseline RDF-0` for gated take counts, taker markout at 1 s/2 s, inventory time at ±100, first divergence; concentration (largest paired minute share, gain ex-best-fold); penalty and worst-fold DD.
- **Pass.** RDF-2 (or RDF-1) t ≥ 2, gain ≥ 2 %, penalty ≤ 850, DD ≤ 1.25× parent, concentration < 50 %, RDF-C1 negative, RDF-C2 < half of RDF-2's gain.
- **Stop.** If RDF-2 and RDF-1 both |t| < 2 → close the family; **do not** sweep windows or scales. If RDF-3 > RDF-2 with t ≥ 2, record it but do not extend the weight grid; RDF-F (prefix-fitted weight) is the one allowed follow-up because it changes the fitting mechanism, not the grid.

### X2 — CRX as the gated-rule replacement

- **Parent.** C003 exact. **Change.** When gated, the `t_pred > th` take rule is replaced by the hysteresis controller with `S = LAF + .5·rdf + .25·dm` and the exhaustion flatten ([01 §F2](01_strategy_designs.md)). Calm state, passive channel, regime gate, FV untouched.
- **Prerequisite.** RDF code (X1 can run in parallel; X2 does not need X1's result). D-2 diagnostic (zero trading): per gated episode in `[0,1350)`, count the parent's flips and compute the conditional reversal rate within 500 ms after `S` crosses zero; if the parent averages < 1.5 flips per episode and reversals do not follow `S` sign changes more often than chance, lower expectations but still run CRX-3 (controller alone) because the whipsaw count may be concentrated in the costly episodes.
- **Fixed configuration list.** CRX-0 (off), CRX-1 (replace, flatten), CRX-2 (replace, `CRX_HOLD=1`), CRX-3 (controller with `S = t_pred`, `S_in=.5, S_out=.1`), CRX-4 (CRX-1 with `S_in=1.5`), CRX-C1 (CRX-1 with sign-flipped LAF and rdf), CRX-S (standalone diagnostic, not scored for promotion). Frozen: `K=3, D_MIN=50, W=300 ms, S_in=1.0, S_out=.25, N_CONF=2, T_CONF=10 ms, T_MAX=3 s, ρ_exh=.8, COOL=50 ms, SLIP=0, MIN_Q=10`.
- **Controls.** CRX-0 parity; CRX-C1 must lose; CRX-3 isolates the controller.
- **Outputs.** Paired t and gain for CRX-1/2/3/4; `explain` gated-window attribution for CRX-1 vs CRX-0 and CRX-S (PnL inside the same gated windows); flips per episode, flatten count, inventory at ±100 time (must not fall as an objective), penalty, DD, concentration.
- **Pass.** CRX-1 (or CRX-2) t ≥ 2, gain ≥ 2 %, penalty ≤ 850, DD ≤ 1.25×, concentration < 50 %, CRX-C1 negative. Partial pass: CRX-3 passes and CRX-1 ≈ CRX-3 → adopt the controller, drop the new signal (record as such).
- **Stop.** CRX-1 and CRX-3 both |t| < 2 → close. No sweeps of `S_in/S_out/T_MAX/ρ_exh`. A later attempt must change the mechanism (e.g. FPT margin as `S`, or R-14 onset feeding entry) with a new preregistered claim.

### X3 — OHC opening-half control in calm

- **Parent.** C003 exact. **Change.** Reducing-side (and `I=0`) passive quotes split into a closing order and an opening order at the same price; the opening order is removed when `s_O·(pred + fv_signal) < −.3` and re-sent after 100 ms when the condition clears ([01 §F3](01_strategy_designs.md)).
- **Prerequisite (zero trading).** R-25 opening-lot tagging on a parent replay: 1 s/5 s markout of opening lots vs closing lots by `pred+fv` bucket and by `D_{−s}(3)` quartile. Proceed if opening-lot markout in the `adv_O` bucket is negative with ≥ 200 fills.
- **Fixed configuration list.** OHC-0 (off), OHC-P (split, never remove — parity), OHC-1 (mode 1, `.3`), OHC-2 (mode 2, `.3`), OHC-3 (mode 1, `.3` + runway q75), OHC-C1 (mode 1, sign-flipped condition). Frozen: `OHC_REARM=100 ms, OHC_TOPUP_MIN=20, OHC_K=3, OHC_ALARM=0`.
- **Controls.** OHC-0 parity; **OHC-P must reproduce the parent's economics** — if it does not, stop and understand equal-ready ordering or `MAX_ORDERS` effects before reading OHC-1; OHC-C1 must lose.
- **Outputs.** Paired t/gain; opening vs closing fill lots and markouts; DD; |I| ≥ 100 time (report, not objective); concentration; number of O cancels/resends (churn).
- **Pass.** OHC-1 or OHC-3 t ≥ 2 and gain ≥ 2 %; a DD reduction with PnL loss is a tradeoff and is recorded as such (as `CLOSE_ONLY_IMPROVE` was), not a pass.
- **Stop.** Both |t| < 2 → close; reserved follow-ups are the alarm condition (only after JMP-D) and the learned adverse-selection model (only if the R-25 diagnostic shows a strong but threshold-unstable effect).

---

## 3. Recommended integrated design (design recommendation, not evidence)

**Why this is a recommendation and not a result.** The three mechanisms act in different states (RDF and CRX in gated, OHC in calm) and different channels (take forecast, take rule, passive order structure), so they are the least likely to cancel; but they share inventory and the gated/calm handoff, and no combination has been measured. The combination must be run as its own matched experiment after single-family results, with the interaction term reported.

**C003-RDF-CRX-OHC (provisional full configuration).** All parent parameters as C003 at `f8857abc…` (`MAX_POS=100, ORDER_SIZE=200, TAKE_MAX=200, MAX_ORDERS=5, FV_MODE=3, FV_WEIGHT=.5, FV_FILTER=1, VG_TH=1.5, VG_WIN_US=5e6, VT_TH=.5, VT_COOL_US=5e4, TAKE_TH=.85, CAL_MODE=1, PULL_TH=.6, EDGE=.15/.75, EDGE_INC=.2, EDGE_RED=.1, ENTRY_U=−.2, CLOSE_ONLY_IMPROVE=0, OVERSUB=1, TAKE_OVERSUB=1`), plus:

```
# gated take forecast term (X1)
RDF_W=500ms  RDF_SCALE=500  RDF_T0=20ms  RDF_T1=500ms  RDF_AGE_W=.25
DEP_MIN_Q=20  RDF_CANCEL_DEP=0  RDF_OWN_FILLS=0  RDF_W_TAKE=.25  RDF_W_FAIR=0
# gated rule replacement (X2); if CRX_MODE=1, RDF_W_TAKE is unused (rdf enters S)
CRX_MODE=1  CRX_K=3  D_MIN=50  CRX_W=300ms  w_laf=1  w_rdf=.5  w_dm=.25
S_in=1.0  S_out=.25  N_CONF=2  T_CONF=10ms  T_MAX=3s  rho_exh=.8  CRX_HOLD=0
CRX_COOL=50ms  CRX_SLIP=0  CRX_MIN_Q=10
# calm passive opening-half control (X3)
OHC_MODE=1  OHC_TH=.3  OHC_RUN=0  OHC_REARM=100ms  OHC_TOPUP_MIN=20  OHC_ALARM=0
```

Decision rule for assembling it: include a component only if its single-family experiment passed; run the combination with the 2×2 (or 2×2×2) design and report each interaction. If CRX passes and RDF passes separately, the combined run uses `CRX_MODE=1` with `rdf` inside `S` (not both channels).

**Simpler fallback.** C003 + RDF only (`RDF_W_TAKE=.25, RDF_AGE_W=.25`), which touches one line of the gated branch and has an exact disabled control. If that fails, C003 + OHC-1 is the next simplest.

---

## 4. Dependency graph (ordered; speculative infrastructure is not a prerequisite)

**Tier 0 — tooling that already exists (verify compatibility, do not rebuild):** native simulator identity check; `experiment.py idea/try/focus/explain`; `tools/signal_lab.py`; `tools/commit_paths.py`; parent reproduction (`217012`, folds, 350).

**Tier 1 — small adapters (hours, needed by several families):**
- T1.a `signal_lab` causal feature adapters for `rdf_vol, rdf_age, LAF, log D_s(3), u_s, res_net` (pure functions of snapshot/trades history).
- T1.b **Visited-state logger** (R-23): a parent replay writing per-callback features + regime flag + inventory + matured labels. Needed for the gated-sample mask (X1 prerequisite), R-25 tagging (X3 prerequisite), FPT/VSR fits. If `signal_lab` can accept an external mask, T1.b can be a thin logger of `(timestamp, gated, inventory)` only.
- T1.c Action-trace hash (R-24) — optional but cheap; prevents inert runs.

**Tier 2 — cheap signal questions (zero trading):**
- D-1 refill latency / ratio profile (U-1) → RDF `T0`, hazard justification, CRX `ρ_exh`.
- D-2 parent flips per gated episode; reversal rate after `S` sign change → CRX expectations.
- D-3 U-3 residual frequency; satisfied-share distributions → ARD go/no-go.
- D-4 R-25 opening-lot markouts by condition → OHC go/no-go.
- D-5 hitter-class markout of hypothetical fresh quotes at vacated levels by `T_E` → XSP go/no-go.
- D-6 FPT/VSR offline fits and OOS reports.
- D-7 JMP-D classifier precision/recall, directional correlates, breach conditional table.

**Tier 3 — trading questions (paired runs):** X1, X2, X3 (independent of each other; can run in parallel sessions respecting the shared checkout rule); then ARD-1/2, FPT-1/2/3, VSR-1/2/3, XSP-1 each gated by its Tier-2 result; then combinations (§3).

**Not prerequisites:** checkpoint-fork tooling for marginal IOC value (E12 #1), the full event scorecard, any HMM/Hawkes library, hidden-engine access. They are not needed by any first-batch run.

---

## 5. "Do not repeat unchanged" list and what would justify revisiting

| Rejected direction (evidence) | Revisit only if |
| --- | --- |
| Large-IOC / sweep follow overlays, ≥600-lot follow, 5 s-late follow (E07) | a conditioning variable (satisfaction class, residual reveal) shows the followed subset has markout > parent's own flow-side fills at 2 s **and** the action is a change to the existing take, not a new stream |
| Gap-confirmed size-up / breach on alarms (E06) | JMP-D precision ≥ .9 on ≥30-tick onsets with reachable 400 lots (D-7) |
| 100 ms gap pull and other directionless guards (E06, E09) | precision ≥ .5 and a response restricted to the opening half that beats the delayed placebo |
| Unconditional HB25 refit, per-fold (E08) | gated-only visited-state fit beats fixed HB25 on gated OOS by ≥ .02 (VSR D-6) |
| Global wall/ladder filtering of HB25 (E08) | never; the FV-channel filtering already exists |
| Calm inventory skew, caps 60–90, release after 1 s, spread lock (E09) | never as blanket rules; only as a measured outcome of an exhaustion flatten (CRX-1 vs CRX-2) |
| Unconditional IOC slip +1/+2 (E09) | shortfall-conditional only (R-20) |
| Queue-aware step-backs/removal (E08) | never; deep-queue closing fills are valuable |
| Forcing 1–2 ticks more aggression at wide spreads (E08) | never; XSP is a permission, not a force |
| Stale-value packet with a fixed reserve (E10) | never with a reserve; only as an opening-half permission input if D-4 shows age-conditioned opening fills differ |
| Affine HMM calibration (E12), generic confidence gates, fill-selected online regression (E11) | a market-path (not fill-selected) label and a timeout class (FPT) — already a distinct design |
| Regime threshold/cooldown grids (E08) | never as grids; one event-based onset config (R-14) and one exhaustion exit config (R-15) after CRX |
| Any widening of a grid after \|t\| < 2 | never; new mechanism + new preregistered claim only |

---

## 6. Unknowns register

Each entry: assumption used in the designs → exact measurement that resolves it → which decisions change.

| ID | Unknown | Declared assumption | Measurement | Affects |
| --- | --- | --- | --- | --- |
| U-1 | Refill latency distribution and `R/E` ratio after trade-depletions, calm vs gated | unimodal with median 50–150 ms; `R/E` ≈ 1 in calm, < .5 in cascades | D-1 histogram over `[0,1350)` | RDF `T0`, hazard version, CRX `ρ_exh` |
| U-2 | Degree of collinearity between `rdf` and `last_dir/(1+tsl)`, FV offsets | partial (ρ ≈ .3–.6) | `signal_lab` incremental correlation table | RDF go/no-go |
| U-3 | Frequency of visible crossing-LIMIT residuals (taker ID resting in same callback) | ≥ 1/min | count on `[0,1350)` from the tape toolbox | ARD residual term kept or dropped |
| U-4 | Gated-state sample count in `[0,1350)` at ≥ 50 ms spacing | ≈ 8–10 k samples (≈ 400 s gated) | logger count | VSR/FPT λ and feasibility |
| U-5 | Hitter mix (probe vs acceptance vs sweep) and markout for fresh front-of-queue quotes at vacated levels by `T_E` | unknown; E07's stale-quote toxicity is a different population | D-5 | XSP go/no-go |
| U-6 | Whether cancel rows consume numeric IDs; ID monotonicity under ties | cancels do not consume IDs (E01) | tape check | JMP gap features; fresh-order test fallback |
| U-7 | Frequency of equal-timestamp row batches and multi-cancel ties | rare | count ties in `[0,1350)` | R-9 feature; equal-ready ordering assumptions in OHC-P |
| U-8 | `modify_order` parity between Python reference and native backend; equal-ready ordering of two sends in one batch | identical | targeted parity test with the existing parity tooling | R-18, OHC-P |
| U-9 | Parent flips per gated episode and whipsaw cost | 1.5–3 flips per episode; cost ≈ 200–400 ticks·lots per extra flip | D-2 from `explain` on the parent | CRX expectations and `S_in` |
| U-10 | Opening-lot markout under `adv_O` conditions | negative at 1 s when `s_O·(pred+fv) < −.3` | D-4 (R-25) | OHC go/no-go and `OHC_TH` |
| U-11 | Live gap-attribution precision ceiling and any directional correlate of hidden inserts | precision < .5; no directional correlate ≥ 65 % | D-7 | JMP responses (all off by default) |
| U-12 | Conditional distribution `P(|Δmid_1s| ≥ 25 \| state)` and reachable lots at onset | < .4 everywhere; breach infeasible | D-7 table | breach design stays closed |
| U-13 | Gated time share and regime flag parity between C003 replay and the logger | ≈ 30 % as joint6 (E03) | logger | all gated-sample screens |

---

## 7. Checks the later agent performs before reading any result

1. Native backend identity assertion and parent reproduction with current tooling (E13).
2. Disabled control reproduces the parent (economics; trace if available); parity controls (OHC-P, CRX-0) reproduce the parent.
3. Sign-flip control loses; delayed placebo does not reproduce the gain.
4. Paired t ≥ 2 and gain ≥ 2 %; penalty ≤ parent + 500; worst-fold sampled DD ≤ 1.25× parent; largest paired minute < 50 % of gain; gain ex-best-fold > 0.
5. `explain` shows the mechanism acting where claimed (gated takes for RDF/CRX, calm opening lots for OHC), not through an unrelated divergence.
6. Attribution line recorded as detected; runtime.json updated; catalog refreshed by `try`; commit via `tools/commit_paths.py` within 30 minutes of each result, failures included.
