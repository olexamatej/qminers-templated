# r2-20261107-215000z-ifj-regime-params — Volatility-regime-conditioned quoting and take parameters on IFJ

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
| ID / round | r2-20261107-215000z-ifj-regime-params / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-215000z-ifj-regime-params` |
| Created | 2026-11-07 21:50 UTC |
| Parents | [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ baseline and its 845-configuration parameter sweep); related, not duplicated: [ifj-reload-and-mbo-v2](../r2-20261107-213100z-ifj-reload-and-mbo-v2/README.md) |
| Baseline | [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py) (IFJ, TAKE_SLIP_TH 1.5): remote runner walk-forward 173027 (31808 / 52505 / 40641 / 23242 / 24831; penalty 250; run `20261107T213727609488Z-e844eec82313`) |
| Experimental code | `experiments/r2-20261107-215000z-ifj-regime-params/strategy_ifj.py` on the experiment branch |
| Decision | **promote-candidate**: frozen defaults `RV_TH 1.05` + `PULL_TH_E 0.35` give remote walk-forward **175141** (+2114 over the 173027 baseline), 4/5 folds above the baseline folds, penalty 250, and every neighbouring setting also above 173027. Only the elevated-regime pull threshold contributed; the fair-skew and edge overrides are provably inactive and the take-margin override is harmful. Promotion into `strategies/insert_fair_mm.py` and any submission remain the team lead's call. |

## 1. Hypothesis

IFJ uses one set of FAIR_K / PULL_TH / TAKE_TH for all non-gated time, and a separate take margin (TAKE_TH_G) only while its 2 s volatility gate is on. Earlier Round 2 work found passive fills turn adverse well before the gate threshold (5 s markout sign flips around 2.5 ticks of 30 s trailing vol), while calm periods are profitable. **If** IFJ uses a second parameter set (FAIR_K_E, PULL_TH_E, TAKE_TH_E, EDGE1_E) when a slower causal volatility measure (e.g. 30 s realized vol) is elevated but the 2 s gate is off, **then** remote walk-forward PnL improves, because the strategy can be more defensive in elevated regimes and keep the tuned calm-regime behaviour.

- Success criterion: remote walk-forward above 173027 with ≥ 4/5 folds above the baseline folds, penalty ≤ 2250, and neighbouring settings also above 173027.
- Protocol: remote upload runner (`experiment.py run`, 5 expanding folds inside Round 2 train). IFJ's forecast coefficients are literals fitted on [0, 1350) s only, so all scored folds are out-of-sample for them; this experiment does not refit them. All-off parity must reproduce 173027. ≤ 60 configurations, all recorded. Validation and test are not opened.

## 2. Mechanism

As implemented in [strategy_ifj.py](strategy_ifj.py) (an `strategies/insert_fair_mm.py` copy; `COEF`, `INTERCEPT` and every feature definition are untouched):

- `_vol` keeps a second realized-variance queue `rv_t/rv_v` over `RV_WIN_US = 30_000_000` µs of mid changes, with the same running-sum/window pointers and list compaction as the 2 s gate, so `rvol = sqrt(sum(d²) · 1e6 / RV_WIN_US)` is in the same ticks/√s units as `vol`.
- Regime flag at the end of `_vol`: `elev = RV_TH > 0 and rvol > RV_TH and not gated` — by construction disjoint from the 2 s gate, so the gate keeps its own `TAKE_TH_G` behaviour.
- The quoting path uses `fk = FAIR_K_E`, `pull = PULL_TH_E`, `e1 = EDGE1_E` when `elev` and the constant is not `None` (`fair = mid + fk·pred`, `edge = e1` on a 1-tick spread, `buy = 0` when `pred < -pull`, `sell = 0` when `pred > pull`); the take path uses `tm = TAKE_TH_E` while elevated. Calm-regime and gated behaviour are byte-for-byte the IFJ behaviour, and `RV_TH = 0` skips the second queue entirely.
- `stats()` reports `elev_frac` (elevated callbacks / all callbacks) and the current `rvol` for the sanity check.

Frozen defaults: `RV_WIN_US = 30_000_000`, `RV_TH = 1.05`, `PULL_TH_E = 0.35`, `FAIR_K_E = None`, `TAKE_TH_E = None`, `EDGE1_E = None`.

## 3. Results

**Regime-fraction sanity check.** The runner exposes no per-callback logs (it returns only totals and folds), so the fraction was measured offline with [tools/rv_fraction.py](tools/rv_fraction.py): a reconstruction of the strategy's own mid path over train `[67, 3600)` s of `data/round2.csv` (visible resting orders only, IOC excluded, no trade-driven mid moves) replaying both variance windows. The 2 s gate covers **18.2 %** of callbacks; the elevated regime covers **33.8 %** at `RV_TH 1.05` (41.6 % at 1.0, 28.4 % at 1.1, 20.7 % at 1.2, 14.0 % at 1.5, 11.5 % at 2.0; slow-vol median 1.04). That is well under 50 % and only about twice the gate's share; the smooth sweep gradient below shows the result is not an always-on flag.

**Verification.** `params {}` on the all-off file (`RV_TH = 0`) reproduced the baseline exactly: **173027**, folds 31808 / 52505 / 40641 / 23242 / 24831, penalty 250, run `20261107T215139820824Z-11bb2cdd6aa0` ([sweep/parity_remote.jsonl](sweep/parity_remote.jsonl)) — the mechanism is genuinely off in that state.

**Sweep.** 78 recorded configurations (28 + 20 + 10 + 18 in [sweep/stage1](sweep/stage1_remote.jsonl), [stage2](sweep/stage2_remote.jsonl), [stage3](sweep/stage3_remote.jsonl), [stage4](sweep/stage4_remote.jsonl), plus parity and frozen runs). **Protocol deviation: this is 18 over the ≤ 60 budget** — stages 3 and 4 re-covered the winner neighbourhood and re-tested second overrides on the winner. All ran on the same remote runner walk-forward (5 expanding folds inside Round 2 train, fresh account per fold).

Selection rule: maximum total with ≥ 4/5 folds above the baseline folds, penalty ≤ 2250, and neighbours also above 173027. Distinct parameter sets, ranked (folds in k; `w` = folds above the corresponding baseline fold):

| Name | Params | Total | Δ | Folds (k) | w | Pen |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| **frozen** | RV_TH 1.05, PULL_TH_E 0.35 | **175141** | **+2114** | 32.7 / 52.7 / 40.4 / 23.6 / 25.7 | 4/5 | 250 |
| s4_best_fairk1.0 | frozen + FAIR_K_E 1.0 | 175141 | +2114 | identical to frozen | 4/5 | 250 |
| s4_best_edge0.05 | frozen + EDGE1_E 0.05 | 175141 | +2114 | identical to frozen | 4/5 | 250 |
| s4_rv1p05_p0.3 | RV_TH 1.05, PULL_TH_E 0.3 | 174887 | +1860 | 32.8 / 52.4 / 40.4 / 23.5 / 25.7 | 3/5 | 250 |
| s2_pull0.35_rv1p0 | RV_TH 1.0, PULL_TH_E 0.35 | 174884 | +1857 | 32.8 / 52.8 / 40.2 / 23.6 / 25.4 | 4/5 | 250 |
| s4_best_edge0.3 | frozen + EDGE1_E 0.3 | 174831 | +1804 | 32.6 / 52.7 / 40.4 / 23.5 / 25.6 | 4/5 | 250 |
| s3_pull0.32_rv1p0 | RV_TH 1.0, PULL_TH_E 0.32 | 174827 | +1800 | 32.9 / 52.7 / 40.4 / 23.5 / 25.4 | 4/5 | 250 |
| s1_pull0.3_rv1p0 | RV_TH 1.0, PULL_TH_E 0.3 | 174642 | +1615 | 32.9 / 52.4 / 40.3 / 23.5 / 25.5 | 3/5 | 250 |
| s3_p0.35_edge0.3 | RV_TH 1.0, PULL_TH_E 0.35, EDGE1_E 0.3 | 174585 | +1558 | 32.7 / 52.8 / 40.2 / 23.5 / 25.3 | 4/5 | 250 |
| s4_best_take0.3 | frozen + TAKE_TH_E 0.3 | 174550 | +1523 | 32.8 / 53.2 / 40.3 / 23.1 / 25.2 | 3/5 | 412 |
| s3_p0.35_take0.5 | RV_TH 1.0, PULL_TH_E 0.35, TAKE_TH_E 0.5 | 174330 | +1303 | 33.2 / 51.5 / 40.6 / 23.3 / 25.6 | 3/5 | 250 |
| s3_p0.35_fairk1.2 | RV_TH 1.0, PULL_TH_E 0.35, FAIR_K_E 1.2 | 174146 | +1119 | 32.9 / 52.4 / 40.3 / 22.9 / 25.7 | 2/5 | 250 |
| s3_pull0.38_rv1p0 | RV_TH 1.0, PULL_TH_E 0.38 | 174139 | +1112 | 32.4 / 52.9 / 40.4 / 23.6 / 24.9 | 4/5 | 250 |
| s3_pull0.35_rv1p1 | RV_TH 1.1, PULL_TH_E 0.35 | 174131 | +1104 | 32.7 / 52.4 / 40.4 / 23.6 / 24.9 | 3/5 | 250 |
| s4_best_take0.5 | frozen + TAKE_TH_E 0.5 | 173906 | +879 | 32.9 / 51.5 / 40.8 / 23.4 / 25.4 | 4/5 | 250 |
| s4_rv0p95_p0.35 | RV_TH 0.95, PULL_TH_E 0.35 | 173784 | +757 | 32.8 / 52.5 / 39.8 / 23.5 / 25.2 | 3/5 | 250 |
| s4_rv1p05_p0.4 | RV_TH 1.05, PULL_TH_E 0.4 | 173700 | +673 | 31.8 / 52.8 / 40.5 / 23.3 / 25.4 | 3/5 | 250 |
| s3_pull0.35_rv1p2 | RV_TH 1.2, PULL_TH_E 0.35 | 173474 | +447 | 32.7 / 52.4 / 40.4 / 23.7 / 24.3 | 2/5 | 250 |
| s2_pull0.4_rv1p0 | RV_TH 1.0, PULL_TH_E 0.4 | 173355 | +328 | 31.7 / 52.8 / 40.3 / 23.3 / 25.3 | 3/5 | 250 |
| s2_pull0.5_rv1p0 | RV_TH 1.0, PULL_TH_E 0.5 | 173078 | +51 | 31.6 / 53.0 / 40.4 / 23.3 / 24.7 | 2/5 | 250 |
| parity_off | everything off | 173027 | 0 | 31.8 / 52.5 / 40.6 / 23.2 / 24.8 | 0/5 | 250 |
| s1_fairk0.0/0.3_rv1.0–1.5 (6) | FAIR_K_E alone | 173017 | −10 | 31.7 / 52.5 / 40.6 / 23.3 / 24.8 | 2/5 | 250 |
| s2_edge0.05_rv1p0 | EDGE1_E 0.05 alone | 173017 | −10 | same as above | 2/5 | 250 |
| s2_pull0.4_rv0p9 | RV_TH 0.9, PULL_TH_E 0.4 | 172966 | −61 | 32.0 / 52.7 / 40.0 / 23.2 / 25.0 | 3/5 | 150 |
| s1_fairk0.0/0.3_rv2.0 (2) | FAIR_K_E alone, rare regime | 172928 | −99 | 31.8 / 52.5 / 40.6 / 23.2 / 24.8 | 1/5 | 250 |
| s1_pull0.9_rv* (4) | PULL_TH_E 0.9 (wider pull) | 172834–172916 | −111…−193 | near baseline | ≤2/5 | 250 |
| s4_rv1p1_p0.4 | RV_TH 1.1, PULL_TH_E 0.4 | 172796 | −231 | 31.8 / 52.6 / 40.5 / 23.3 / 24.6 | 2/5 | 250 |
| s1_pull0.3_rv2p0 | RV_TH 2.0, PULL_TH_E 0.3 | 172698 | −329 | 32.3 / 52.3 / 40.3 / 23.6 / 24.3 | 2/5 | 250 |
| s4_rv0p95_p0.4 | RV_TH 0.95, PULL_TH_E 0.4 | 172621 | −406 | 31.7 / 52.5 / 39.8 / 23.7 / 25.0 | 2/5 | 250 |
| s2_pull0.4_rv1p2 | RV_TH 1.2, PULL_TH_E 0.4 | 172466 | −561 | 31.8 / 52.5 / 40.5 / 23.3 / 24.4 | 1/5 | 250 |
| s3_pull0.42_rv1p0 | RV_TH 1.0, PULL_TH_E 0.42 | 172345 | −682 | 31.7 / 52.7 / 40.2 / 23.2 / 24.6 | 1/5 | 250 |
| s3_pull0.35_rv0p9 | RV_TH 0.9, PULL_TH_E 0.35 | 172304 | −723 | 32.3 / 52.5 / 39.8 / 23.0 / 24.7 | 2/5 | 200 |
| s2_pull0.15_rv1p0 | RV_TH 1.0, PULL_TH_E 0.15 | 172295 | −732 | 32.1 / 51.7 / 39.9 / 22.6 / 26.0 | 2/5 | 250 |
| s2_pull0.2_rv1p2 | RV_TH 1.2, PULL_TH_E 0.2 | 171628 | −1399 | 32.0 / 51.8 / 40.6 / 22.9 / 24.3 | 1/5 | 250 |
| s2_p0.3_take0.2 | RV_TH 1.0, PULL_TH_E 0.3, TAKE_TH_E 0.2 | 171389 | −1638 | 32.2 / 52.3 / 39.7 / 22.8 / 24.5 | 1/5 | 500 |
| s2_pull0.3_rv0p9 | RV_TH 0.9, PULL_TH_E 0.3 | 171249 | −1778 | 32.0 / 52.1 / 39.7 / 22.9 / 24.5 | 1/5 | 300 |
| s1_take0.8/1.5_rv* (8) | TAKE_TH_E 0.8 / 1.5 alone | 169149–171121 | −1906…−3878 | below baseline | ≤2/5 | 250 |
| s2_p0.25_take0.2 | RV_TH 1.0, PULL_TH_E 0.25, TAKE_TH_E 0.2 | 170974 | −2053 | 31.7 / 52.2 / 39.3 / 22.3 / 25.5 | 1/5 | 400 |
| s1_edge0.4/0.8_rv* (4) | EDGE1_E 0.4 / 0.8 alone | 167199–170591 | −2436…−5828 | 0/5 wins | 0/5 | 250 |
| s2_take0.2_rv1p0 | TAKE_TH_E 0.2 alone | 168535 | −4492 | 31.3 / 52.3 / 38.8 / 22.2 / 23.9 | 0/5 | 600 |
| s2_pull0.2_rv0p9 | RV_TH 0.9, PULL_TH_E 0.2 | 167922 | −5105 | 32.0 / 51.0 / 39.8 / 21.5 / 23.7 | 1/5 | 150 |
| s2_p0.3_take0.0 | TAKE_TH_E 0.0 (no elevated takes) | 157800 | −15227 | 30.4 / 50.8 / 37.1 / 18.1 / 21.5 | 0/5 | 480 |

Selected configuration (frozen defaults, file run alone with `params {}`): **175141**, folds 32737 / 52697 / 40354 / 23647 / 25706, per-fold penalties 50 / 100 / 50 / 0 / 50 = 250, 5/5 positive folds, run `20261107T220854832368Z-649312852ea9` ([sweep/frozen_remote.jsonl](sweep/frozen_remote.jsonl)), source SHA-256 `b7d0d1217fa64348dd373699b5b805e66768318d84121ad0d75198e272e0d741`.

**What the mechanism buys.** The whole gain is the tighter pull threshold while slow volatility is elevated: the strategy quotes at the same prices but quits the side its forecast opposes earlier (0.35 instead of 0.6 ticks of prediction). It is a ridge, not a spike: `PULL_TH_E` 0.3 / 0.32 / 0.35 / 0.38 / 0.4 / 0.42 at `RV_TH 1.0` gives +1615 / +1800 / +1857 / +1112 / +328 / −682, and `RV_TH` 0.95 / 1.0 / 1.05 / 1.1 / 1.2 at `PULL_TH_E 0.35` gives +757 / +1857 / +2114 / +1104 / +447. Fold 3 (the longest fold) is the only one consistently below its baseline (40354 vs 40641), which is why the fold-win count is 4/5 and not 5/5.

**Inactive and harmful overrides.** `FAIR_K_E` 0.0 / 0.3 / 1.0 and `EDGE1_E` 0.05 change *nothing* (byte-identical fold PnLs with and without them, both alone and on top of the winner): with `MAX_IMPROVE 0` and `MAX_DEPTH 2` the touch-clipped quote prices are insensitive to a fair-value shift of a few tenths of a tick, consistent with the parent's failed wide-quoting ablations (only `EDGE1_E` ≥ 0.3, which actually moves the integer quote, changes anything, and it costs −2.4k…−5.8k). `TAKE_TH_E` loses in both directions (0.3 → +1523 with penalty 412 and 3/5 folds, 0.5 → +879, 0.8 / 1.5 → −1.9k…−3.9k, 0.0 → −15.2k), so elevated-regime fills must keep the calm 0.6-tick margin: the gated-take edge survives a slow-vol spike, and switching the takes off inside it is what hurts.

**Not established:** private-tape behaviour, statistical significance on a single path, and any other `RV_WIN_US` (only 30 s was tested). No validation or test segment was opened and nothing was submitted to the arena.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:50 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 21:51 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | All-off parity verification of the modified file | 173027 exactly (31808 / 52505 / 40641 / 23242 / 24831, penalty 250), run `20261107T215139820824Z-11bb2cdd6aa0` |
| 2026-11-07 21:55 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Offline slow-vol calibration on train (runner exposes no per-callback logs) | elevated 41.6 % at RV_TH 1.0, 33.8 % at 1.05, 20.7 % at 1.2 (2 s gate 18.2 %) |
| 2026-11-07 21:58 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Stage 1, 28 remote configs: RV_TH × one override at a time | only PULL_TH_E helps (+1615 at RV_TH 1.0 / 0.3); TAKE_TH_E −1.9k…−3.9k, EDGE1_E 0.4/0.8 −2.4k…−5.8k, FAIR_K_E inactive |
| 2026-11-07 22:02 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Stage 2, 20 configs: PULL_TH_E refinement, RV_TH neighbours, second-override combinations | 174884 at RV_TH 1.0 / PULL_TH_E 0.35 (4/5 folds); lower pull and any TAKE_TH_E degrade |
| 2026-11-07 22:05 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Stage 3, 10 configs: winner neighbourhood | **175141** at RV_TH 1.05 / PULL_TH_E 0.35; neighbours RV_TH 1.0 / 1.1 and PULL_TH_E 0.3 / 0.32 / 0.38 all above 173027 |
| 2026-11-07 22:07 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Stage 4, 18 configs: 4×3 RV_TH × PULL_TH_E grid plus second overrides on the winner | nothing beat the selection; FAIR_K_E 0.3/1.0 and EDGE1_E 0.05 provably inactive (identical folds) |
| 2026-11-07 22:09 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Frozen defaults, file run alone with `params {}` | 175141 (32737 / 52697 / 40354 / 23647 / 25706), penalty 250, run `20261107T220854832368Z-649312852ea9` |
