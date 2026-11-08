# r1-20261107-153500z-ceiling-probes — Probes for a structural jump above HB3 (replay ghosts, sweep depth, queue bank, volatility edge, nonlinear forecast)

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
| ID / round | r1-20261107-153500z-ceiling-probes / Round 1 |
| Member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / unknown (not shown to the session; ask the user) |
| Branch | `experimne` (user worktree branch, shared with hybrid-mm) |
| Created / updated | 2026-11-07 15:35 UTC / 2026-11-07 16:20 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) HB3 `hybrid_mm_hb3.py` (SHA-256 `c3774aea…459307c`), 5-fold CV 578 080. Organizer slides (Round 1 "three typical moments": book depth concentrated in 2 levels, thin beyond; 93 % one-tick spread; leader 650 611 on the public backtest). Wiki `analyses/arena-queue-market-maker.md`. |
| Baseline | HB3 with every new flag off. [strategy.py](strategy.py) with defaults reproduces HB3 exactly (CV 578 080, same folds). |
| Experimental code | [strategy.py](strategy.py) (HB3 + `BANK_*`, `EDGE_V*` flags, default off); research scripts in [research/](research/) |

## 1. Hypothesis

The leader is about 12 % above HB3 on the same public tape. Parameter sweeps on HB3 now give ≤ 1–2 % per step, so a gap that size needs a structural mechanism. Each probe below was written down before its measurement, with its own falsification rule:

1. **Replay ghosts.** The tape does not react to us. Our maker fills leave tape orders in the book that were filled in reality ("ghosts"). If these push the replayed mid materially away from the no-trade mid, the gap is predictable and can be sniped. *Falsified if* the replayed mid differs from the no-trade mid by ≥ 1 tick less than 2 % of the time.
2. **Sweep overshoot.** The slides show liquidity concentrated in 2 levels, with the book thin beyond them. If takers often sweep ≥ 2 levels and the price reverts, resting orders deep in the book catch the overshoot. *Falsified if* sweeps ≥ 2 levels deep are rare (< 1 % of taker events).
3. **Queue bank.** Penalty applies only to filled inventory, the hard limit counts only resting orders up to 1 000, and modify-down keeps FIFO priority. So keep an aged reserve order one tick behind the touch that is not counted against the ±100 band. Shrink or promote it when its level becomes live. *Success:* 5-fold CV ≥ +2 % over HB3, at least 4/5 folds, penalty < 0.5 % of PnL.
4. **Volatility-scaled edge.** Adverse selection grows with short-term activity, so add edge when log 1 s traded volume is high. *Success:* the same CV rule.
5. **Nonlinear forecast.** If gradient-boosted trees on the same causal features (plus depletion-pressure features) beat linear R² by ≥ 0.02 out of fold, the forecast→PnL elasticity measured in hybrid-mm (each +0.01 R² ≈ +2–4 %) makes a distilled nonlinear forecast worth building.

Data and access: the full public Round 1 tape `362e8208…`, used on the user's explicit instruction ("use the full round1 data for testing as well"). It is split into 5 chronological 40-min folds, each cold-started with the book rebuilt from the prefix. Forecasts are the v3 leave-one-fold-out fits from hybrid-mm (`research/cv/v3_coef_cv_f{k}.json`). The test segment was already exposed for HB1–HB3, so none of this is holdout evidence.

## 2. What works and how

- **Ghost divergence** ([research/divergence.py](research/divergence.py)): runs the no-trade observer and HB3 on the same fold and compares market-only touches per callback.
- **Sweep depth** (inline analysis of the no-trade tape from `hybrid-mm/research/observe.py full`): depth = the deepest trade price per callback minus the touch before it.
- **Queue bank** (`BANK_Q`, `BANK_SAFE`, `BANK_NEW`, `BANK_FAR`, `BANK_PINNED`): a `_BANK` order at touch − 1 tick, excluded from `_side`/`_guard` band accounting. When its level becomes the touch, or the touch queue in front drops below `BANK_SAFE`, it is shrunk to the free band with `modify_order` (priority kept) and promoted, or cancelled if the main logic does not want that price.
- **Volatility edge** (`EDGE_V`, `EDGE_V0`): spread-1 edge += `EDGE_V` · max(0, log1p(1 s volume) − `EDGE_V0`).
- **CV runner**: [research/cv.py](research/cv.py) (reuses hybrid-mm `harness.py`/`cv_eval.py`, native engine, CLI competition settings).

## 3. Results

All numbers are 5-fold CV sums over the public tape on the native engine. Raw JSON lines are in `logs/ghost/` (local) and summarized here.

