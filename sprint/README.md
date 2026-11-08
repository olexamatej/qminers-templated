# R3 sprint 2026-11-08 (lite process)

## Oprava doporučení 2026-11-08

**Doporučený R3 submit kandidát je C003**, nikoli C006. Záznam z 02:05 níže je historický a tato oprava jej nahrazuje: C006 zůstává nepromovaný pokus. Zdůvodnění a ověření: [R3_CANDIDATE_CORRECTION.cs.md](R3_CANDIDATE_CORRECTION.cs.md). Žádná submise ani změna Arena final; rozhoduje Dominik Huml.


Member: Dominik Huml. Lead: claude-opus-5-5 (high). Workers: gpt-6.1-sol (high).
Dataset R3 `1021586b…`, train only `[0,3600)` s (`data/round3_train.csv`, 1 439 836 events, cut from `data/round3.csv`). Validation/test closed.

Screening = one continuous native replay of train; gate before validation = 5-fold expanding WF.
Accept rule (fixed before measuring): beat r2-regime in BOTH train halves, penalty not growing, disabled overlay reproduces baseline exactly.

## Baselines (continuous train replay, native)

| model | PnL | H1 [0,1800) | H2 [1800,3600) | losing 25 s windows | calm | volatile |
|---|---:|---:|---:|---:|---:|---:|
| r2-regime (`strategies/hybrid_mm_r2_regime.py`) | 316 057.17 | 137 383 | 178 674 | 5/144 | 87 223 | 228 834 |
| bo0036 (R2 final) | 250 665.00 | 97 626 | 153 039 | 25 | 45 422 | 205 243 |
| ifj (`strategies/insert_fair_mm.py`) | 216 231.29 | 76 539 | 139 693 | 36 | 31 937 | 184 294 |

All three sit at |inventory| = 100 most of the time (q50 = 100).

## Matyas top dog vs r2-regime (2026-11-08 ~00:58 UTC)

joint6 (`experiments/r3-20261108-020000z-regime-ifj-joint6-transfer/strategy.py`, `1d9c33c2`) continuous train: 244 985.64 (H1 94 047, H2 150 939, 28 losing 25 s windows).

Official 5-fold expanding WF, same plan (fit fixed):

| fold | joint6 (run 62e7e4d6021b) | r2-regime (run 54b02ed91e21) |
|---|---:|---:|
| 1 | 14 569 | 27 186 |
| 2 | 33 737 | 41 313 |
| 3 | 62 276 | 65 228 |
| 4 | 17 996 | 27 595 |
| 5 | 37 012 | 44 971 |
| Σ | 165 590 | **206 293** (+24.6 %, 5/5 folds) |

## Lane 2 — insert-price fair value in r2-regime (Sol, gpt-6.1-sol high)

Continuous train grid (8 configs, all reported in `sprint/lane2/results.json`): best `both-w0.5-f0` +17 718 (both halves up, penalty 839 vs 1 326); `both-w0.5-f1` +14 028; weight 1.0 weaker. FV fit only on R3 train [0,1350) s.

WF (same plan, fit fixed, model available 1350 s) vs r2-regime 206 293:

| cand | file | WF Σ | Δ | folds | won |
|---|---|---:|---:|---|---|
| C002 | both-w0.5-f0 | 215 759 | +9 466 (+4.6 %) | 29367 / 41698 / 69947 / 30001 / 44746 | 4/5 |
| C003 | both-w0.5-f1 | 217 012 | +10 719 (+5.2 %) | 27010 / 41347 / 71905 / 29355 / 47395 | 4/5 |

Verdict: accepted (plateau at weight 0.5, both filter settings pass 2 % / ≥3 folds).

## Closed lanes

