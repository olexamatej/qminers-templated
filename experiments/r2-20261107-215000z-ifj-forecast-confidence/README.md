# r2-20261107-215000z-ifj-forecast-confidence — Forecast-confidence scaling of skew and takes on IFJ

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-215000z-ifj-forecast-confidence / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-215000z-ifj-forecast-confidence` |
| Created | 2026-11-07 21:50 UTC |
| Parents | [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ baseline and its 845-configuration parameter sweep); related, not duplicated: [ifj-reload-and-mbo-v2](../r2-20261107-213100z-ifj-reload-and-mbo-v2/README.md) |
| Baseline | [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py) (IFJ, TAKE_SLIP_TH 1.5): remote runner walk-forward 173027 (31808 / 52505 / 40641 / 23242 / 24831; penalty 250; run `20261107T213727609488Z-e844eec82313`) |
| Experimental code | `experiments/r2-20261107-215000z-ifj-forecast-confidence/strategy_ifj.py` on the experiment branch |
| Decision | **promote-candidate**: frozen mode-1 gated-take confidence 175006 WF (+1979 vs IFJ), 4/5 folds above the IFJ folds, penalty 250, ladder neighbours also above 173027; not merged into `strategies/` by this report |

## 1. Hypothesis

IFJ treats its forecast the same regardless of how much evidence supports it at that moment. The insert-price centre is noisier when few inserts arrived in the window (the feature icnt counts them), and the forecast is less reliable when its components disagree. **If** the fair-value skew and the take threshold are scaled by a causal confidence measure (e.g. number of recent inserts, agreement between the 100 ms and 500 ms insert centres, or the sign agreement of the insert and flow components), **then** remote walk-forward PnL improves over IFJ, because low-confidence forecasts cause fewer adverse fills and takes.

- Success criterion: remote walk-forward above 173027 with ≥ 4/5 folds above the baseline folds, penalty ≤ 2250, and neighbouring settings also above 173027.
- Protocol: remote upload runner (`experiment.py run`, 5 expanding folds inside Round 2 train). IFJ's forecast coefficients are literals fitted on [0, 1350) s only, so all scored folds are out-of-sample for them; this experiment does not refit them. All-off parity must reproduce 173027. ≤ 60 configurations, all recorded. Validation and test are not opened.

## 2. Mechanism (as implemented)

[strategy_ifj.py](strategy_ifj.py) is IFJ plus a causal confidence `c ∈ [0,1]` computed in the quoting path from quantities IFJ already tracks; COEF/INTERCEPT/feature definitions are untouched. `c` is recomputed per public callback after the forecast:

- `CF_MODE 1` (frozen): `c = min(1, (nb1+na1)/CF_N)` — visible limit inserts in the 100 ms window (the population the `icnt` feature counts) saturated at `CF_N`.
- `CF_MODE 2`: `c = 1` if the 100 ms and 500 ms insert centres (`ib+ia` per horizon) share a sign and the short centre is non-zero, else `CF_LO`.
- `CF_MODE 3`: same, on sign agreement between the insert-component and the imbalance/flow-component contributions to `pred` (features 0-4 vs 5-9 of the 15-feature set).

Application (separate switches): `CF_SKEW 1` scales the fair skew, `fair = mid + FAIR_K·(CF_FLOOR + (1-CF_FLOOR)·c)·pred`; `CF_TAKE 1` divides the active take margin, `tm ← tm / max(c, CF_MINC)`, and skips takes when `c < CF_TAKE_MIN`. `CF_TAKE_G` scopes the take confidence to gated-only (1) or non-gated-only (2) callbacks — added after stage 1 showed confidence-gating all takes destroys PnL while gating only the low-margin (`TAKE_TH_G 0.1`) gated takes helps.

Frozen constants: `CF_MODE 1, CF_TAKE 1, CF_TAKE_G 1, CF_N 28, CF_MINC 0.2, CF_SKEW 0` (all else IFJ defaults). Effect: during volatility-gated callbacks, a thin insert flow (fewer than ~28 visible inserts/100 ms) proportionally raises the take margin up to 5× at zero flow.

## 3. Results

61 runner configurations total (1 parity + 59 selection + 1 frozen confirmation), all recorded in [sweep/](sweep/).

**Verification.** All-off `strategy_ifj.py` with `params {}` reproduced the IFJ baseline exactly: 173027 (31808 / 52505 / 40641 / 23242 / 24831, penalty 250, run `20261107T214920291945Z-e4ac98b2f185`, [stage0](sweep/stage0_parity_remote.jsonl)). The frozen file with `params {}` reproduces its own selection exactly (run `20261107T220202682144Z-7247c848dd74`).

**Full results** (runner WF; folds in baseline order; ✓ = fold above the IFJ fold; penalty 250 for all except `*_takenog_*` at 150):

| Config (stage) | WF PnL | Folds | Fold wins |
| --- | ---: | --- | ---: |
| **frozen: m1_takeg_n28_mc20** (4) | **175006** | 31635, 54034, 40939, 23431, 24967 | 4/5 |
| m1_takeg_n26_mc20 (4) | 174290 | 31687, 53045, 41160, 23431, 24967 | 4/5 |
| m1_takeg_n30_mc20 = mc10 (3) | 173960 | 31118, 53515, 41593, 22767, 24967 | 3/5 |
| m1_takeg_n15_mc20 (3) | 173693 | 31808, 52415, 41285, 23354, 24831 | 2/5 |
| m3_takeg_lo5 = lo6 (2/3) | 173418 | 31808, 52850, 40687, 23242, 24831 | 2/5 |
| m3_takeg_lo4 (3) | 173380 | 31808, 52821, 40687, 23242, 24822 | 2/5 |
| m2sk_* — any CF_LO/CF_FLOOR, 6 configs (1/2) | 173084 | 31908, 52505, 40647, 23242, 24782 | 2/5 |
| m1_takeg_n15_mc35 (3) | 173049 | — | — |
| m1_takeg_n22_mc20 (3) | 173042 | — | — |
| m3_takeg_lo2 (2) | 172780 | 31808, 52743, 39872, 23382, 24975 | 3/5 |
| m1_skew_n30 = n80, fl0 = fl5 (1) | 172056 | 30657, 52504, 40969, 23388, 24538 | 2/5 |
| m2_takeg_lo8 (2) | 171879 | 31808, 51403, 40636, 23242, 24790 | 0/5 |
| m2_takeg_lo5 (2) | 171833 | 31678, 50789, 41162, 23242, 24962 | 2/5 |
| m2_bothg_lo5 (2) | 171890 | — | — |
| m3_both_lo40_fl0 (1) | 169989 | — | — |
| m3_take_lo5 (1) | 170027 | 28227, 52850, 40717, 23402, 24831 | 3/5 |
| m1_sk_n30_tg — skew + gated takes (3) | 172989 | — | — |
| m3_skew_* — any values, 3 configs (1/3) | 173027 | identical to baseline in all folds | 0/5 |
| m2_takenog_lo5 / m2_sk_takenog_lo5 (2) | 170465 / 170401 | — | — |
| m1_takeg_n35_mc20 (4) | 173006 | — | — |
| m1_takeg_n22_mc35 (3) | 172398 | — | — |
| m1_takeg_n30_mc35 / mc50 (3) | 173316 / 172739 | — | — |
| m1_takeg_n45_mc20 / mc35 (3) | 168741 / 168337 | — | — |
| m1_takeg_n60_mc20 (3) | 162611 | — | — |
| take-side always-on (modes 1/2/3, stage 1) | 149042–170027 | all below baseline | — |
| skew-only mode 1 (CF_N 10 = parity; 30/80 = 172056) (1) | 172056 | — | — |
| both-side modes 1/2/3 (stage 1) | 162780–169989 | all below baseline | — |

**Selection check for the frozen config.** Total 175006 > 173027; folds 2-5 above the IFJ folds (31635 < 31808 is the only miss, −173); penalty 250 ≤ 2250; ladder neighbours N=26 (174290) and N=30 (173960) and MC=0.1 (identical to 0.2) all above 173027 — the N=35 probe is 173006 (−21, two steps away), so the region 22–35 straddles the baseline and the peak itself is not a knife-edge, but the gain of the exact 28 vs 26/30 (≈+700-1000) is fold-noise-scale.

**Ablations / what the sweep established.**
- Skew scaling is close to inert: integer tick rounding (quotes clamp to b1/b1−1/b1−2 with FAIR_K 0.6) absorbs `ks·FAIR_K·pred` almost everywhere; mode-2 skew moved the total only +57 and mode-3 skew left every fold byte-identical across all swept CF_LO/CF_FLOOR values.
- Gating takes on all callbacks loses 3–24k (takes are the profitable engine; low-confidence takes still earn). Restricted to volatility-gated callbacks (where the margin drops to 0.1) the same mechanism gains +1 to +2k: thin insert flow during gated periods marks the take signals that were adverse.
- Non-gated take confidence, horizon-agreement gated takes, and combining skew with takes all lose.

**Decision: promote-candidate.** The frozen mechanism passes the pre-registered selection rule (total, 4/5 folds, penalty, neighbour ladder). Caveats: +1979 (1.1%) on one path is within fold-noise scale; the N-sensitivity is steep on the upside (n60 −11k) and the N=35 probe is marginally below baseline; validation/test not opened. Team lead action to adopt into `strategies/`; no submission made here.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:50 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 21:49 | Padias / cerit/qwen3.8-flash-next / medium | Parity: strategy_ifj.py all-off `params {}` | 173027 exact (run `20261107T214920291945Z-e4ac98b2f185`, [sweep/stage0_parity_remote.jsonl](sweep/stage0_parity_remote.jsonl)) |
| 2026-11-07 21:50–21:56 | Padias / cerit/qwen3.8-flash-next / medium | Stage 1: 30 configs, modes 1/2/3 × skew/take/both | best skew-only m2 173084; all take-side and both variants below 173027 ([stage1](sweep/stage1_remote.jsonl)) |
| 2026-11-07 21:56–21:58 | Padias / cerit/qwen3.8-flash-next / medium | Stage 2: 13 configs, new `CF_TAKE_G` scope switch, gated-only takes | m1_takeg_n30_mc20 **173960**, m3_takeg_lo5 173418 ([stage2](sweep/stage2_remote.jsonl)) |
| 2026-11-07 21:58–22:01 | Padias / cerit/qwen3.8-flash-next / medium | Stage 3+4: 16 configs refining N/MC ladder | m1_takeg_n28_mc20 **175006** 4/5 folds, n26 174290 4/5; budget 60/60 ([stage3](sweep/stage3_remote.jsonl), [stage4](sweep/stage4_remote.jsonl)) |
| 2026-11-07 22:02 | Padias / cerit/qwen3.8-flash-next / medium | Freeze CF_MODE 1, CF_TAKE 1, CF_TAKE_G 1, CF_N 28, CF_MINC 0.2; frozen `params {}` run | 175006 reproduced (31635 / 54034 / 40939 / 23431 / 24967, penalty 250, run `20261107T220202682144Z-7247c848dd74`) |
