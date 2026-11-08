# r2-20261107-205200z-insert-fair-jump-mm — Insert-price fair value maker-taker with jump protection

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
| ID / round | r2-20261107-205200z-insert-fair-jump-mm / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-205200z-insert-fair-jump-mm` |
| Created | 2026-11-07 20:52 UTC |
| Parents | [HB5-R2-VOL volatility gate](../r2-20261107-202500z-hb5-vol-extension/README.md) (current R2 candidate), [HB5 loss diagnosis](../../archive/round2/experiments/r2-20261107-185500z-vol-regime-params/README.md) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) SHA-256 `1c3f9358…a2c`: runner WF 97133 (run `20261107T203736609544Z-4c7205a264db`), local full tape 232308.75, check [3600,6000) 81452.17 |
| Experimental code | [strategy.py](strategy.py) (all flags); frozen selection [final/ifj_selected.py](final/ifj_selected.py) SHA-256 `425774f3…7823` |
| Decision | **promote as candidate**: all pre-registered criteria pass; [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py) is byte-identical to the frozen selection; no submission by this report (a separate user-requested submission is recorded below) |

## Pre-measurement market analysis (descriptive, market-only replay; no strategy run)

Done before registration with offline scripts (to be committed under `tools/`), on the whole public R2 tape (already economically exposed, see [ROUND2_SPLITS](../ROUND2_SPLITS.cs.md)):

- **Jumps.** 20 fast moves of ≥15 ticks within 100 ms (largest −95 at 3873 s, +111 at 5398 s, about ±50 at 1559/2763/3423/4825/5569 s). They are re-quotes. The stale side is cancelled over about 10–30 ms, then the book re-forms 15–110 ticks away. Afterwards the move does not continue on average. There is no reliable price, flow or imbalance precursor 1–10 s earlier. An oracle that knows the jump time could hit stale liquidity worth 20–100k per large jump. Reacting at 5 ms to the stale-side cancel cascade still reaches 10–93k on the biggest jumps. Simple single-cancel triggers fire thousands of times with near-zero edge.
- **Takers are informed.** 7.0M lots trade. Aggregate maker markout is +0.58 ticks/lot at 0 s, but −0.40 at 1 s and −0.46 at 30 s. Following takers blindly 5 ms late loses 0.3–0.5 ticks/lot.
- **Insert-price fair value.** Take the visible limit-order inserts in the last 50–100 ms, measure each insert's price minus the prior mid (clipped), and average them per side. The bid mean plus the ask mean predicts the mid change: corr 0.25 at 100–250 ms and 0.10–0.17 at 1 s, nearly identical in [0,3600) and [3600,6000). In the top 1 %, the mid moves +2.0 ticks within 0.25–1 s against a 1.9-tick spread. Flow, imbalance and return features reach only 0.04–0.11.
- HB5-R2-VOL earns a steady 23–33k per 10 minutes; its net PnL around the 20 jumps is about −2.7k.

## 1. Hypothesis

**If** a new maker-taker strategy uses a short-horizon linear forecast built mainly on the visible insert-price center (plus L1/L2 imbalance, signed market flow and recent mid changes) for fair-value skew, quote pulling and IOC takes, keeps a causal volatility/jump gate for passive quotes, and optionally adds a stale-liquidity jump sniper, **then** its expanding walk-forward PnL beats HB5-R2-VOL. **Because** the insert center reveals the other agents' updated value before the touch moves: passive fills against it are the adverse ones, and takes in its direction clear the spread.

- Prediction target: mid change from decision time + 5 ms to + H (H ∈ {0.25, 0.5, 1} s chosen on the fit prefix), features computed by the strategy code itself in record-only mode (exact parity).
- Coefficient fit: OLS on **[0, 1350) s only** (the first walk-forward fold's train prefix). All five scored folds [1350, 3600) are then out-of-sample for the coefficients. Literal coefficients are baked into the file, and the runner resolves to `fixed` (no `FEATS` contract).
- What changes vs. the baseline: everything (new code). Ablations: the insert feature off (forecast without it, refit on the same prefix), takes off, gate off, sniper off.
- **Success criterion:**
  - (a) Runner WF aggregate ≥ 1.10 × 97133, with ≥ 4/5 positive folds and total penalty ≤ baseline + 2000.
  - (b) Continuous cold-start check window [3600, 6000) s: positive and above the HB5-R2-VOL check (81452).
  - (c) Full continuous tape: positive with penalty ≤ 5000.
  - Failing (a) refutes the hypothesis on the shared benchmark.
  - The user's stretch target of 1M full-tape PnL is reported, not a criterion.
- Data and access: Round 2 public CSV `88ff641e…f9f4`. The whole tape was already economically explored by earlier experiments and by the descriptive analysis above. [3600, 6000) is therefore **not** an untouched holdout, only excluded from selection.
- Protocol: selection on the remote upload runner (default 5 expanding folds, initial fraction 0.375, account reset per fold, market-only prefix replay). The user explicitly authorized wide compute use: budget ≤ 3000 runner configurations, all recorded as compact JSON lines with parameters and SHA-256. Selection rule: maximum WF aggregate among configurations with ≥ 4/5 positive folds and penalty ≤ baseline + 2000. The selected configuration plus a runner-up from a different mechanism family are then run once on the check window and the full tape. No changes after the check; later changes become new attempts recorded as such. For a submission build, coefficients may be refit on more data; that is a separate recorded artifact.

## 2. Mechanism (proposed, not yet verified)

- Signals per public callback:
  - Visible order-ID diff gives the inserts and their price minus the prior mid, clipped ±C, with windowed per-side means.
  - L1/L2 queue imbalance.
  - Signed market-taker flow over 0.1/1 s.
  - Mid changes over 0.1/1/10 s.
  - Trailing realized volatility over 10 s.
- Forecast → fair = mid + K·pred. Passive quotes go at the touch, improving inside the spread when spread ≥ 2. The side opposed by the forecast is pulled beyond PULL_TH. IOC takes fire beyond TAKE_TH, sized within the ±100 band.
- Volatility gate: pull passive quotes when realized vol exceeds VG_TH.
- Jump guard and sniper (optional): on a stale-side cascade signature, cancel the threatened quotes and optionally IOC into the remaining stale liquidity, then unwind into the re-formed book.
- Risk: worst-case same-side exposure within the hard limit, an unwind IOC above ±100, a fill guard, and order lifecycle tracking (pending cancels count as live).

## 3. Results

Not run at registration. Results below were added after measurement (2026-11-07 21:28 UTC; progress-row times corrected to commit times at 22:05 UTC).

### Forecast (record-only replay of the strategy's own features, OLS on [60, 1350−H) s)

[fit_v1.json](results/fit_v1.json). Out-of-sample corr at H = 0.5 s: 0.203 on [1350,3600) and 0.168 on [3600,6000), versus 0.136 and 0.121 without the insert features. When |pred| > 1, the realized move in the predicted direction is 1.6–1.7 ticks. H = 1 s overfits (slope 0.6). A fit on [0,3600) instead of [0,1350) gives the same late-tape corr, so the coefficients are stable. Nonlinear (GBM) and volatility-interacted fits overfit. The extended 33-feature set ([fit_v2.json](results/fit_v2.json)) raises offline corr by about 0.005–0.015 but not runner PnL.

### Runner walk-forward (identical plan; 1,117 configurations across [stages 0–8](results/), all recorded)

| Configuration | WF PnL | Folds | Penalty |
| --- | ---: | --- | ---: |
| HB5-R2-VOL baseline (re-measured) | 97133 | 29014, 25885, 13601, 13091, 15542 | 250 |
| v1 defaults | 128713 | 28178, 46069, 22303, 14992, 17171 | 300 |
| stage-2 best (no inside-spread improvement, 2 s gate, pull 0.45–0.6, FAIR_K 0.6) | 161931 | 29376, 49054, 33749, 24021, 25731 | 250 |
| + gated take margin `TAKE_TH_G` 0.1 | 171682 | 31793, 51006, 40462, 23242, 25179 | 250 |
| **selected: + `TAKE_SLIP_TH` 1.5** | **173027** | 31808, 52505, 40641, 23242, 24831 | 250 |
| runner-up (extended features, family 2) | 171102 | 30565, 53281, 40620, 23895, 22741 | 200 |

Ablations of the reference (171682, [stage 8](results/stage8.jsonl)):

| Ablation | WF PnL |
| --- | ---: |
| No volatility gate | 130326 |
| No insert features (refit without them) | 115227 |
| Taker only (no quotes) | 105785 |
| Maker only (no takes) | 91934 |
| No forecast | 83365 |
| Naive stale-side jump sniper (36 variants) | −0.1M to −4.7M |

### Check window and full tape (cold-start continuous accounts; [results/check/](results/check/))

| Strategy | Check [3600,6000) | 10-min blocks (k) | Full tape | Full penalty |
| --- | ---: | --- | ---: | ---: |
| HB5-R2-VOL | 81452 | 24.7, 28.4, 23.4, 4.9 | 232309 | 1147 |
| **Selected** | **220172** | 99.0, 34.4, 39.9, 46.8 | **470459** | 917 |
| Runner-up | 226405 | 103.8, 34.7, 39.0, 48.9 | 476522 | 750 |

All ten full-tape 10-minute blocks of the selected strategy are positive (41.7, 27.1, 40.3, 64.9, 45.8, 30.5, 99.1, 34.1, 37.4, 49.4 k). Criterion outcome:
- (a) Pass: 173027 ≥ 106846, 5/5 positive folds, penalty 250, 4/5 paired fold wins.
- (b) Pass: check window 220172, positive and above 81452.
- (c) Pass: full tape 470459 with penalty 917.

The runner-up scores slightly higher on the check window and full tape. It is not selected because the rule uses WF only.

**Exposure:** an earlier stage-2/`TAKE_TH_G` version was run on the full tape at the user's explicit request (side agent, 21:18 UTC) before this check. The check window is therefore not untouched for this family; it was never used for parameter selection.

### Conclusion

- **What worked:**
  - The insert-price fair value is a robust, stable short-horizon signal.
  - Combining prediction-driven IOC takes (the main engine, about +0.8 ticks/lot at 5 s, +2.2 while the volatility gate is on) with forecast-skewed passive quotes is nearly additive over either alone.
  - A fast (2 s) realized-volatility gate pulls passive quotes while takes continue with a lower margin.
- **Jumps:**
  - The 20 large jumps are re-quotes. The stale side is cancelled over 10–30 ms, and the move does not continue afterwards.
  - Thin visible depth predicts jump *risk* (about 20× the base rate of >10-tick moves within 0.5 s) but not direction.
  - At the moment stale liquidity is still hittable, the forecast is not aligned with the jump, so a precise sniper was not achievable and every naive version lost heavily.
  - The selected strategy is roughly neutral across jumps. Its largest gains come from gated takes in the volatile periods around them.
- **Binding constraint:** 88 % of take-signal callbacks have no room inside ±100. Exceeding the band costs 10000/s, far above the ~1–2 tick/lot edge, so further gains need better recycling or a better forecast, not size.
- **Not established:**
  - Private-tape performance.
  - Statistical significance on one path.
  - Behavior if the private tape's order IDs are non-numeric (the fallback runs, with a degraded insert detector; smoke-tested).
  - The 1M target was not reached. The team's IOC hindsight oracle reaches about 1.14M with perfect foresight; this causal strategy reaches 0.47M.
- Runtime: about 30–40 s full tape locally, 45 MB RSS. Imports are limited to `math`, `simulator.models` and `simulator.strategy`.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:52 / registration | LufyCZ / claude-opus-5-5 / xhigh | Descriptive tape analysis; register hypothesis, fit window, runner protocol and criteria | not run |
| 2026-11-07 20:58 / runner stage 0 | LufyCZ / claude-opus-5-5 / xhigh | v1 defaults vs re-measured HB5-R2-VOL on identical runner plan | v1 128713 (5/5, pen 300) vs baseline 97133 (5/5, pen 250); runs `20261107T205802568913Z-e4b979adcd9b`, `20261107T205802555155Z-97c8fac226ad` |
| 2026-11-07 20:59–21:19 / runner stages 1–5 | LufyCZ / claude-opus-5-5 / xhigh | 111 + 320 + 26 + 26 + 260 configurations ([results/](results/)); flags: thin-book gate, separate take horizons, inventory skew, reduce-only gate, gated take margin, take slip, naive jump sniper | Plateau 170–173k WF; `TAKE_TH_G 0.1` +9.7k; naive sniper −0.1M to −4.7M (precision impossible: forecast not aligned with jump direction at the snipe moment); thin gate, inventory skew, reduce-only gated quotes, other horizons do not help. 8 stage-5 submits failed with HTTP 429 |
| 2026-11-07 21:18 / user-requested full tape + arena submission (side agent) | LufyCZ / claude-opus-5-5 / xhigh | Full continuous tape at the user's explicit request (exposes [3600,6000) for these configs) and submission `175d5a58-6e7b-48dd-bab4-d80b95b9c872` | 432116 (stage-2 best) / 469088 (+`TAKE_TH_G` 0.1), every 10-min block positive; see [submission/](submission/) and [results/full/](results/full/) |
| 2026-11-07 21:19 / offline diagnostics | LufyCZ / claude-opus-5-5 / xhigh | Extended linear features, GBM, insert subgroups, vol-interacted forecast, take-room binding | 88 % of take-signal callbacks have no band room; gated takes +2.19 ticks/lot at 5 s vs +0.81; GBM and vol interactions overfit; extra linear features +0.012 WF corr. Work continues |
| 2026-11-07 21:20–21:28 / stages 6–8, selection, check, promotion | LufyCZ / claude-opus-5-5 / xhigh | Wide gated quoting, rate-limited retries, extended 33-feature forecast (72 configs), ablations; frozen selection and runner-up on check window and full tape; compliance scan | Selected 173027 WF / 220172 check / 470459 full; all criteria pass; promoted as `strategies/insert_fair_mm.py` (candidate) |
| 2026-11-07 21:35–21:55 / jump pre-positioning follow-up (user question) | LufyCZ / claude-opus-5-5 / xhigh | Perfect-foresight lead-time bound, event screen of a jump-onset trigger, runner stage 9 (133 configs), four full-tape runs | Over-band jump positions lose (−19k to −962k vs selected); an in-band jump-onset take adds +2.6k WF / +9.6k full tape; frozen as `final/ifj_jumpk2.py`, not promoted |

## Follow-up: could we short/buy a lot before a jump? (after the check; new attempt, not a selection change)

The user asked whether a predictable drop could be shorted in size beyond ±100, paying the breach penalty. Three measurements were made, all on the already-explored full public tape. The protocol was registered implicitly by the question: same runner plan for WF, cold-start continuous accounts for the full tape. Attribution: LufyCZ / claude-opus-5-5 / xhigh.

**1. Upper bound with perfect foresight** ([tools/prepos.py](tools/prepos.py)). For 17 jumps, an IOC is sent L seconds before the stale liquidity disappears, capped at 900 lots and filled only at prices ≥ 3 ticks better than the settle at +1 s. The cost is the penalty while over the band until 0.3 s after the jump, plus 1.5 ticks/lot to unwind.

| Lead L | 5 s | 2 s | 1 s | 0.5 s | 0.2 s | 0.05 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Average fillable lots | 773 | 264 | 280 | 267 | 311 | 415 |
| Gross over 17 jumps | 618k | 149k | 193k | 181k | 253k | 274k |
| Net after penalty and exit | −196k | −156k | +17k | +95k | +180k | +218k |

Liquidity is plentiful 5 s ahead, but the penalty then dominates. The stale side thins in the final 1–2 s, to 26–89 lots before the −54 and −95 drops. Even perfect knowledge is worth at most about 0.2M, and only with a 50–200 ms lead.

**2. Causal onset signal** ([tools/jumpscreen.py](tools/jumpscreen.py)). Several jumps start with the fresh side improving 2–4 ticks inside a wide spread, landing one tick from the stale touch, while the stale touch is cancelled. An IOC into the stale touch after such an insert earns +1.2 to +3.3 ticks/lot at 1 s in both train and the late tape. However, it fires 500–800 times per hour, and only about 25 % of firings become > 5-tick moves. Our 0.5 s forecast at the hittable moment usually points the other way.

**3. Strategy test** (flags `IMPJ_*` in [strategy.py](strategy.py); runner [stage 9](results/stage9.jsonl); full tape [results/jumpfull/](results/jumpfull/), [per-jump attribution](results/jumpfull/attribution.txt)):

| Variant (on the selected configuration) | WF | Full tape | Full penalty | PnL around the 20 jumps |
| --- | ---: | ---: | ---: | ---: |
| Selected | 173027 | 470459 | 917 | +54464 |
| Jump-onset take inside the band (`IMPJ_K` 2, gap 1, stale depth < 1000) | 175644 | 480099 | 917 | +63583 |
| Over the band, best of 96 (`IMPJ_K` 4, +100 lots, 50 ms hold) | 167839 | 451150 | 18408 | +52030 |
| Over the band, up to 900 lots, 300 ms hold | not run on runner | −491465 | 869749 | +15133 |

**Conclusion:** taking size beyond ±100 on jump signals is not worth it. The onset signal fires about 16× more often than real jumps, each over-band firing costs about 2.7k in penalty, and the largest jumps (5398 s, 5569 s) are not caught in the right direction. Inside the band the same signal is a small positive add-on (+2.6k WF, +9.6k full tape, all of it around jumps). It is frozen as [final/ifj_jumpk2.py](final/ifj_jumpk2.py) (SHA-256 `d38d11fc…df8d`, full tape reproduced at 480099). It is **not** swapped into `strategies/insert_fair_mm.py`, because it was developed after the check and its gain is small relative to fold noise.
| 2026-11-07 21:58 / arena submission of `final/ifj_jumpk2.py` (user request: "run a submission with the 480k model") | LufyCZ / claude-opus-5-5 / xhigh | `submit_strategy.py` with [submission/ifj_jumpk2_submit_r2.py](submission/ifj_jumpk2_submit_r2.py) (byte copy, SHA-256 `d38d11fc…df8d`) | Evaluation `e073c29c-c2e1-42b1-a7ab-9befb587ae9e` COMPLETED: public score **1152577.58** (penalty 1589, 24030 fills / 2.51M lots), now marked final. The earlier submission `175d5a58-…` (469k-local version) scored 1084249.58 and is no longer final |

## Arena submissions (organizer public evaluation; not private scoring)

| Evaluation | File (SHA-256) | Local full tape | Arena public score | Final |
| --- | --- | ---: | ---: | --- |
| `175d5a58-6e7b-48dd-bab4-d80b95b9c872` (21:18 UTC, side agent at user request) | [submission/ifj_submit_r2.py](submission/ifj_submit_r2.py) `e5e5fe02…` | 469088 | 1084249.58 | no (superseded) |
| `e073c29c-c2e1-42b1-a7ab-9befb587ae9e` (21:58 UTC) | [submission/ifj_jumpk2_submit_r2.py](submission/ifj_jumpk2_submit_r2.py) `d38d11fc…` | 480099 | **1152577.58** | **yes** |

The arena's public evaluation tape is not our local file: its final mark price is 10480.2 versus 9690 locally, and it has about twice the fills. The ranking between the two versions agrees with local (+68k on the arena versus +9.6k locally). These are public-evaluation results; the competition score comes from private data. Two of the ten Round 2 submissions are used by this report.