- **Lane 1 follow trigger (ioc300+mom3 / sweep3, ≤±100, hold 1–2 s): NO.** All 8 configs worse in both halves (−9.5k … −39.6k); penalty unchanged; off = exact parity. Takes already in r2-regime cover it; follow only adds turnover.
- **Lane 3 regime knob recalibration: NO plateau.** Best single gate 1.0 (+4.6k) loses H1; threshold/cooldown flat or worse. R2 values stay.
- **Per-fold HB25 refit on R3 prefix (`--fit hb25-ols-v1`): NO.** r2-regime 194 266 (vs 206 293 fixed), C003 194 340 (vs 217 012). R2 coefficients transfer better than a short R3 prefix refit.
- **Lane 4 passive guard (A touch-only/50 lots in vol, B precursor ≥8 ticks pull 0.5 s + IOC): continuous +7.4k but WF fails screen.** C004 WF 208 133 vs 206 293 (+0.9 %, 3/5 folds: −1219/−293/+1645/+1632/+75).
- **C003 + lane-4 guard (3-way merge `sprint/comb_c003_c.py`, both off-switches reproduce 330 084.76 / 323 456.76 exactly): does not stack.** Continuous 329 630.76 (< C003 330 084.76); WF C005 215 315 < C003 217 012. Guard and FV pull protect the same passive fills.

**Incumbent stays C003 (`sprint/lane2/both-w0.5-f1.py`), WF 217 012.**
- **Lane 5 FV extensions on C003: NO.** 10 configs (weights 0.25/0.75, FV in regular state 0.25/0.5/0.75, horizon, smoothing); best reg025 +1.5k but H2 −49; rest noise or worse. FV weight 0.5 is the plateau.
- **Bet C ceiling (ORACLE_DIAGNOSTIC, never a candidate):** C003 with hindsight 1 s mid move as `pred` = 508 505 (+54 %); 0.5 s 491 636; 5 s 387 868; oracle only in volatile 436 430 (+32 %); 50/50 mix 438 837. Take/quote size 50 → 467 310, 400 → no change. ⇒ forecast-bound, but even a perfect forecast in the current execution adds only ~+178k/h; size is not the limiter. Report `sprint/betC/REPORT.cs.md`.
- **Bet D calm MM: NO meaningful gain.** Skew/target toward zero inventory in calm LOSES (−4.6k … −24.6k): holding ±100 earns. Queue-aware pulls/removal lose (−12k … −22k). Faster re-join +0.6k/+0.7k (noise, not WF-worth). Report `sprint/betD/README.md`.
- **Lane E HB25 feature cleaning (walls ≥500/1000, + causal ladder): NO.** All variants −0.3k … −4.0k with H2 worse. **Zeroing flow terms costs −49k** (16 losing windows): signed trade flow is informative on R3 despite the "IOC side is a coin flip" note — the R1 forecast reads walls/flow in a way that still works. Report `sprint/laneE/README.cs.md`.
- **Bet A R3 residual features (deep-insert precursor, momentum, ladder, cancels; fit < 1350 s): marginal, below screen.** Continuous best DMR-w0.5 +11.2k but neighbours flat (DM-w0.5 +0.9k, DMR-w1 +0.2k) → spike, not plateau. WF vs C003 217 012: C006 DMR-w0.5 221 018 (+1.85 %, 3/5: +634/+3205/+2188/−1183/−838); C007 D-w0.5 219 582 (+1.2 %, 4/5). Deep-insert has the best OOS residual corr (0.12 at 500 ms). Not promoted. Report `sprint/betA/REPORT.cs.md`.
- **Lane G order-age / touch-depletion forecast: NO signal.** Max residual corr vs C003 pred 0.0445 (old-share >300 ms), 0.021 after removing qi; stopped before replays per pre-set 0.05 threshold. Older orders are not more fragile (1 s-old survives next 0.5 s with 47 % vs 33 % for new). Report `sprint/laneG/RESULTS.cs.md`.

**State 01:25 UTC: local optimum. C003 stays incumbent (WF 217 012).**

## Validation [3600, 4800) — 01:40 UTC (user-authorized; Matyas had already opened it)

Warm-book window replay (`sprint/winrun.py`, native engine, `start_us`/`end_us`). Sanity: C003 on [0, 3600) reproduces 330,084.76 exactly.
The official `experiment.py run --split validation` path needs a legacy train run per frozen candidate; skipped for speed.

