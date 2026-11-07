# r1-20261107-135000z-hybrid-mm — Hybrid maker: queue-aware quoting plus a 1 s flow/imbalance forecast

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T142403953122Z-d32531a7d8ae](../runs/20261107T142403953122Z-d32531a7d8ae/outcome.json) | r1-20261107-135000z-hybrid-mm-HB1 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / train | Dokončeno | 336372 | 773 | 50 |
| [20261107T142403963157Z-c74d48c7e1f4](../runs/20261107T142403963157Z-c74d48c7e1f4/outcome.json) | r1-20261107-135000z-hybrid-mm-QMM | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / train | Dokončeno | 274691 | 832 | 50 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-135000z-hybrid-mm / Round 1 |
| Member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` |
| Branch | `experimne` (user-created worktree branch; acts as this experiment's branch) |
| Created / updated | 2026-11-07 13:50 UTC / 2026-11-07 14:15 UTC |
| Parent and sources | [queue-mm](../r1-20261107-130600z-queue-mm/README.md) `strategy.py` (SHA-256 `ecc3087c…`), the best measured Round 1 train maker (274 691). Related: [inventory-mm-audit](../r1-20261107-123100z-inventory-mm-audit/README.md) (C001, 245 851), [alpha-mm-combos](../r1-20261107-125300z-alpha-mm-combos/README.md) (ridge pull A2 +1 %, skew/ladder/taker-exit failed), [modify-shrink-pull](../r1-20261107-131000z-modify-shrink-pull/README.md), wiki `analyses/arena-queue-market-maker.md`. |
| Baseline | queue_mm with identical code path: `strategy.py` with every overlay off reproduces queue_mm exactly (train 274 691, penalty 50). |
| Experimental / promoted code | [strategy.py](strategy.py) / none yet |

## 1. Hypothesis

Written before any overlay was measured.

**If the queue_mm maker additionally uses a causal 1 s mid forecast built from queue imbalance and signed aggressive flow to (a) take liquidity toward the forecast when |pred| exceeds a threshold and (b) withdraw the quote the forecast says is about to be picked off, then on the last 40 min of Round 1 train (out of sample for the forecast fit) PnL rises by at least 5 % over the identical maker with overlays off, with penalty below 0.5 % of PnL and the same ±100 band, because the forecast's conditional move at |pred| > 0.6 (~0.72 tick) exceeds the 0.5-tick taker cost and the maker's toxic fills are concentrated where the forecast is against the fill.**

- Target / horizon: market-only mid at t + 5 ms + 1 s minus mid at t + 5 ms (t = callback time; +5 ms = order landing).
- Change vs parent: overlays only (`TAKE_TH`, `PULL_TH`, `FAIR_K`, `TAKE_CANCEL`); maker core untouched.
- Success criterion: window `c` = train `[4800 s, 7200 s)` cold start, PnL ≥ 1.05 × baseline (97 453), penalty < 0.5 % of PnL; the full-train run must not be worse than baseline. Otherwise the hypothesis is rejected.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), train only. Validation is opened only for frozen finalists under the team budget (12 configs); test is not touched by this experiment.
- Protocol: forecast fitted by least squares on train events with t < 4740 s (60 s purge before window `c`). Overlay thresholds swept on window `c` and on `ab` = `[0, 4800 s)`; `c` thus becomes selection-contaminated, so the frozen finalist must still pass validation.

## 2. What works and how

Proposed, not yet verified:

- Inputs → features → forecast → orders: market-only L1/L2 queues, signed aggressive volume over 100 ms / 1 s / 10 s (`tanh`-scaled), mid change over 1 s / 10 s / 60 s → linear forecast (coefficients in [research/coef_fit0-4740s.json](research/coef_fit0-4740s.json), intercept dropped) → overlays above on top of queue_mm quoting.
- Causality: features use only snapshots/trades already delivered; coefficients fitted on earlier train only.
- Execution and risk: takes are IOC at the touch, sized so that inventory + same-side resting/pending + take ≤ 100; existing queue_mm unwind IOC and fill guard retained.

Measured microstructure facts (train, no-trade observer, [research/observe.py](research/observe.py)): spread 1 tick 93 % of time; aggressive volume ~1 125 lots/s in ~7.9 trade events/s (median 60 lots); median touch queue ~900 lots / 16 orders; ~2.6 mid changes/s, almost all half-tick. queue_mm fills: edge vs pre-fill mid 0.556/lot, 1 s markout 0.219/lot; fills with imbalance in our favour earn ~0.5/lot, against us 0.02–0.1/lot (all buckets positive at 5 s).

## 3. Results

### Pre-validation freeze (written 14:28 UTC, before any validation run of this experiment)

- Frozen candidate **HB1** = [hybrid_mm_hb1.py](hybrid_mm_hb1.py) (standalone, params `{}`; class defaults: v2 25-feature forecast fitted on train `[0, 4740 s)`, `FAIR_K=0.45`, `EDGE=0.15`, `EDGE2=0.5`, `EDGE_INC=0.2`, `EDGE_RED=0.1`, queue_mm tilt and `OVERSUB` on, takes/pulls off). Candidate `r1-20261107-135000z-hybrid-mm-HB1`.
- Baseline: queue_mm `experiments/r1-20261107-130600z-queue-mm/strategy.py` as candidate `…-QMM` (same config already measured on validation by queue-mm outside the runner: 91 022; repeating it adds no new unique configuration).
- Budget: this experiment opens **one** new unique validation configuration (HB1). Team count before this: ~9 of 12 (runner: C001, A2, C004, T20, T17; queue-mm: 4 outside the runner).
- Selection rule: promote HB1 if validation PnL > queue_mm validation PnL on the identical runner path, penalty < 0.5 % of PnL, and sampled drawdown ≤ D_max = 2 000. Otherwise archive. No parameter change after reading validation.
- Test: the team's one-shot test was already opened for frozen C001 (`20261107T134208326360Z-143ed56ad966`); this experiment does not run on test.


### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
| 14:05 / harness / — | LufyCZ / claude-opus-5-5 / xhigh | Parity: overlays off vs queue_mm on full train | Identical: 274 691, penalty 50, volume 1 300 763 |
