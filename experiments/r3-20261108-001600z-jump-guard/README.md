# r3-20261108-001600z-jump-guard — hidden-insert jump guard on joint6

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r3-20261108-001600z-jump-guard / 3 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh (runner-detected) |
| Branch | `experiments/r3-20261108-001600z-jump-guard` |
| Created | 2026-11-08 00:16 UTC, registered before any measurement under this ID |
| Parent and sources | [jump-tell evidence](../../research/jump_tell_20261108/README.md), [FUTURE_STRATEGIES.md](../FUTURE_STRATEGIES.md), [R3 top-three transfer](../r3-20261108-001100z-top-three/README.md) |
| Baseline | frozen `regime-ifj-joint6`, SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`, R3 train WF run [20261108T001041609363Z-408918c3879a](../runs/20261108T001041609363Z-408918c3879a/outcome.json) (165590.00, penalty 500, max sampled fold drawdown 6598) |
| Experimental code | `experiments/r3-20261108-001600z-jump-guard/strategy.py` on the branch; `baseline.py` is the unchanged parent |

## 1. Hypothesis

**If joint6 cancels all passive quotes and suppresses new quotes and takes for a short hold after a hidden-insert alarm, its five-fold Round 3 train PnL improves versus unchanged joint6.** The mechanism is that it avoids stale-quote fills during jumps.

- **Information source.** Market inserts ≥20 ticks behind their own side's best are invisible in the 20-tick snapshot.
  - On the explored R2 tape and on R3 train they accompanied a same-direction ≥15-tick jump 29/29 and 30/30 times.
  - Market order IDs are consecutive.
  - A strategy can therefore infer hidden inserts as ID gaps not explained by newly visible market orders or `Trade.taker_order_id`.
  - Non-crossing IOCs also create gaps; Phase A measures how much they dilute the alarm.
- **Prediction target:** no fitted model. The alarm is a rule, and the only selected parameter is the gap threshold G.
- **Data:** Round 3 dataset `1021586b…`, locked train `[1095, 3600000000)` µs only. R3 train was read descriptively for the tell count above (see the evidence page). Validation and test stay closed.

### Phase A — strategy-observable alarm diagnostic (no trading)

- Replay R3 train exactly as a strategy observes it:
  - The market-only book.
  - Visible orders within 20 ticks of each side's best.
  - Trade taker IDs.
  - The alarm at the first callback where the unexplained-ID count since the last observed market ID reaches G.
- Report:
  - Alarm count and rate.
  - Precision: share of alarms followed within 300 ms by |Δmid| ≥ 10 ticks.
  - Coverage of ≥15-tick/100 ms jumps.
  - Detection delay after the hidden insert.
  - Hidden IDs split into non-crossing IOC versus deep resting.
- **Gap threshold choice, before any PnL measurement:** G ∈ {1, 2}, chosen on the first walk-forward fit prefix `[0, 1350)` s only. Take the smallest G with precision ≥ 0.5.
- **Stop rule:** if neither G reaches precision ≥ 0.3, archive without Phase B.

### Phase B — economic walk-forward, fixed budget of four candidates

| Candidate | Params | Role |
| --- | --- | --- |
| C000 | `JG_ON=0` | Control: must reproduce the baseline fold PnL exactly |
| C001 | `JG_ON=1, JG_HOLD_US=150000` | Guard, 150 ms hold |
| C002 | `JG_ON=1, JG_HOLD_US=300000` | Guard, 300 ms hold |
| C003 | `JG_ON=2, JG_HOLD_US=300000` | Placebo: same pause, fired pseudo-randomly at the Phase A alarm rate (matched frequency) |

- **Protocol:** default expanding walk-forward, 5 folds, initial train fraction 0.375, `--fit fixed --model-available-us 1`; identical settings to the baseline run.
- **Pass criterion (development screen, set now):**
  - Aggregate net gain ≥ 2% of baseline (≥ 3311.8).
  - At least 3/5 paired fold wins.
  - Penalty ≤ 500.
  - Max sampled fold drawdown ≤ 6598.
  - Beats the placebo C003 in aggregate.
- **What would refute the hypothesis:**
  - No guard variant passes.
  - Or the placebo matches the guard. In that case, any gain comes from reduced participation, not from the information.
- No further tuning inside this ID. A directional large-position variant is a separate hypothesis.

## 2. What works and how

Proposed, not yet verified.

- **Alarm.** Track the highest observed numeric market ID. The observed set includes:
  - New visible market orders.
  - Taker IDs of market trades.
  - Maker IDs are older orders, so they are only reconciled when relevant.

  At each callback, the unexplained IDs are `(new_max − old_max) − (#new observed IDs in (old_max, new_max])`. If that is ≥ G, the strategy sets `guard_until = now + JG_HOLD_US`.
- **Guard.** While `now < guard_until`:
  - Cancel all passive quotes (existing `_cancel_quotes`).
  - Skip quoting and takes.
  - Inventory unwind beyond the band and fill bookkeeping run unchanged.
  - Direction is unknown, so no position is taken.
- **Placebo.** A deterministic LCG draws once per callback and fires the same pause with probability equal to the Phase A per-callback alarm rate on `[0, 1350)` s.
- **Failure modes:**
  - The alarm arrives later than the stale fills.
  - Alarms during non-jump bursts cost fills.
  - Own quotes shifting the 20-tick window can hide some market inserts. The window is relative to the best order, which may be ours.

## Revision 1 — 2026-11-08 00:25 UTC, before any measurement under this ID

A concurrent session registered [r3-20261108-001500z-id-gap-jump](../r3-20261108-001500z-id-gap-jump/README.md) one minute earlier.

- Same parent, same baseline run, same mechanism.
- Its d1/d2 variants are the defensive guard of Phase B above, and its x-variants test the large-position version.
- It also measured that non-crossing market IOCs consume IDs at about 32/min on R3 train, a rate I reproduced (`research/jump_tell_20261108/results/r3_train_gap_classes.txt`). The plain alarm is therefore about 1.5% precise.

**Phase B is withdrawn**; no C000–C003 runs will be made under this ID. **Phase A is re-scoped** to the bottleneck both experiments share: separating hidden deep inserts from non-crossing IOCs with causal observables.

**Units and labels**

- **Detection timing:** replay R3 train `[0, 3600)` s market-only. A gap is detected at the callback of the next market insert the strategy observes, either as a visible order or as a trade taker ID.
- **Label D:** the detected gap contains ≥1 deep (≥20-tick) insert.
- **Label J:** |mid(t+300 ms) − mid(t)| ≥ 10 ticks after detection.

**Features, fixed now**

| Feature | Definition |
| --- | --- |
| F1 | Unexplained IDs in the trailing 30 ms ≥ 1, 2 or 3 |
| F2 | A market trade in the 5 ms before detection, or none |
| F3 | Confirmation within 10 ms after detection: the visible best bid falls ≥2 ticks, the best ask rises ≥2 ticks, or a side's best level empties. This costs 10 ms of lead. |
| F4 | Spread at detection ≥ 3 ticks |

**Evaluation**

- Report every single feature and the F1×F3 combinations.
- Show `[0, 1350)` s and `[1350, 3600)` s separately.
- **Pass:** a rule must reach, on `[1350, 3600)`, J-precision ≥ 30% and coverage ≥ 50% of D events, at ≤ 2 alarms/min.
- Labels use future mids by construction (descriptive only). No strategy PnL.
- Positives are few (about 29 D events in all of train), so any pass is weak evidence and needs a later economic test.

## 3. Results after running

### Phase A (revision 1) — completed 2026-11-08 00:31 UTC

Script, output and machine-readable results:

| File | SHA-256 |
| --- | --- |
| [evidence/r3disc.py](evidence/r3disc.py) | `863f1907…` |
| [evidence/r3disc.txt](evidence/r3disc.txt) | `85e6b84f…` |
| [evidence/r3disc.json](evidence/r3disc.json) | `36e258bc…` |

- **Input:** `data/round3.csv.gz` (gzip SHA-256 `9709d7e2…`, CSV `1021586b…`), rows with `Time < 3600` only.
- **Not run:** no strategy, no PnL, and validation/test were not opened.
- **Scale:** 1,890 strategy-observable gap detections, 22 of which contain a deep insert. 56 are followed by a ≥10-tick move within 300 ms.

| Rule | [0, 1350) J-precision / D-recall | [1350, 3600) J-precision (at decision) / D-recall / alarms per min |
| --- | --- | --- |
| Any gap | 4.0% / 100% | 2.3% / 100% / 31.0 |
| F1 ≥ 2 | 11.6% / 83% | 4.9% / 70% / 4.9 |
| F1 ≥ 3 | 52.9% / 67% | 6.9% / 30% / 0.8 |
| F3 confirmation | 7.7% (at decision) / 17% | 4.3% / 30% / 0.6 |
| F1 ≥ 2 & F3 | 0% (at decision) / 17% | 11.1% / 30% / 0.2 |
| F2 trade in prior 5 ms | 0% / 0% | 0% / 0% / 0.8 |

**No rule passes** the pre-declared bar on `[1350, 3600)`: J-precision ≥ 30%, D-recall ≥ 50%, at most 2 alarms per minute.

Observed:
- The burst filter F1 ≥ 3 looked strong on the first 22.5 minutes (12 deep events) and did not hold on the next 37.5 minutes (10 deep events).
- Visible confirmation (F3) arrives after most of the move: J-precision measured from decision time is 4–8%.
- Gaps detected within 5 ms after a market trade never contained a deep insert (0/50). That is a valid but tiny exclusion filter.

Interpretation [unverified]: through the strategy's channels (visible orders, trade IDs, ID gaps), a hidden deep insert looks the same as a non-crossing IOC. Only timing and context separate them, and with about 22 positive events in train neither is stable.

### Phase C — one user-authorized server submission, 2026-11-08 00:48 UTC

**Authorization.** After Phase A, the user wrote: *"perhaps this is only available on a submitted run. we don't want to burn through all our submissions, but perhaps you could try one submitted one? if you're confident it can be tested"*. One submission was used. This was R3 public submission 2 of 15. No other evaluation was in progress.

**What was checked before submitting** (evidence under [server-test/](server-test/)):

- **The downloadable file is not the scoring tape.**
  - The round's `publicBacktestFileUrl` is byte-identical to local `1021586b…` (6000 s).
  - The existing R3 public evaluation `001f2109…` was joint6, byte-identical to `1d9c33c2…`, with score 862805.55.
  - Its 1 s curve runs to 11999.99 s.
  - A local continuous replay of the same source on the file's train prefix disagrees from t = 1 s at depths 5/10/20/40/1000 ([local_vs_server_joint6_train.txt](server-test/local_vs_server_joint6_train.txt)).
  - So the server scores on an unpublished 12000 s tape. This makes a paired server test informative.
- **What joint6 loses to jumps there.** joint6's server curve has 12 one-second drops ≤ −2000, totalling −93966, versus −25398 on local train (3600 s).
- **The submitted file:**
  - It is the concurrent experiment's d2 variant ([r3-20261108-001500z-id-gap-jump](../r3-20261108-001500z-id-gap-jump/README.md), runner snapshot of run `20261108T001856039618Z-d4f7113c7bdf`).
  - Its settings are baked in: `GAP_ON=1, GP_MIN=1, GP_WIN_US=30000, GP_HOLD_US=100000` (pull passive quotes for 100 ms after any unexplained ID). The research-only `setattr` loop is removed.
  - [joint6_gap_guard_d2.py](server-test/joint6_gap_guard_d2.py), SHA-256 `61d4ec531d46d32a33117bd77e47b81d51fdcee916deacecec61a8749668b8b8`.
  - Its 123 lines added to joint6 contain no banned constructs.
- **Local parity.** The baked file and the runner snapshot with params give identical results on R3 train: pnl 254570.64, 6147 fills, penalty 909.36 ([baked](server-test/local_parity_d2_baked.txt), [snapshot](server-test/local_parity_d2_snapshot.txt)). The joint6 continuous result is 244985.64.

**Server result.** Evaluation `82fc8913-a564-4505-867e-000b0c5f0612` ([evaluations.json](server-test/evaluations.json), curves in `joint6_server/` and `d2_server/`, [comparison](server-test/compare_server_curves.txt)):

| | joint6 (`001f2109…`) | d2 guard (`82fc8913…`) | Δ |
| --- | ---: | ---: | ---: |
| Score | 862805.55 | 876110.12 | **+13304.57 (+1.54%)** |
| Penalty | 2500.45 | 2147.88 | −352.57 |
| Fills / lots | 21498 / 2393357 | 21267 / 2369667 | −231 / −23690 |
| Mark price | 10034 | 10034 | same tape |

- **Where the gain comes from:**
  - Within ±5 s of joint6's 12 big drops the gain is +27496; elsewhere it is −14191 over 11878 s.
  - Almost all of it comes from **2 of the 12 jump losses**: t≈1648 s (−6204 → +6140) and t≈3764 s (−8042 → +8462).
  - The other 10 drops are identical to the cent, including the three largest (−26601 at 11526 s, −14758 at 11003 s, −11258 at 11161 s). There, the guard either did not fire or fired too late.
  - The largest single new loss is −11110 at 4950 s, after the paths diverged.
- **Interpretation:**
  - The sign agrees with local evidence: WF +1.4%, continuous train +3.9%. The guard is mildly positive on unseen data.
  - The gain rests on two events, so it is fragile.
  - About 66k of joint6's jump losses on this tape remain untouched.
  - **[unverified]** The untouched drops may come from jumps without hidden-insert precursors (about 25–45% of jumps on the public files), or from alarms arriving after the stale fills.

**Side effect.** The arena's default final is the latest successful submission, so **d2 (`82fc8913…`) is now `isFinal: true` for Round 3**, replacing joint6 (`001f2109…`). It scores higher on the public server tape. Whether to keep it, or re-select joint6 in the dashboard, is a team decision. The `createdBy` field shows the account that owns the `.env` token (Lukáš Witpeerd). The upload was made from this session (LufyCZ / claude-opus-5-5 / xhigh).

### Decision

**`archive`.** The ID-gap alarm cannot be made both early and precise with the pre-declared observables on R3 train.

Reusable:
- The detection replay in `evidence/r3disc.py`.
- The F2 exclusion.
- The finding that confirmation via the visible touch comes too late.

The economic question (does a noisy alarm still pay as a quote guard?) stays with [r3-20261108-001500z-id-gap-jump](../r3-20261108-001500z-id-gap-jump/README.md). The `experiment.py idea` drafts were discarded unused after Phase B was withdrawn; no runner records exist under this ID.


### Progress

| UTC / run / commit | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 00:16 / registration | LufyCZ / claude-opus-5-5 / xhigh | Draft via `experiment.py idea` from the baseline run; fixed Phase A/B protocol and budget | not run |
| 2026-11-08 00:25 / revision 1 | LufyCZ / claude-opus-5-5 / xhigh | Withdrew Phase B (duplicate of id-gap-jump d1/d2); re-scoped Phase A to alarm discrimination with fixed features and pass rule | not run |
| 2026-11-08 00:31 / Phase A | LufyCZ / claude-opus-5-5 / xhigh | Discrimination diagnostic on R3 train, market-only replay | No rule passes on [1350,3600); F1≥3 53%→7% precision; F3 too late; archive |
| 2026-11-08 00:48 / Phase C | LufyCZ / claude-opus-5-5 / xhigh | User-authorized single server submission of baked d2, paired with existing joint6 evaluation | +13304.57 (+1.54%) on the hidden 12000 s tape; 2 of 12 jump losses avoided; d2 is now default final |
