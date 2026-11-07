# r2-20261107-211500z-mechanism-stack — Stack the winning mechanisms on the volatility-gated HB5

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
| ID / round | r2-20261107-211500z-mechanism-stack / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-211500z-mechanism-stack` |
| Created | 2026-11-07 21:15 UTC |
| Parents | [hb5-vol-extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (baseline), and the mechanism experiments [shock-guard](../r2-20261107-201000z-shock-guard/README.md), [take-engine](../r2-20261107-201000z-take-engine/README.md), [mbo-order-signals](../r2-20261107-201000z-mbo-order-signals/README.md), [inv-sizing](../r2-20261107-201000z-inv-sizing/README.md) (reports on their experiment branches until merged) |
| Baseline | Stage 1 [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) SHA-256 `1c3f9358…` (remote 97133; with EDGE2 1.0: 103573 = 29510 / 24763 / 13214 / 17586 / 18500). Stage 2 (PIVOT 2, team lead): [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py) — IFJ, remote walk-forward **173027** (31808 / 52505 / 40641 / 23242 / 24831, penalty 250) |
| Experimental code | `strategy_stack.py` (r2vol stack, history) and `strategy_ifj.py` (mechanisms ported onto IFJ) in this directory |
| Decision | **archive** — the r2vol stack reached 118521 (frozen, run `20261107T213926783667Z-3d8a3af09cdd`) and is superseded by IFJ; on IFJ neither ported mechanism adds anything (best 175151 vs 175129 at the same FAIR_K, i.e. +22 ≈ noise; MBO is clearly negative). No submission. |

## 1. Hypothesis

Each mechanism measured separately on the volatility-gated HB5 beat the EDGE2 1.0 reference on the remote walk-forward: the shock guard (both sides blocked for a cooldown after a ≥4-tick 1 s move; best 111129), the take engine (best 105568), the market-by-order fair-value term (best 105748 at 5 configs) and inventory-aware sizing (best 104233). They act on different parts of the policy (passive quoting after jumps, IOC takes, fair value, quote size), so their gains may be largely additive. **If** they are combined in one file, **then** the remote walk-forward total exceeds the best single mechanism, with at least 4/5 folds above the reference and penalty ≤ reference + 2000.

- Protocol: remote runner (`experiment.py run` on the Barbora2 node, default 5 expanding folds inside Round 2 train, HB25 forecast refit per fold). Each ported mechanism, enabled alone, must reproduce its source agent's remote number; all off must reproduce 97133. Then a small factorial over the mechanisms at their best settings, plus neighbourhood checks. Budget ≤ 120 remote configs, all recorded.
- Data: Round 2 `88ff641e…f9f4`, locked train only. Validation and test are not opened.
- Overfitting risk: the component settings were each selected on the same walk-forward folds, so the stacked total is optimistic. Report the per-fold pattern and prefer settings whose neighbours also hold.

## 2. Mechanism

### 2a. `strategy_stack.py` — the four mechanisms on the volatility-gated HB5 (history)

Single file, one `BaseStrategy` subclass, every mechanism behind default-off class constants; `_features`,
`FEATS`, `COEF`/`INTERCEPT` and the forecast weighting are byte-identical to `hybrid_mm_hb5_r2vol.py`, so the
runner keeps refitting HB25 per fold. Parity with the untouched baseline is exact (97133, see §3a).

| Mechanism | Ported from | Code | Interaction with the others |
| --- | --- | --- | --- |
| Shock guard `SG_*` | shock-guard branch tip `a656baa3` (frozen 111129) | `_shock` ring buffer of sampled mids in the quoting path + a cooldown block that zeroes `buy`/`sell` after the volatility-gate block | Independent of `VG_*` (both only clear quote sides, so the effect is a union); touches no order/inventory state (`SG_FLAT` left at 0) |
| MBO fair-value `MBO_*` | mbo-order-signals tip `b4449071` (frozen 107536) | `_mbo_shift(snapshot, …)` added to `fair` after `INV_SKEW`, computed in the quoting path (never in `_features`) | Pure `fair` offset, no bookkeeping state beyond its own first-seen map and two EMAs |
| Take engine `TAKE_CAP` / `UNWIND_LEVEL` + tuned constants | take-engine tip `f9dbe687` (frozen 105983) | `_ulevel()` in the two unwind checks and `_unwind`; take room uses `TAKE_CAP` | Its winning settings are ordinary baseline constants (`TAKE_TH_INC`, `OPPQ_LO`, `TAKE_COOLDOWN_US`, `K_REF`); `TAKE_CAP`/`UNWIND_LEVEL` stay 0 |
| Inventory sizing `SZ_RULE` / `SIZE_EXTRA` / `MIN_LOT` / `GUARD_MODIFY` | inv-sizing tip `d793f127` (frozen 104233) | sizing branch in `_side`, optional in-place shrink in `_guard`, failed-modify size refresh in `on_private_order_update` | Only quote quantities; no price or gate interaction |
| CAL2 passive calibration `CAL2_*` | passive-calibration tip `a0cbe152` | `_cal2` / `_cal2_gate`, `skew`/`pull` replacing `pred` in the fair skew and the pull test | **Port did not reproduce** its source number alone (96973 vs 107169), so it was not trusted; left default-off and excluded after the pivot. Baseline parity after the port is still exact. |

Frozen defaults in `strategy_stack.py`: `EDGE2 1.0`, `SG_TICKS 4.0`, `SG_COOL_US 2_000_000`, `SG_BOTH 1`,
`MBO_AGE_W 0.075`, `MBO_SH_W 0.175`, `MBO_EMA_US 120_000_000`, `TAKE_TH_INC 0.45`, `OPPQ_LO 50`,
`TAKE_COOLDOWN_US 50_000`, `K_REF 0.8`; `SZ_RULE 0`, `CAL2_MODE 0`, `TAKE_CAP 0`, `UNWIND_LEVEL 0`.

### 2b. `strategy_ifj.py` — the two transferable mechanisms on IFJ

`strategy_ifj.py` is `strategies/insert_fair_mm.py` (SHA-256 `425774f3…`) with the same two mechanisms added
behind default-off constants; `COEF`, `INTERCEPT`, `FEATURE_NAMES` and all insert-price feature code are untouched
(IFJ runs with fixed weights). Parity with IFJ is exact (173027, see §3b).

- Shock guard (`SG_TICKS`, `SG_WIN_US`, `SG_STEP_US`, `SG_LVLS`, `SG_LOTS`, `SG_COOL_US`, `SG_BOTH`): the same
  ring-buffer detector, called in the quoting path right after `_vol`; during the cooldown `_sg_pull` drops the
  run-over side (or both sides when `SG_BOTH`). Applied in both passive branches (the `VG_WIDE` branch and the
  normal fair-value branch). Takes and the jump sniper are unaffected, as on HB5. `SG_FLAT` was not ported
  (never used by the frozen shock-guard setting and IFJ has its own unwind path).
- MBO terms (`MBO_*`): `_mbo_shift` added to `fair = mid + FAIR_K*pred − INV_SKEW*inv`.

## 3. Results

All numbers are the remote runner's 5-fold expanding walk-forward on the locked Round 2 train segment
(`qminers-remote-sweep`, this experiment id). The runner is deterministic: repeated configs reproduced to the
unit on every stage.

### 3a. r2vol stack (history — superseded by the IFJ baseline)

Parity / single-mechanism verification (every port reproduces its source agent's number exactly):

| Config | Total | Penalty | Folds | Expected from source |
| --- | ---: | ---: | --- | --- |
| all off | 97133 | 250 | 29014 / 25885 / 13601 / 13091 / 15542 | 97133 ✓ |
| EDGE2 1.0 | 103573 | 400 | 29510 / 24763 / 13214 / 17586 / 18500 | 103573 ✓ |
| shock guard alone | 111129 | 400 | 30941 / 25657 / 17068 / 18734 / 18729 | 111129 ✓ |
| MBO alone (0.075 / 0.175) | 107324 | 350 | — | 107324 ✓ (source froze EMA 90 s → 107536) |
| take engine alone (frozen) | 105983 | 550 | 29226 / 25103 / 15201 / 17349 / 19104 | 105983 ✓ |
| inv sizing alone (frozen) | 104233 | 400 | 29740 / 24775 / 13069 / 18249 / 18400 | 104233 ✓ |

Full 2⁴ factorial at those settings, plus the EMA-90 s MBO variant (the MBO source later froze `MBO_EMA_US` 90 s,
so the v2 stage is the relevant one; v1 used its earlier 60 s default):

| Active mechanisms | v1 total | v2 (MBO EMA 90 s) total | v2 folds |
| --- | ---: | ---: | --- |
| none (EDGE2 only) | 103573 | 103573 | — |
| SG | 111129 | 111129 | — |
| MBO | 106632 | 107324 | — |
| TE | 105568 | 105983 | — |
| SZ | 104233 | 104233 | — |
| SG+MBO | 114172 | 115224 | — |
| SG+TE | 113491 | 114961 | — |
| SG+SZ | 111265 | 111265 | — |
| MBO+TE | 106443 | 109697 | — |
| MBO+SZ | 106067 | 106035 | — |
| TE+SZ | 105527 | 106181 | — |
| **SG+MBO+TE** | 113668 | **118180** | 28876 / 26816 / 18687 / 22906 / 20895 |
| SG+MBO+SZ | 112998 | 113580 | — |
| SG+TE+SZ | 113567 | 115216 | — |
| MBO+TE+SZ | 105358 | 108257 | — |
| SG+MBO+TE+SZ | 112517 | 116690 | 28915 / 26228 / 17719 / 21133 / 18522 |

Neighbourhood of SG+MBO+TE (`MBO_EMA_US` is the last constant moved; every value keeps 5/5 positive folds and
penalty 250). At the EMA-90 s base: `EMA 120 s` **118521 = frozen**, `OPPQ_LO 70` 118389, `TAKE_TH_INC 0.6`
118339, `SG_COOL 3 s` 117476, `MBO_SH_W 0.15` 117186, `MBO_AGE_W 0.05 / 0.1` 116190 / 117337, `SG_TICKS 5`
112533, adding SZ 116944. At the earlier EMA-60 s base: `EMA 60 s` 118180 (with `TAKE_COOLDOWN_US` 25 k and
75 k identical to it — a flat plateau), `OPPQ_LO 70` 118025, `SG_BOTH 0` 113680, `SG_TICKS 3` 109139.
The whole plateau is 116–118.5 k, so the frozen point is not a knife-edge.

Marginal contribution at the frozen point (leave-one-out, `final_remote.jsonl`):

| Removed | Total | Loss vs 118521 |
| --- | ---: | ---: |
| shock guard | 110104 | −8417 |
| MBO term | 114961 | −3560 |
| take engine | 115258 | −3263 |
| inventory sizing | never included (SZ hurt in every combination) | — |

Frozen file run alone with no parameters: **118521** (28816 / 26851 / 19153 / 22723 / 20978), penalty 250,
run `20261107T213926783667Z-3d8a3af09cdd`. That is +7392 over the best single mechanism (111129) and
+14948 over the EDGE2 reference, so on the HB5 line the mechanisms were substantially additive.

### 3b. IFJ (`strategy_ifj.py`) — target 173027

| Config | Total | Δ vs IFJ | Folds above the 173027 folds | Penalty |
| --- | ---: | ---: | --- | ---: |
| parity, all ports off | **173027** ✓ | 0 | 0 | 250 |
| shock guard 4 t / 2 s / both sides (the HB5 best) | 172745 | −282 | 4 | 250 |
| shock guard 4 t / 2 s / run-over side only | 172908 | −119 | 3 | 250 |
| shock guard 7 t / 2 s / run-over side only | 173068 | +41 | 1 | 250 |
| shock guard 5 t / 2 s / both | 172669 | −358 | 2 | 250 |
| shock guard 4 t / 3 s and 5 s / both | 170657 / 167970 | −2370 / −5057 | 1 / 0 | 200 |
| shock guard 3 t / 2 s / both | 165648 | −7379 | 0 | 150 |
| shock guard trade-sweep trigger (`SG_LVLS 2`) | 124374 | −48653 | 0 | 50 |
| MBO 0.075 / 0.175 (EMA 120 s; 90 s and 60 s similar) | 163504 / 163492 / 163157 | ≈ −9700 | 0 | 250 |
| MBO halved 0.05 / 0.175, and 0.075 / 0.15 | 163980 / 165215 | −9000 / −7800 | 0 | 200–350 |
| MBO small 0.02 / 0.05 | 171304 | −1723 | 1 | 200 |
| shock guard + MBO (HB5 settings) | 163496 | −9531 | 0 | 250 |
| **FAIR_K 0.7 (passive-calibration input, for reference)** | **175129** | **+2102** | 4 | 250 |
| FAIR_K 0.7 + shock guard 7 t / 2 s / run-over side only | **175151** | +2124 | 4 | 250 |
| FAIR_K 0.7 + shock guard 4 t / 2 s / both | 175040 | +2013 | 4 | 250 |
| FAIR_K 0.7 + shock guard 5 t / 6 t / 2 s / run-over side only | 174838 / 174351 | +1811 / +1324 | 3 / 2 | 250 |
| FAIR_K 0.7 + MBO small 0.02 / 0.05 | 170657 | −370 | 0 | 200 |

**Do the gains add? No.** FAIR_K 0.7 reproduces exactly (175129, run `20261107T214834954458Z-d19ec6747e82`);
adding the shock guard moves it by +22 to −89 depending on the setting, i.e. within fold noise, and adding even
the small MBO term costs 4472. The reason is structural: IFJ already has a 2 s realized-volatility gate that
pulls all passive quotes (`VG_TH`/`VG_RED`), a jump sniper and a thin-depth pull, so a 1 s mid-jump cooldown is
mostly a subset of what it already does — and its fair value is built from the insert-price signal, which
correlates with the MBO queue-age/large-share terms, so re-weighting `fair` with them double-counts and costs
quote quality (the HB5 gain came from an HB25 forecast that sees neither).

Frozen `strategy_ifj.py` keeps **all ported constants off**, run alone: **173027** (31808 / 52505 / 40641 /
23242 / 24831), penalty 250, run `20261107T214619059371Z-0d6c3cec089f`. Recorded configs: 76 on the r2vol file,
41 on IFJ (budgets 120 / 60).

### 3c. Decision

- `strategy_stack.py`: the honest HB5-line result, frozen and reproducible (118521), but **archive** — PIVOT 2 made IFJ (173027) the baseline and it is 14506 above the stack.
- `strategy_ifj.py`: **archive**. Neither ported mechanism improves IFJ; keeping them default-off costs nothing and documents the negative result.
- For the team: the only measured IFJ improvement here is FAIR_K 0.6 → 0.7 (+2102, 4/5 folds better), which belongs to [passive-calibration](../r2-20261107-201000z-passive-calibration/README.md) and is reported there rather than promoted as a second candidate from this experiment. No arena submission.

## 3d. Limits

Single path, no statistical significance; every component setting and the FAIR_K grid were selected on the same
walk-forward folds. The r2vol stack total is therefore optimistic, and its per-fold pattern (fold 1 slightly
below the EDGE2 fold, folds 3–5 far above) shows the gain is concentrated in the later folds.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:15 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 21:16–21:20 | Padias / cerit/qwen3.8-flash-next / medium | Port shock guard, MBO term, take engine and inventory sizing onto the r2vol baseline; 8-config parity stage | exact parity on all six reference numbers (97133 / 103573 / 111129 / 106632 / 105568 / 105983 / 104233) |
| 2026-11-07 21:20–21:36 | Padias / cerit/qwen3.8-flash-next / medium | 2⁴ factorial (v1, then v2 with the frozen take-engine settings and the latest MBO weights), 17-config neighbourhood, leave-one-out | best SG+MBO+TE 118521 (5/5 positive, penalty 250); SZ hurts in every combination; plateau 116–118.5 k; contributions SG −8417, MBO −3560, TE −3263 |
| 2026-11-07 21:33–21:38 | Padias / cerit/qwen3.8-flash-next / medium | CAL2 passive-calibration port (10 configs) | parity still exact, but the port alone gives 96973 vs its 107169 source number and it lowers the stack (116183) → excluded, default off |
| 2026-11-07 21:39 | Padias / cerit/qwen3.8-flash-next / medium | Freeze r2vol stack defaults, run alone | 118521 (28816 / 26851 / 19153 / 22723 / 20978), penalty 250, run 20261107T213926783667Z-3d8a3af09cdd |
| 2026-11-07 21:40–21:50 (PIVOT 2) | Padias / cerit/qwen3.8-flash-next / medium | Port shock guard + MBO onto IFJ (`strategy_ifj.py`), 41 configs: parity, each alone, neighbours, and FAIR_K 0.7 with/without them | parity 173027 exact; shock guard −282…+41 (noise), MBO −1723…−9700, trade-sweep trigger catastrophic (124374); gains do **not** add on top of FAIR_K 0.7 (175151 vs 175129) → archive, IFJ defaults kept at IFJ parity |