| model | validation PnL | vs C003 | penalty | fills |
|---|---:|---:|---:|---:|
| joint6 (Arena ~800k) | 83,005 | −18.2% | 150 | 2072 |
| C001 r2-regime | 87,735 | −13.5% | 50 | 1842 |
| **C003 incumbent** | **101,482** | — | 100 | 1567 |
| C006 DMR-w0.5 | 103,492 | +2.0% | 50 | 1560 |
| C007 D-w0.5 | 100,334 | −1.1% | 50 | 1568 |

Verdict: train ranking holds out of sample (C003 > C001 > joint6). C006 again ≈ +2% (WF +1.85%) — consistent but inside noise (pnl_se ≈ 16k); C003 stays the submit candidate per the pre-registered rule.

## Post-validation checks — 01:55 UTC

| check | C003 | C006 DMR-w0.5 | C003 FV refit [0,3600) |
|---|---:|---:|---:|
| WF Σ (5 folds) | 217,012 | 221,018 (+1.85%, 3/5) | — |
| continuous train | 330,085 | 341,239 (+3.4%) | in-sample |
| train H1 / H2 | 139,981 / 190,104 | 145,565 / 195,674 (both +) | — |
| train penalty | 889 | 715 | — |
| validation [3600,4800) | 101,482 | 103,492 (+2.0%) | 102,369 (+0.9%) |

- C006 wins every measurement (WF, both train halves, penalty, validation), but each margin is ~2%, inside pnl_se ≈ 16k. It narrowly missed the WF screen (1.85% < 2%).
- FV refit: the refit pipeline (`sprint/refit/fit.py <end_s> [csv] [tag]`) reproduces C003 byte-exactly at 1350. Coefs at 3600 are close to 1350 (0.411/0.329 vs 0.419/0.343), validation +0.9% → noise, lane closed.
- R4 prep: `sprint/r4/bootstrap.sh`, `sprint/R3_LESSONS.md`.
- Bootstrap end-to-end test on R3 (`sprint/r4/bootstrap.sh data/round3.csv.gz 3x`): 2 min 25 s, c003 reproduces 330,085 exactly; table in `sprint/runs/r3x-*`.
- 02:05 UTC: C006 promoted to `strategies/hybrid_mm_r3_regime_fv_dmr.py` (id `r3-regime-fv-dmr`, role candidate); C003 kept as fallback. No submission.

## Lane H — hidden far-insert alarm on C006 (Padias, claude-opus-5-5; 2026-11-08 ~03:30 UTC)

Handoff `research/r3_peaks_20261108/HANDOFF.cs.md` (local). Code `sprint/laneH/hi.py` = C006 (`daf1eb82…`) + `HI_*` flags; variants `hi_{off,P,T,T3}.py`. All settings fixed before measurement, from the descriptive pass (`research/r3_peaks_20261108/scripts/hidden_sig.py`):
alarm = callback with no visible change and no trade, no market trade for ≥200 ms, spread ≤2, confirmed within 30 ms by an order-id gap; direction = sign(visible market inserts bid − ask, last 50 ms). P pulls the run-over passive side for 300 ms; T adds an IOC at the touch toward the direction up to the band (TAKE_MAX 200); T3 = T with slip 3.

Descriptive (train, CSV-labelled): hidden inserts differ from missed IOCs by calm (median 0.69 s vs 0.08 s since the last trade), thin touch and clustering. Insert-side direction is right in 26/29 deep inserts. **Pre-set kill rule fails:** best filter (calm ≥0.5 s, ≥2 hidden rows in 30 ms) reaches 35–39 % precision overall but only 8 % in H2 (1 deep insert); offline 1-lot edge of the alarms is negative.

Continuous native replay of train [0, 3600) s:

