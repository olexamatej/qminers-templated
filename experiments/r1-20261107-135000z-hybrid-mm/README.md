# r1-20261107-135000z-hybrid-mm — Hybrid maker: queue-aware quoting plus a 1 s flow/imbalance forecast

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T142403953122Z-d32531a7d8ae](../runs/20261107T142403953122Z-d32531a7d8ae/outcome.json) | r1-20261107-135000z-hybrid-mm-HB1 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / train | Dokončeno | 336372 | 773 | 50 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2803.1 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T142403963157Z-c74d48c7e1f4](../runs/20261107T142403963157Z-c74d48c7e1f4/outcome.json) | r1-20261107-135000z-hybrid-mm-QMM | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / train | Dokončeno | 274691 | 832 | 50 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2289.09 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T142514032633Z-9c5402b9a684](../runs/20261107T142514032633Z-9c5402b9a684/outcome.json) | r1-20261107-135000z-hybrid-mm-HB1 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / validation | Dokončeno | 114846 | 567 | 50 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2871.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T142514038653Z-b909db7a5140](../runs/20261107T142514038653Z-b909db7a5140/outcome.json) | r1-20261107-135000z-hybrid-mm-QMM | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / validation | Dokončeno | 91022.2 | 597 | 208.77 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2275.56 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-135000z-hybrid-mm / Round 1 |
| Member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` |
| Branch | `experimne` (user-created worktree branch; acts as this experiment's branch) |
| Created / updated | 2026-11-07 13:50 UTC / 2026-11-07 14:35 UTC |
| Parent and sources | [queue-mm](../r1-20261107-130600z-queue-mm/README.md) `strategy.py` (SHA-256 `ecc3087c…`), the best measured Round 1 train maker (274 691). Related: [inventory-mm-audit](../r1-20261107-123100z-inventory-mm-audit/README.md) (C001, 245 851), [alpha-mm-combos](../r1-20261107-125300z-alpha-mm-combos/README.md) (ridge pull A2 +1 %, skew/ladder/taker-exit failed), [modify-shrink-pull](../r1-20261107-131000z-modify-shrink-pull/README.md), wiki `analyses/arena-queue-market-maker.md`. |
| Baseline | queue_mm with identical code path: `strategy.py` with every overlay off reproduces queue_mm exactly (train 274 691, penalty 50). |
| Experimental / promoted code | [strategy.py](strategy.py) (research, all flags, queue_mm-parity defaults) and [hybrid_mm_hb1.py](hybrid_mm_hb1.py) (frozen HB1) / [`strategies/hybrid_market_maker.py`](../../strategies/hybrid_market_maker.py), byte-identical to HB1, SHA-256 `02e34839cabde43c5d5984b17df5c84852a47a79201d1c01a8bf8018313d951e` |

## 1. Hypothesis

Written before any overlay was measured.

**If the queue_mm maker additionally uses a causal 1 s mid forecast built from queue imbalance and signed aggressive flow to (a) take liquidity toward the forecast when |pred| exceeds a threshold and (b) withdraw the quote the forecast says is about to be picked off, then on the last 40 min of Round 1 train (out of sample for the forecast fit) PnL rises by at least 5 % over the identical maker with overlays off, with penalty below 0.5 % of PnL and the same ±100 band, because the forecast's conditional move at |pred| > 0.6 (~0.72 tick) exceeds the 0.5-tick taker cost and the maker's toxic fills are concentrated where the forecast is against the fill.**

- Target / horizon: market-only mid at t + 5 ms + 1 s minus mid at t + 5 ms (t = callback time; +5 ms = order landing).
- Change vs parent: overlays only (`TAKE_TH`, `PULL_TH`, `FAIR_K`, `TAKE_CANCEL`); maker core untouched.
- Success criterion: window `c` = train `[4800 s, 7200 s)` cold start, PnL ≥ 1.05 × baseline (97 453), penalty < 0.5 % of PnL; the full-train run must not be worse than baseline. Otherwise the hypothesis is rejected.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), train only. Validation is opened only for frozen finalists under the team budget (12 configs); test is not touched by this experiment.
- Protocol: forecast fitted by least squares on train events with t < 4740 s (60 s purge before window `c`). Overlay thresholds swept on window `c` and on `ab` = `[0, 4800 s)`; `c` thus becomes selection-contaminated, so the frozen finalist must still pass validation.

## 2. What works and how

Proposed before measurement (kept for the record):

- Inputs → features → forecast → orders: market-only L1/L2 queues, signed aggressive volume over 100 ms / 1 s / 10 s (`tanh`-scaled), mid change over 1 s / 10 s / 60 s → linear forecast (coefficients in [research/coef_fit0-4740s.json](research/coef_fit0-4740s.json), intercept dropped) → overlays above on top of queue_mm quoting.
- Causality: features use only snapshots/trades already delivered; coefficients fitted on earlier train only.
- Execution and risk: takes are IOC at the touch, sized so that inventory + same-side resting/pending + take ≤ 100; existing queue_mm unwind IOC and fill guard retained.

Verified after measurement:

- **What carries the gain is the forecast-shifted fair value, not taking or pulling.** `fair = mid + queue_mm imbalance tilt + FAIR_K * pred`. The quote rule is unchanged (`buy = min(ask-1, bid+1, floor(fair - edge))`), so a forecast against a side moves that quote one tick behind the touch. The quote is not cancelled outright. It joins the next level's queue early, before that level becomes the touch. Plain pulls (cancel the threatened side) lost 1–19 % (`PULL_TH` 0.3–0.8), matching the earlier A2/S0 findings. IOC takes lost at low thresholds and added at most ~2 % at high ones, and nothing once the stronger forecast drove quoting. Marketable-LIMIT takes behaved the same as IOC.
- **Forecast quality matters, horizon ~1 s.** v1 (11 features, R² 0.12 OOS) gave +13 % on `c`/`ab`. v2 (25 features, R² 0.159 OOS) gave +20 %/+22 %. The decisive addition is order-count imbalance at the touch (`ni`, coefficient 0.54), with flow at 100/300 ms and the last-move direction decayed by time since it happened. Horizons 100–500 ms have higher R² but trade worse; 2 s and 5 s, alone or blended, are not better. Boosted trees (R² 0.138) were below the linear model; OFI and further nonlinear terms add ≤ 0.003 R².
- **Asymmetric edge by inventory direction:** stricter on the side that grows |inventory| (0.2), looser on the side that shrinks it (0.1). This adds 0–2 %, consistent with fill markouts (shrinking side 0.27/lot, growing side 0.11–0.17/lot).
- **Did not help (kept as flags, off):** inventory price skew (`INV_SKEW`), queue-position-aware step-back (`QAWARE`, −4 to −20 %: "lots ahead at fill" measures the size of the aggressor, not a controllable state), order-size/count variants, spread-2 asymmetric edges, dropping or raising the queue_mm tilt. `OVERSUB` off costs ~5 %.
- **Execution and risk:** unchanged from queue_mm. Each side quotes `100 - side*inv` lots, the fill guard and unwind IOC are kept, and the hard limit and penalty are never approached except in rare replacement races (penalty 50 on train/validation).
- **Latency stress on window `c`:** 3 ms gives 118 978, 10 ms gives 112 798 (penalty 400), 20 ms gives 102 429 (penalty 1 800). queue_mm gives 98 508 / 94 022 / 80 685. The advantage persists. If the deployed latency were well above 10 ms, re-tune or set `OVERSUB=False`.
- **Engine equivalence:** HB1 on window `c` gives 117 003 on both the native engine and the Python reference engine (`QMINERS_PYTHON=1`).
- **Reusable:** [research/harness.py](research/harness.py) (parallel native train-window sweeps), [research/observe.py](research/observe.py) (no-trade L1/flow tape), [research/features2.py](research/features2.py) / [research/fit_v2.py](research/fit_v2.py) (causal features and purged fit), [research/diag_fills.py](research/diag_fills.py) (per-fill queue/forecast diagnostics). The full sweep ledger is in [research/ledger/](research/ledger/).
- **Limits:** one tape. The forecast is linear with fixed coefficients and does not adapt online. The replay does not let other traders react to us.

Measured microstructure facts (train, no-trade observer, [research/observe.py](research/observe.py)): spread 1 tick 93 % of time; aggressive volume ~1 125 lots/s in ~7.9 trade events/s (median 60 lots); median touch queue ~900 lots / 16 orders; ~2.6 mid changes/s, almost all half-tick. queue_mm fills: edge vs pre-fill mid 0.556/lot, 1 s markout 0.219/lot; fills with imbalance in our favour earn ~0.5/lot, against us 0.02–0.1/lot (all buckets positive at 5 s).

## 3. Results

### Pre-validation freeze (written 14:28 UTC, before any validation run of this experiment)

- Frozen candidate **HB1** = [hybrid_mm_hb1.py](hybrid_mm_hb1.py) (standalone, params `{}`; class defaults: v2 25-feature forecast fitted on train `[0, 4740 s)`, `FAIR_K=0.45`, `EDGE=0.15`, `EDGE2=0.5`, `EDGE_INC=0.2`, `EDGE_RED=0.1`, queue_mm tilt and `OVERSUB` on, takes/pulls off). Candidate `r1-20261107-135000z-hybrid-mm-HB1`.
- Baseline: queue_mm `experiments/r1-20261107-130600z-queue-mm/strategy.py` as candidate `…-QMM` (same config already measured on validation by queue-mm outside the runner: 91 022; repeating it adds no new unique configuration).
- Budget: this experiment opens **one** new unique validation configuration (HB1). Team count before this: ~9 of 12 (runner: C001, A2, C004, T20, T17; queue-mm: 4 outside the runner).
- Selection rule: promote HB1 if validation PnL > queue_mm validation PnL on the identical runner path, penalty < 0.5 % of PnL, and sampled drawdown ≤ D_max = 2 000. Otherwise archive. No parameter change after reading validation.
- Test: the team's one-shot test was already opened for frozen C001 (`20261107T134208326360Z-143ed56ad966`); this experiment does not run on test.

### Measured results (runner records)

Dataset `362e8208…`, flat cold start, book rebuilt from the prefix, EOF drain, CLI competition settings (5 ms, depth 20, ±100, 1 000, 10 000/s). Native engine, Python 3.13.6.

| Split | Run | Candidate | PnL | Δ vs queue_mm | DD sampled | Penalty | Volume | Blocks |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| train | [`…c74d48c7e1f4`](../runs/20261107T142403963157Z-c74d48c7e1f4/outcome.json) | QMM (baseline) | 274 691 | — | 832 | 50 | 1 300 763 | 20 min: 45 083 · 40 323 · 48 195 · 43 553 · 46 590 · 50 947 |
| train | [`…d32531a7d8ae`](../runs/20261107T142403953122Z-d32531a7d8ae/outcome.json) | **HB1** | **336 372** | **+61 681 (+22.5 %)** | 773 | 50 | 1 330 367 | 20 min: 52 830 · 53 276 · 56 459 · 56 671 · 58 573 · 58 563 |
| validation | [`…b909db7a5140`](../runs/20261107T142514038653Z-b909db7a5140/outcome.json) | QMM (baseline) | 91 022 | — | 597 | 209 | 435 564 | 10 min: 20 444 · 23 775 · 22 587 · 24 216 |
| validation | [`…9c5402b9a684`](../runs/20261107T142514032633Z-9c5402b9a684/outcome.json) | **HB1** | **114 846** | **+23 824 (+26.2 %)** | 567 | 50 | 448 648 | 10 min: 26 628 · 29 544 · 29 256 · 29 418 |

For reference, C001 (`strategies/inventory_market_maker.py`, the team's frozen selection) scored 245 851 on train and 88 384 on validation. HB1 is +36.8 % and +29.9 % above it. The train run contains the forecast's fit window `[0, 4740 s)`. The clean development comparisons were window `c` (+20.1 %) and window `ab` (+23.8 %); validation is the first look at those 40 minutes for this experiment.

### Full Round 1 tape (user-requested, 14:28 UTC; exposes test for HB1)

The user explicitly requested a full-tape PnL. This is outside the runner and outside the split protocol. **The test segment is therefore no longer unseen for HB1.** It had already been opened for C001 and run for queue_mm/C001 by queue-mm. This was one continuous run (no reset at split boundaries), on the native engine with CLI settings. Commands, hashes and the HB1 `result.json`/`metadata.json` are in [full-tape-20261107T142837Z/](full-tape-20261107T142837Z/). Full HB1 logs are local only in `logs/round1-full-hybrid-20261107T142837Z/`.

| Strategy | Full tape PnL | train part | validation part | test part | Penalty | Volume | Final inv |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C001 `inventory_market_maker.py` | 422 391 | 245 851 | 88 426 | 88 114 | 0 | 2 624 292 | 100 |
| queue_mm | 455 359 | 274 691 | 91 071 | 89 597 | 309 | 2 170 698 | 100 |
| **HB1 `hybrid_market_maker.py`** | **559 974** | 336 372 | 114 862 | **108 740** | 150 | 2 220 788 | 100 |

Baselines reproduce their earlier full-file numbers exactly (422 391, 455 359). Segment parts are differences of the continuous PnL curve at 7 200 s and 9 600 s. HB1 on test is +21.4 % over queue_mm and +23.4 % over C001. Nothing was changed after this run.

### Arena submission (user-requested, 2026-11-07 14:35 UTC)

On the user's explicit request, `strategies/hybrid_market_maker.py` (SHA-256 `02e34839cabde43c5d5984b17df5c84852a47a79201d1c01a8bf8018313d951e`, byte-identical to validated HB1) was uploaded with `submit_strategy.py`. The token came from the main checkout's gitignored `.env` and was never printed. The arena returned `evaluationId` `e20c75c8-66c5-4c9b-b3e5-70f3feeeddea`. The local static sandbox scan passed. The evaluation outcome and the final selection must be checked on the dashboard.

### Phase 2: full-tape cross-validation (after the HB1 submission, 14:40–15:31 UTC)

The test segment was already exposed (see above), so development moved to **5-fold chronological CV over the whole public tape**. Each fold is 40 min, cold start, with the book rebuilt from the prefix, and is scored with forecast coefficients fitted on the other four folds (60 s purge). This covers the rally, decline and rebound regimes. Tooling: [research/cv_fit.py](research/cv_fit.py), [research/cv_fit_v3.py](research/cv_fit_v3.py), [research/cv_eval.py](research/cv_eval.py). All results are in [research/ledger/](research/ledger/) (`cv1`–`cv11`).

| Config | CV sum | Folds won vs previous | Note |
| --- | ---: | ---: | --- |
| C001 | 422 118 | — | |
| queue_mm | 455 081 | — | |
| HB1 (fixed coef) | 559 707 | 5/5 vs queue_mm | Forecast OOS R² 0.157–0.176, stable across all regimes |
| HB1 params, LOFO coef | 561 262 | | Refitting the forecast is worth +0.3 % |
| **HB2** = + cubic shift `FAIR_K3=0.4` | 568 480 | 5/5 | Strong forecasts push quotes back two ticks |
| **HB3** = HB2 + next-level order counts (v3, 28 features), `FAIR_K=0.4` | **578 080** | 5/5 | R² +0.004; peak in K/K3 (neighbours −0.7…−1.1 %) |

Rejected in this phase (CV): retuning K/edges (flat, HB1 already optimal); fill-conditional markout model as the step-back rule (−20 %: it judges toxicity but loses the join-next-level-early benefit); keeping a near-front touch order when stepping back (−5…−15 %); a separate forecast weight for the reducing side (−0.9 % both ways) or for spread ≥ 2; forecast refit on the on-policy book, the Codex idea (+0.07 %: no train/serve mismatch from leftover tape orders); decision-time label (−1.7 %); shrink-instead-of-cancel fill guard and multi-breach unwind (no effect: never triggered); return hysteresis (≤ +0.37 % with a narrow optimum, not adopted). Order-age features add +0.004 R² but are too costly per callback (not implemented).

External consultations (advisory only, every claim re-tested here): Codex `gpt-6-astra` xhigh ([prompt](research/prompt-codex-astra.txt), [answer](research/consult-codex-astra.md)); GPT-6 Pro via the user ([prompt](research/prompt-gpt6pro.md)). GPT-6 Pro's reservation-order idea makes the 1 000-lot check enforce ±100. It is valid in this engine, but worth < 0.1 % here because total penalty is ~200.

Full tape: HB2 567 498 and HB3 576 872 (all-data coefficients, so in-sample). Both are identical on the native and Python reference engines. HB3 runs in 72 s on 1 CPU with 59 MB. Files: [hybrid_mm_hb2.py](hybrid_mm_hb2.py), [hybrid_mm_hb3.py](hybrid_mm_hb3.py).

### Phase 3: ideas taken from the team's other experiments (15:36–15:52 UTC)

A read-only survey covered all 78 experiment ids plus `research/` and `strategies/`. It found no unmerged branches. Seven candidate ideas came back; the two cheap ones were tested on HB3 with the same 5-fold CV:

- **5 ms latency-drift term** (`g5` = E[mid at landing − mid(t)], added as `FAIR_K2·g5`): OOS R² 0.02, prediction std 0.008 tick. CV −0.5 % (λ=0.5), −1.2 % (λ=1). Rejected.
- **Clipped-size touch imbalance** (each order capped at 20/50/100/200 lots): forecast R² +0.000…+0.001 over v3. Not traded. Rejected.
- Not tested for time or evidence reasons: order-age-split counts (+0.004 R², costs per callback), learning the step-back decision directly (high effort), queue-position-dependent edge (contradicted by the keep-front result), burst excursions past ±100.

**`strategies/round1_oracle_replay.py`** (on main, 09ff685) replays 49 714 actions recorded by a perfect-foresight oracle on this public tape (2 044 545). Its own docstring says it has no edge elsewhere, and it stops trading on the first fingerprint mismatch. It is not a candidate for the private round.

HB3 remains the best candidate (CV 578 080; full tape 576 872).

### Phase 4: seed, latency and penalty-structure probes (16:40–16:55 UTC, HB3 base, 5-fold CV)

- **Persistent seed one tick behind** (`SEED_FRAC`, own code path `_side_seed`): 10 % −1.4 %, 20 % −4.5 %, 30 % −7.9 %. Rejected. Capacity moved off the touch costs more than the aged queue position earns.
- **Uniform latency** (native engine): 0 ms 603 054 (+4.3 %), 1 ms +3.3 %, 2 ms +2.5 %, 5 ms 578 080, 10 ms 551 938 (−4.5 %, penalty 2 027).
- **Split latency** ([research/latency_split.py](research/latency_split.py), Python reference engine patched for research only; a cancel never activates before its own order). New orders at 0 ms with cancels at 5 ms gives 598 311, i.e. +20.2 k = **81 % of the zero-latency gain comes from placing orders sooner**. Instant cancels with 5 ms orders breaks the strategy's equal-latency race assumptions (inventory runs away) and is not informative. Fills after the cancel was already sent are 19 106 lots (0.9 % of volume) at 5 ms and about the same with instant orders, so stale-quote fills are not the main latency cost. Predicting the 5 ms price drift is not it either (g5 R² 0.02, std 0.008 tick, phase 3). The cost is mainly queue arrival time at newly formed or re-targeted levels.
- **Burst-gated band extension** (`BAND_EXT`, `BURST_VOL`, `BREACH_MAX_US`): every variant loses −3 % … −31 %, penalties 14.7 k … 156 k. PnL *before* penalty is also below HB3 (e.g. 575 006 and 572 219 vs 578 280): fills beyond the band are sweep fills and lose money on their own. The per-second (size-independent) penalty is not exploitable on this tape, consistent with the oracle study (±1 000 band +2.3 % even with perfect foresight).

### Phase 5: attacking the latency cost (17:00 UTC, HB3 base, 5-fold CV)

- **Reservation orders** (`RESERVE=900`: a 900-lot bid at price 1 and a 900-lot ask at 10× the first ask). Because the exchange's 1 000-lot admission check counts resting user quantity, the exchange itself enforces inv + resting ≤ 100 per side. Measured: penalty 200 → **0**, PnL +0.07 % (578 465). Both reservations stayed live, never filled, on all folds. A safe add-on, but not a profit lever here.
- **Exchange-checked early orders** (`PROBE_Q` lots sent while a side has no room; accepted only if our other side filled first): about 3 M probes sent, 0.2–0.7 % accepted. PnL −0.35 % (100 lots) … −1.22 % (25 lots); the throttle setting made no difference. Accepted probes split capacity into a small early order plus a late top-up. So the latency cost is not in refilling after fills.
- **Touch-transition model** ([research/transition_model.py](research/transition_model.py); label = best bid lower / ask higher H ms after landing; linear probability on v3 features, LOFO). Ranking AUC at spread 1: dedicated 0.865/0.849/0.802 vs **HB3's own step-back signal 0.863/0.845/0.789** (H = 100/250/500 ms). Trading it as an extra step-back trigger: 0.00 % … −0.27 %. HB3's forecast already carries this timing information.

Conclusion: of the ~4.3 % that zero latency would add, only queue-arrival speed matters (phase 4). None of the three engine-level workarounds recovers it on this tape.

### Conclusion and decision

- **Supported.** Window `c` gave 117 003 ≥ 1.05 × 97 453, penalty 0. Full train is +22.5 %. Validation is +26.2 % with penalty 50 (0.04 %) and DD 567 ≤ 2 000, and HB1 wins every 10-min block. The pre-registered selection rule is met.
- **The mechanism differs from the one hypothesized.** Takes and pulls (the hypothesized channels) did not carry the gain. The forecast-shifted fair value, i.e. stepping a threatened quote one tick back, did.
- **Unknown:** private-round performance. One public tape cannot establish a robust edge. Test is not available to this experiment (already opened for C001).
- **Decision: `promote`** for Round 1 development and validation scope. [`strategies/hybrid_market_maker.py`](../../strategies/hybrid_market_maker.py) is byte-identical to the validated source snapshot. No submission was made.
- **Next:** refit the forecast on all of train (needs a validation slot to confirm); an online-adaptive forecast for regime shifts; per-feature forecast checks on the next round's data.


### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / lesson |
| --- | --- | --- | --- |
| 14:05 / harness / — | LufyCZ / claude-opus-5-5 / xhigh | Parity: overlays off vs queue_mm on full train | Identical: 274 691, penalty 50, volume 1 300 763 |
| 14:08 / harness / `41dccbd` | same | v1 forecast: TAKE_TH 0.4–1.0, PULL_TH 0.3–0.8, FAIR_K 0.1–1.0 on `c` | Takes −46 % … +1 %; pulls −19 % … +0 %; FAIR_K 0.25 +8.7 % |
| 14:12 / harness | same | FAIR_K × EDGE × QI_SCALE grid on `c`,`ab` | FAIR_K 0.3, EDGE 0.15: +13.3 % / +12.6 %; QI_SCALE 1.0 needed |
| 14:16 / harness | same | EDGE2, MAX_DEPTH, high take thresholds; horizons 0.1–2 s | EDGE2 0.5 small gain; 1–2 s horizons best |
| 14:20 / harness | same | reduce-only takes; inventory skew; marketable-LIMIT takes | reduce-only TH 0.8 +2 %; skew neutral/negative; LIMIT = IOC |
| 14:22 / harness / `67172a4` | same | v2 25-feature forecast, K 0.2–0.6 | K 0.45: +19.9 % / +21.0 % |
| 14:24 / harness | same | queue-aware step-back (AHEAD_TH 100–800) | −4 … −20 %, rejected |
| 14:26 / harness | same | EDGE_INC/RED, order size/count, OVERSUB off, 2 s/5 s blends, EDGE2 asym, QI_SCALE | EDGE_INC 0.2/RED 0.1 +0–2 %; others ≤ 0 |
| 14:28 / runner | same | HB1 and QMM on train, then validation | see table above |
