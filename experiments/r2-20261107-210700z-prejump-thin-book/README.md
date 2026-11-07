# r2-20261107-210700z-prejump-thin-book — Pre-jump thin-book side gate on HB5-R2vol

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r2-20261107-210700z-prejump-thin-book / 2 |
| Člen tímu / model / reasoning effort | Dominik Huml / claude-opus-5-5 / medium |
| Vetva | `experiments/r2-20261107-210700z-prejump-thin-book` |
| Vytvorené | 2026-11-07 21:07 UTC (registration before any measurement in this experiment) |
| Parent a zdroje | [HB5 volatility extension (Lufy)](../r2-20261107-202500z-hb5-vol-extension/README.md); jump statistics from [R2 market anatomy](../r2-20261107-202500z-market-anatomy/README.md) (`tails.json`: 27 single-event midpoint changes ≥10 ticks = 67.4 % of event squared variation; median spread after = 9, only 10/27 with a trade) |
| Baseline | `strategies/hybrid_mm_hb5_r2vol.py`, SHA-256 `1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c` (= `hb5_vol.py` with VG_PULL_ALL, VG_WIN 10 s, VG_TH 1.5, MAX_POS 100); runner WF 97133, remeasured on the identical runner plan |
| Experimentálny kód | `experiments/r2-20261107-210700z-prejump-thin-book/` (tools + generated variants); none promoted |

## 1. Hypotéza

**If** HB5-R2vol withdraws the passive quote on a side whose visible liquidity is thin (small touch quantity / few touch orders / small depth within 5 ticks) **before** that side empties, **then** expanding walk-forward PnL improves over HB5-R2vol, **because** large single-event price dislocations on R2 are mostly book holes (one side's touch vanishes and the next level is far away). A resting user quote on that thin side is the last liquidity and gets filled just before or during the dislocation. Lufy's 10 s realized-volatility gate reacts only after midpoint variance has already accumulated, so it cannot protect the first fill of a hole.

- Prediction target (diagnostic stage): occurrence of a side dislocation within a horizon after a decision time that is ≥5 ms before the event (send/cancel latency). Side dislocation: ask rises by ≥J ticks in one market event (ask-side hole), or bid falls by ≥J ticks (bid-side hole), on consecutive two-sided events; J ∈ {3, 5, 10}.
- Change vs baseline: one mechanism, a per-side thin-book quote withdrawal (flags default off = byte-equivalent behavior to the baseline).
- Success criteria, fixed now:
  - Stage 1 (diagnostic, gate to stage 2): a causal per-side rule evaluated at t_event − 5 ms captures ≥30 % of J≥5 side dislocations while being active on that side ≤10 % of two-sided time (lift ≥3), and ≥30 % of the captured events occur while Lufy's vol gate (10 s RMS > 1.5) is off. Otherwise the side gate is unlikely to add to the vol gate; archive or reformulate.
  - Stage 2 (trading): best configuration beats HB5-R2vol on the runner walk-forward by ≥3 % and ≥2000 total, with ≥3/5 paired fold wins and total penalty ≤ baseline + 2000; adjacent threshold settings keep ≥50 % of the improvement. A random same-time-share withdrawal control is run for the selected configuration to separate information from mere participation reduction.
- Data and access: Round 2 train only, `[67, 3600000000)` µs of dataset `88ff641e…`. Diagnostic uses the existing verified train-only market extraction `market.npy` SHA-256 `7eb40e6868d569f6a64ca53638256e194dcc00abe59a19cdf6d09f4a9838a665` (anatomy experiment). The whole R2 tape is already explored by parents; this experiment uses no validation/check/full-tape measurement.
- Protocol: runner expanding WF (5 folds, initial fraction 0.375, HB25 refit per fold). Budget ≤ 40 runner configurations. All recorded.

## 2. Čo funguje a ako to funguje

Navrhnutý, zatiaľ neoverený. Per-side thin test on every public callback from the visible snapshot: `thin_side = touch_qty ≤ TG_Q or touch_orders ≤ TG_N or depth5 ≤ TG_D5`; when thin, no passive quote on that side (existing order cancelled); optional hold `TG_HOLD_US`. Takes unchanged.

## 3. Výsledky po spustení

not run

## Resume and fixed diagnostic specification (before measurement)

2026-11-07 21:12 UTC: continued by Dominik Huml / **gpt-6.1-sol / high** after provider rate limit. Original author attribution above is preserved. Checkout is `experiments/r2-20261107-210700z-prejump-thin-book` at `b214b3ed`; only this draft existed, with no candidate upload, diagnostic code or result. Existing external jobs are left untouched. Prior `/status` timeouts are transport observations, not failed evaluations.

Stage 1 uses these fixed, non-fitted thresholds: touch quantity ≤ {5, 10, 25, 50, 100}; touch order count ≤ {1, 2, 3}; depth within 5 ticks ≤ {25, 50, 100, 250, 500}. Each singleton rule and the OR combinations `(Q,N,D5)` = {(10,1,50), (25,1,100), (50,1,250), (25,2,100), (50,2,250)} are evaluated. Zero disables a component. All 18 rules are retained, including failures. No extra threshold search follows this diagnostic.

For each ask-up/bid-down jump, take the last completed market snapshot at or before `jump_time - 5000 us`. Skip missing-sided antecedents. The rule's participation is the duration-weighted share of valid two-sided time on each side and pooled across both sides. To avoid a pooled denominator hiding an overactive side, each side must meet the 10% ceiling. A capture requires the corresponding side's rule to be active. Overlap with the incumbent uses the exact event-midpoint variance formula over `(t - 10 s, t]`, carrying the last valid midpoint across one-sided snapshots, threshold >1.5; the analytical market-only gate can differ from a strategy-perturbed book. Report raw counts for J={3,5,10}, the complete train and the five scored walk-forward windows. Stage-1 selection follows the registered full-train J=5 criterion, with evaluation-window counts disclosed separately; these are development diagnostics, not independent confirmation or PnL.

Verification rule / risk / method / observable result: future rows cannot affect past thin/volatility signals; 5ms lookup must not use a post-decision snapshot; time shares must use elapsed time. Exercise small hand-calculated event tapes, duplicate timestamps, missing sides and prefix invariance, and independently recompute the real artifact's counts. No trading benefit is claimed from diagnostic lift.