| run | PnL | Δ vs C006 | H1 Δ | H2 Δ | penalty | K10 inside / outside | worst jump |
|---|---:|---:|---:|---:|---:|---|---:|
| C006 before (`laneH-c006-before`) | 341 238.56 | — | — | — | 715 | 235 165 / 106 074 | −8 632 |
| off (`laneH-off`) | 341 238.56 | 0 (exact parity) | 0 | 0 | 715 | | |
| P | 339 682.56 | −1 556 | −1 483 | −73 | 815 | 234 298 / 105 385 | −8 632 |
| T | 319 018.56 | −22 220 | −14 517 | −7 703 | 715 | 223 668 / 95 351 | −4 498 |
| T3 | 316 864.56 | −24 374 | −16 094 | −8 280 | 815 | | |

190 alarms/h (103 H1 / 87 H2). They catch 5/8 deep-insert clusters (474, 666, 1359, 2378, 2617 s; missed 958, 3190, 3407), **all 5 in the right direction**, 4–22 ms after the hidden insert. T makes +10.0k in those clusters ([−1, +3] s) and lifts the worst jump from −8.6k to −4.5k, but the other ~178 alarms (precision 6.3 %) cost ~32k. Break-even needs roughly 3× fewer false alarms at the same coverage.

Verdict for P/T/T3: NO.

### Lane H follow-up: forecast-agreement filter (same session, ~04:10 UTC)

Fixed before measuring: A = T but the IOC fires only when C006's own `pred` has the alarm's sign (`HI_AGREE`); A5 = A with calm ≥500 ms; C5 = T with calm ≥500 ms; S = no pull/take, `pred += 0.5·dir` for 300 ms. Flag-off copy re-checked: 341 238.56.

| run | PnL | Δ vs C006 | H1 Δ | H2 Δ | penalty |
|---|---:|---:|---:|---:|---:|
| **A** | **352 341.56** | **+11 103 (+3.3 %)** | +1 847 | +9 256 | 715 |
| A5 | 342 941.56 | +1 703 | +1 703 | 0 | 715 |
| C5 | 341 535.56 | +297 | +297 | 0 | 715 |
| S | 341 898.56 | +660 | +318 | +342 | 715 |
| A, hold 150 ms | 352 672.56 | +11 434 | | | 715 |
| A, hold 600 ms | 351 865.56 | +10 627 | | | 715 |
| A, take max 100 | 352 134.56 | +10 896 | | | 715 |

Plateau across hold/size neighbours. **Concentration: +9.1k of +11.1k is one 10 s bucket (2610 s, the 2617 s hidden insert, the largest jump on train)**; the rest is +2.0k spread over 474–600 s etc., with losses ≤ −200 per bucket. The agreement filter removes almost all false-alarm takes (fills 4801 vs 4802).

WF (C008 = `hi_A.py`, run `20261108T020825448733Z-1c651cc70d69`, same plan as C006, model available 1350 s): **230 186.56 vs C006 221 017.56 (+9 169, +4.1 %)**; folds 27 714 / 44 522 / 83 243 / 28 151 / 46 557 vs 27 644 / 44 552 / 74 093 / 28 172 / 46 557 → +70 / −30 / +9 150 / −21 / 0, **2/5 folds won** (fails the ≥3/5 rule; the gain is the fold-3 jump, other folds ±70).

Verdict: A is a cheap insurance overlay — near-zero cost outside true hidden inserts, large payoff on a big hidden-insert jump. It passes +2 % but not fold consistency because there are only ~4–8 such events per hour. Candidate for the R4 pool (re-check on new data), not promoted on R3 alone. All variants lose in both halves, so WF was not run. The signal is real and directional when it fires on a true hidden insert; the blocker remains precision (calm missed IOCs look the same in the public stream). The only lever left is a stricter calm threshold, which on 8 clusters/h would be fitting to specific events.

## Lane X — fresh execution / inventory / bot-behaviour ideas on C006 (Padias, claude-opus-5-5, high; 2026-11-08 ~03:00–04:40 UTC)