| Probe | Measurement | Verdict |
| --- | --- | --- |
| 1 Ghosts | Fold f1: replayed − no-trade mid has std 0.07 tick, ≥ 1 tick only 0.26 % of callbacks, max 1 tick; corr with our inventory 0.08 | **Rejected.** Our fills barely move the replay away from reality: ghost orders are diluted in ~900-lot queues and removed by tape cancels. Nothing to snipe. |
| 2 Sweep overshoot | 47 270 buy / 47 290 sell taker events; depth 1 tick: 4 317 / 4 301 (~9 %); depth 2: 28 / 23; depth ≥ 3: **0** | **Rejected** for deep orders. Takers never reach beyond touch + 1. By-product: a passive order filled at touch + 1 by a depth-1 sweep has 1 s markout of about +0.65 tick/lot, versus about 0.26 average for HB3 fills. This is why stepping one tick back works. |
| 3 Queue bank | HB3 578 080; bank 100 / safe 300 / new 500: 459 192 (−20.6 %, penalty 97 613, 1 148 unwinds); safe 500 / new 800: 505 647 (−12.5 %, penalty 57 616); `BANK_PINNED` identical (the band is almost always fully used) | **Rejected.** The reserve is hit by the same taker that depletes the touch, before the 5 ms shrink lands. Even with penalties added back, it is below HB3. |
| 4 Volatility edge | `EDGE_V` 0.1 @7.0: 570 957 (−1.2 %, 1/5); 0.2 @7.0: 555 114 (−4.0 %); 0.1 @6.5: 554 107 (−4.2 %) | **Rejected.** The extra edge only removes volume (2.22 M → 2.05–2.16 M lots). The forecast already prices activity. |
| 5 Nonlinear forecast | Linear LOFO R² (every 3rd callback, 60 s purge): base 25 features 0.1657; + depletion/size features 0.1693; + level 1–4 depth profile (size/count imbalance per level, peak centre, centre of mass) 0.1727. HistGradientBoosting on base + new: 0.1651 (below linear) | **Rejected** for nonlinear models. Depth features give +0.003–0.007 R², worth about +1 % by the hybrid-mm elasticity; not built yet. Touch order-count imbalance remains dominant (coefficient 1.54). |
| 6 Taker-size toxicity (analysis) | Passive markout per lot by taker size (1 s; 10 s similar): <20 lots +0.44, 20–60 +0.35, 60–150 +0.25, 150–300 +0.12, 300–600 −0.02, 600–1 200 −0.31, ≥1 200 −0.65…−0.74 | Fact used by probe 7 |
| 7 Touch cap (+ ladder) | `TOUCH_CAP` 100: 478 107 (−17.3 %); 50: 330 661 (−42.8 %); 50 with reducing side 200: 558 570 (−3.4 %); every `LADDER` variant −24…−40 % | **Rejected.** Volume falls faster than per-lot edge rises (cap 100: 1.74 M lots at 0.275/lot vs 2.22 M at 0.260). Under the binding ±100 band even the toxic marginal lot is net positive; throughput is the lever. |
| 8 Always-front bound (analysis) | Taker sequence replayed against a maker that is always first in the queue at both touches with the same ±100 band, no forecast: 4.47 M lots, 1 325k 1 s markout (+0.296/lot); with a 100-lot cap per taker 3.88 M / 1 133k | **Key fact.** HB3 reaches 2.22 M lots / 578k: the gap to the ceiling is queue position, not forecast or sizing. |
| 9 Spread-2 improvement | `EDGE2` 0.65: −2.5 %; 0.35: −2.8 %; 0.2: −10.6 %; 0.0: −27.5 %; asymmetric RED/INC −3.4…−22 % | **Rejected.** HB3's 0.5 is a sharp optimum; jumping inside the spread to get queue priority buys toxic fills. |
| 10 Missed-volume attribution (analysis, fold f2, [research/missed_volume.py](research/missed_volume.py)) | Aggressive lots at the touch: ours 437k, market 1.96 M (our share 18 %). Market lots by our state: band full (pinned) 527k; stepped back 154k; we were at the touch but queued behind 1.28 M. With 0 lots ahead we take 61 lots/event; with ≥ 600 ahead, 1.5 | **Key fact.** Two thirds of the missed volume comes while we are already at the touch but behind fresh market orders; a quarter comes while we are pinned. |
| 11 Size-split order flow forecast (v4) | Signed taker flow and counts split by taker size (< 60, 60–300, ≥ 300 lots) over 100 ms / 1 s / 10 s: 18 features added to v3. LOFO R² 0.1839 vs v3 0.1695 (+0.014, every fold). Small takers carry the information (flow coefficients 0.43–0.58 vs −0.06–0.13 for large). Online features match offline (corr 0.95–0.99, [research/fit_v4.py](research/fit_v4.py)). CV: v4 K 0.4 / K3 0.4: 582 762 (+0.81 %, 4/5); K 0.45 / K3 0.5: 584 516 (+1.11 %, 4/5); **v4 + `RET_H` 0.03: 588 073 (+1.73 %, 5/5)**; v4 + `RET_H` 0.06: 587 034 (+1.55 %, 5/5) | **Supported, small.** The forecast gain transfers to PnL far below the earlier elasticity: the new predictability is slow drift, not the imminent depletion that drives the step-back. Best combination is a candidate for HB4. Not frozen and not submitted. |
| 12 Extra band one tick back (`NEWBACK`) | If we already hold the touch, add further band at touch − 1 instead of the back of the touch queue: 0 / 300 / 800 lots threshold → −22.8 / −22.5 / −21.4 % (volume 2.22 M → 1.24 M) | **Rejected.** Back-of-queue touch orders reach the front quickly because market orders churn (~0.5 s lifetimes); they are not mainly depletion fills. |

### Conclusion

- Every structural mechanism that takes capacity off the touch (bank, cap, ladder, newback, volatility edge, earlier spread-2 improvement) loses 1–43 %. Under the ±100 band, PnL tracks volume at the touch.
- The ceiling of this market for a band-limited maker is far above the field. A maker that is always first in the queue would earn about 1.3 M; HB3 gets 43 % of that, and the 650 k leader about 49 %. The missing volume comes from being behind fresh market orders at the touch (65 %) and from being pinned at the band (27 %), not from the forecast.
- Replay artefacts (ghost liquidity, sweep overshoot) are too small to exploit on this tape.
- The only consistent gain is v4 (size-split flow forecast) + `RET_H` 0.03: +1.73 % on 5/5 folds (588 073). Freezing it as HB4 needs all-data v4 coefficients in a standalone file, a native/Python parity check and a runtime check. None of that is done yet.