Code `sprint/laneX/x.py` = C006 (`daf1eb82…`) + `X_*` flags (variants via `variant.py`, runner `run.sh`, comparison `cmp.py`); descriptive pass and scripts in `research/r3_explore_20261108/README.md`. Train rows `t < 3600 s` only, native engine, continuous replay. Every value was fixed before its run; neighbours only.

Descriptive pass (killed before replay, residual = 1 s move minus a fit on C006's own `pred` + `fv_signal`): IOC limit price through the touch is strongly informative (+2.8 ticks at ≥4 through) but invisible in the public stream; following market IOCs in volatile state only "works" where C006 is already positioned (−0.8 tick/lot with room); requote delta, G-insert envelope, depth imbalance at levels 2–20 and a GBM on C006's 46 features all add |corr| < 0.05 out of sample. The only timing cadence is the 2 ms ladder (other agent's topic).

| run | mechanism | PnL | Δ vs C006 | H1 Δ | H2 Δ | penalty | WF |
|---|---|---:|---:|---:|---:|---:|---:|
| off | all flags 0 | 341 238.56 | 0 (exact parity) | 0 | 0 | 715 | |
| s1 | volatile take 1 tick through (`VT_SLIP=1`; fill rate 81 %) | 324 800.56 | −16 438 | −7 197 | −9 241 | 715 | |
| s2 | same, 2 ticks | 321 081.56 | −20 157 | −7 824 | −12 333 | 715 | |
| f4 | calm: after a market IOC empties the touch by one level, `pred −= 0.4·dir` for 100 ms (overshoot −0.6 in both halves) | 342 875.56 | +1 637 | +1 575 | +62 | 715 | X01 220 995.56 (−22, 2/5) |
| f2 | same, 0.2 | 342 117.56 | +879 | +1 010 | −131 | 715 | |
| flat | calm passive quotes may only bring inventory to zero | 336 555.03 | −4 684 | +1 861 | −6 545 | 405 | |
| prot1 | no opposite passive quote for 1 s after a take | 330 628.29 | −10 610 | −3 628 | −6 982 | 451 | |
| prot2 | same, 2 s | 314 545.29 | −26 693 | −12 826 | −13 867 | 451 | |
| th50 | calm: no passive quote at a touch holding < 50 market lots | 334 379.56 | −6 859 | −3 030 | −3 829 | 665 | |
| th100 | same, 100 lots (fills there: mk5 −0.6…−1.8, mk30 ≈ −4) | 327 876.56 | −13 362 | −6 869 | −6 493 | 565 | |
| th200 | same, 200 lots | 315 854.03 | −25 385 | −12 601 | −12 785 | 405 | |

WF X01 (`f4.py`, run `20261108T023241069590Z-5ee592ae5edc`, same plan as C006, model available 1350 s): folds 27 602 / 44 383 / 74 177 / 28 856 / 45 978 vs C006 27 644 / 44 552 / 74 093 / 28 172 / 46 557.

Verdict: **NO, lane closed — no improvement found.** C006's forecast already absorbs every visible pattern tested (requotes, insert envelope, deep book, nonlinear interactions), and the execution/inventory levers all lose in both halves: chasing thin volatile touches, reducing passive flips, protecting takes and pulling thin-queue quotes. The thin-queue fills look very bad by markout (−4 ticks at 30 s), but pulling them still costs more than it saves, in line with bet D's queue results. The only screen-passing change (f4, +0.5 %) is noise in WF (−22, 2/5 folds). Holding ±100 and flipping on the forecast remains the local optimum.

## Lane B: quote exposure to large IOC takers (Padias / claude-opus-5-5 / high)

Observation from the moments viewer (`research/r3_peaks_20261108/viewer/moments.html`): the worst C003/C006 jump losses
(474, 958, 2617, 3407 s) are passive fills where one large IOC takes our whole 200-lot flip quote just before the jump.
On C006 train, passive fills against IOC takers of 200–500 lots lose 21k at 5 s and 90k at 30 s. Book precursors of
large IOCs (cancels, inserts, touch size and its change, spread, ID-gap callbacks) have lift 0.8–1.2. The only
signal is IOC clustering: 1 s same-direction IOC volume in its top 1% gives lift 1.5. Large IOCs can't be dodged, only
sized against (`FLIPCAP`: per-side passive exposure ≤ max(0, reducing inventory) + FLIPCAP).

32 variants on the remote runner (5-fold expanding WF, train only). Full-tape results were not read. The table is
`sprint/laneB/runner_summary.txt` and the job IDs are in `sprint/laneB/jobs.txt`. The C006 control scored 194 619 there.

| Variant | Δ WF | Folds won | Note |
| --- | ---: | --- | --- |
| fc75 | +1 235 (+0.6 %) | 4/5 | small, consistent |
| fc75 + ORDER_SIZE 100 | +1 619 (+0.8 %) | 5/5 | |
| C5 (hidden-insert alarm, calm 500 ms, no agreement) | +9 148 (+4.7 %) | 1/5 | all from the 2617 s jump |
| C5 + fc75 + ORDER_SIZE 100 | +10 847 (+5.6 %) | 5/5 | 86 % of the gain is fold 3 (one jump) |
| fc0 / fc25 / fc50, SIZE_K, EDGE_RED 0.3, soft alarm | −10.4k … −0.0k | | |

The continuous train replay checks halves and penalty against C006 (341 239):
- C5_fc75_os100 gives +938 overall, +2 327 in the first half and −1 389 in the second, with the same penalty.
- C5 alone gives only +297. At 2617 s its position differs from the fold-3 replay, so the jump gain is path-dependent.

**Verdict:** nothing is promoted. The best WF combination wins its fold count, but it fails the train-halves screen. Its gain is one jump, picked
post hoc on the same folds. fc75 + os100 is a small exposure cleanup (+0.8 %, 5/5); keep it as an option for an R4 pool.

## Full Round 2 replay — 02:33 UTC (user-authorized historical comparison)

Unchanged active C003 and C006, existing R3-fitted weights, native simulator, separate continuous accounts over all 2,193,064 events. C003 net PnL **419,907.52**, penalty **1,093.48**; C006 net PnL **425,751.72**, penalty **763.28**. C006 gains **5,844.20 (+1.39%)**. This is exposed historical evidence, not the R3 expanding benchmark. LufyCZ / gpt-6.1-sol / high. [Protocol, exact snapshots and run evidence](round2-full-20261108T023110Z/README.md).

## Lane L: quote layering and Astra's ideas on C003/C006 (Padias / claude-opus-5-5 / high; advice from gpt-6-astra)

Runner, 5-fold expanding WF on train only. Full tape was disabled on the runner. Results are in
`sprint/laneL/runner_summary.txt` and the job IDs in `sprint/laneL/jobs.txt`. C003 control: 194 340; the parity
control with the new flags off is identical.

| Mechanism (flag) | Best variant | Δ WF vs C003 | Folds |
| --- | --- | ---: | --- |
| Layering: ≤ N lots at the touch, the rest G ticks deeper (`LAYER_SIZE`, `LAYER_GAP`) | N 100, G 1 | +4 387 (+2.3 %) | 2/5, all fold 3 |
| Astra 2: reducing part + F flip lots at the touch, rest of the flip deeper (`FLIP_LAYER`) | F 50, G 1 | −142 | 2/5 |
| Astra 1: hazard-conditioned flattening (`VG_FLAT`, `VG_CAP`, `VG_TH`) | VG_TH 1.2 | −1 584 | 2/5; VG_FLAT −150 % |
| Lane B exposure cap (`FLIPCAP` 75 + `ORDER_SIZE` 100) | — | **+2 306 (+1.2 %)** | **5/5**, penalty 400 vs 410 |

Layering pays in the 2617 s jump and costs spread capture everywhere else. A deeper layer means fewer small-IOC
fills, which are the profitable ones. Flattening into the gate destroys C003's volatile-state edge. The only consistent
improvement is the lane B cap: +1.2 % on C003 and +0.8 % on C006, both 5/5. It stays below the +2 % screen.

### Lane B/L cross-round check (archived R1/R2 full tapes, historical only, unchanged R3 weights)

Continuous native replays (`sprint/xround/summary.txt`). C003 on R2 is 419 908, which reproduces the 02:33 replay.

| Variant | R2 Δ vs base | R1 Δ vs base |
| --- | ---: | ---: |
| C003 fc75 + os100 | −6 497 (−1.5 %) | −28 158 (−5.7 %) |
| C006 fc75 + os100 | −1 280 | −31 317 |
| C003 layering 100/1 | −49 929 | −151 175 |
| C5 + fc75 + os100 (C006) | −1 676 | −33 020 |

The exposure cap that was 5/5 on R3 WF loses on both older rounds. It fits R3 and does not generalize; drop it for R4.

### Astra round 2 and the token bucket (runner WF on C003 + R1/R2 cross-round)

Tables are in `sprint/laneL/runner_summary2.txt` and `runner_summary3.txt`; the cross-round results are in `sprint/xround/summary.txt`.
C003 control: 194 340. Every new flag reproduces it when off. The `_features` AST is hash-locked by the runner's HB25 adapter, so new
state lives outside that method.

| Mechanism | Best R3 WF | R2 Δ | R1 Δ | Verdict |
| --- | ---: | ---: | ---: | --- |
| Token bucket `TB_MAX` 75, `TB_US` 500 ms | +3 378 (+1.7 %), 5/5 | −9 360 | −48 042 | R3 overfit. Only 75 lots × 100–500 ms works; neighbours are ≤ 0 |
| `FLIPCAP` × `ORDER_SIZE` grid | +1 807 (+0.9 %), 5/5 | (fc75/os100 −6.5k) | (−28k) | R3 overfit |
| IOC-cluster side cap (Astra 4) | +1 142, 3/5 | — | — | noise |
| Online fill-value ridge (Astra 3) | +437, 2/5 | — | — | noise |
| Queue-preserving clip via `modify_order` | identical to cancel | — | — | inert |
| 1-lot sentinels 3–6 ticks deep | −0.1 … −0.6 % | — | — | no |

Every exposure limiter helps on R3, the hour with one 360-tick decline and big pre-jump sweeps. Each one loses on R1 and R2.
The R3 gain is regime-specific, not edge. For R4, keep C003's full quote size.

## Lane K: literature features and Hawkes-kernel flow on C003 (Padias / claude-opus-5-5 / effort unconfirmed)

Online sweep of recent LOB work: book filtration, queue-reactive depletion, Cont OFI and Hawkes order flow. Each idea was
screened as a residual of C003's own forecast on train. Details and sources are in `research/lit_features_20261108/README.md`.
Only the fast Hawkes kernel, a signed count of market takers over 20–100 ms, passed: residual corr 0.05/0.08, and
0.16/0.17 in the volatile regime. In trading (`sprint/laneK`, continuous train, C003 330 084.76) it loses when added to the forecast
(−2.6k … −93k). Fair-only and take veto are noise (+285, +240). The signal pays where C003 already holds ±100 in its direction.
Where C003 is opposed and could act, the take edge is −0.27 tick/lot. **Closed.**

## Cross-round fit recipes for R4 (Padias / claude-opus-5-5 / effort unconfirmed)

C003's 25 forecast weights were refit as OLS on R1, R2 and R3 train (`experiment_tools/hb25` features and label), each round alone, in pairs and
all three together. Only `COEF`/`INTERCEPT` change. Continuous replays: R1 and R2 full tape (archived), R3 train. Details are in
`research/xround_fit_20261108/README.md`.

Out of sample, a pooled pair beats the average single round (+27k R3, +10k R2, 0 R1) but not the best single round (R1: −46k vs R2 weights).
R3-fitted weights transfer worst and lose on R3 itself (309.5k vs 330.1k). C003's original weights are best or near-best everywhere.
**For R4: keep C003's weights; do not refit on the R4 prefix.** If a refit is wanted, pool all rounds.
