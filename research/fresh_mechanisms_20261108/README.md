# Fresh execution/regime mechanisms against C003 — offline diagnostics

Member / model / effort: LufyCZ / claude-opus-5-5 / high. 2026-11-08. **Train only** (`logs/oracle_patterns/train.csv`,
rows with t < 3600 s); C003 state per callback from the continuous train replay in
`logs/oracle_patterns/c003_state.npz` (another session's recording, read only). Offline numbers are in-sample
descriptions; only the walk-forward screens in the linked experiments count as evidence.

## Reproduce

```bash
uv run python research/fresh_mechanisms_20261108/cb_arrays.py          # logs/fresh_cb.npz (per-row book/trade arrays)
uv run python research/fresh_mechanisms_20261108/latent_demand.py      # 1. unfilled market IOC demand
uv run python research/fresh_mechanisms_20261108/gated_spread_edge.py 0.5   # 2. gated spread >= 2 blind spot
uv run python research/fresh_mechanisms_20261108/gated_passive_touch.py     # 3. gated passive at the touch
uv run python research/fresh_mechanisms_20261108/gate_timing_edge.py        # 4. take edge vs gate onset/exit
uv run python research/fresh_mechanisms_20261108/onset_features.py          # 5. which observable leads onset
uv run python research/fresh_mechanisms_20261108/record_shadow.py           # shadow C003 (no orders) -> logs/fresh_shadow_state.npz
uv run python research/fresh_mechanisms_20261108/self_impact.py             # 6. own-impact contamination of features
uv run python research/fresh_mechanisms_20261108/channel_regime.py          # 7. fills by channel x regime, markouts to 30 s
uv run python research/fresh_mechanisms_20261108/take_hold_decay.py         # 8. do held take positions decay?
uv run python research/fresh_mechanisms_20261108/calm_reversion.py          # 9. slow calm reversion
uv run python research/fresh_mechanisms_20261108/passive_slow_drift.py      # 9. ... and its concentration
uv run python research/fresh_mechanisms_20261108/gap_onset.py               # 11. order-ID gaps as forecast timing
uv run python research/fresh_mechanisms_20261108/gap_actions.py             # 12. gap x regime x spread action edges
```

[book_replay.py](book_replay.py) is a minimal FIFO replay used only for these diagnostics.

## Findings

1. **Latent IOC demand is not a new source of fills** ([latent_demand.py](latent_demand.py)). Unfilled market-IOC
   residuals are 350k lots at the opposite touch, where C003 already sits in calm (maker markout +0.10/+0.31/+0.11
   ticks/lot at 0/0.1/1 s). Deeper residuals (limit ≥ touch+1, 395k lots) are adverse after 100 ms (−0.62, −0.27 at
   1 s). Non-marketable IOCs inside the spread are rare (538, 77k lots; +0.05 at 1 s). No trading test.
2. **C003 is frozen for 42% of gated time (spread ≥ 2), and that is correct** ([gated_spread_edge.py](gated_spread_edge.py)).
   Gated callbacks: 1070 s of 3600 s; spread ≥ 2 in 42% of them (7% in calm). With |pred+fv| > .5 an IOC at the
   opposite touch earns +1.78 ticks/lot at 1 s at spread 1, −0.11 at spread 2, and loses heavily at ≥ 3. A passive bid
   one tick inside the spread fills 59% and earns −0.27 at 1 s. `TAKE_S1` and `VG_PULL_ALL` should stay.
3. **Gated passive quotes at the touch on the forecast side are adversely selected** ([gated_passive_touch.py](gated_passive_touch.py)).
   Queue-aware fill approximation, 300 ms life. For |pred+fv| > .5 the IOC earns +1.74 at 1 s; the passive quote fills
   27% and earns +0.02; the IOC on the samples where the passive would fill earns −1.00 and +2.77 where it would not.
   Weaker forecasts are worse. No trading test.
4. **Gate onset is late; exit is not** ([gate_timing_edge.py](gate_timing_edge.py)). Calm callbacks at spread 1 with
   |pred+fv| > .5: IOC edge at 1 s is +6.07 ticks/lot within 0.5 s before C003's gate onset (n 159), +3.55 at 0.5–1 s
   (n 120), +0.56 at 1–2 s, against +0.04 in ordinary calm (n 21,380). After exit it is −0.08 (< 1 s) and +0.08 (1–3 s).
5. **Short-window realized vol leads the onset** ([onset_features.py](onset_features.py)). AUC for onset within 1 s
   (design [0,1350) / rest): 1 s RV .936/.864, 0.5 s RV .870/.839, 5 s RV (C003's own) .899/.842. Precision stays low
   (≈ .3 in the top 1%). On the design prefix only, 0.5 s RV > 2.0 occupies 1.8% of calm time and precedes 14/18
   onsets (median lead 0.8 s); 1 s RV > 2.0 occupies 0.8% (12/18, 0.6 s). These set the experiment's thresholds.

6. **Own-impact contamination of C003's features is negligible** ([record_shadow.py](record_shadow.py),
   [self_impact.py](self_impact.py)). Our takes deplete the touch and the tape never reacts, so C003's mid-change
   features and 5 s RV partly see our own impact. Against a shadow C003 that sends no orders: gated time 1071 vs 1074 s,
   disagreement 10.4 s of 3600; time-weighted |Δpred| .021; after own take fills, the take-signed Δpred is +.056 at 2 ms,
   +.023 at 10 ms and ≈ 0 by 50 ms. No trading test.
7. **No channel is a net loser** ([channel_regime.py](channel_regime.py)). Markout-PnL at 1 s: calm takes +67.5k
   (134k lots), gated takes +184.8k (167k lots), calm passive +46.8k (288k lots).
8. **C003 rarely holds a take's position beyond 5 s** ([take_hold_decay.py](take_hold_decay.py)): 24 of 880 calm and
   19 of 1213 gated take events keep |inv| ≥ 50 in the take direction for 5 s. The negative 30 s take markouts do not
   describe actual holding, so an exit timer is the already-failed inventory release.
9. **Slow (30 s) calm reversion is not robust** ([calm_reversion.py](calm_reversion.py), [passive_slow_drift.py](passive_slow_drift.py)).
   Past-30 s vs next-30 s correlation is ≈ −.3 in each train third, but with few independent samples. The calm passive
   fills' +132k 30 s markout comes from fills with a gate onset within 30 s (+76k in the first third alone). Outside
   those windows the 5→30 s drift per lot is +.25/−.10/+.06 by third. No trading test.
10. **Deliberate over-band excursions remain negative on these numbers.** Even at gated |pred+fv| > 1 the IOC edge is
    +.13 ticks/lot at 0.1 s and +1.56 at 0.5 s after entry crossing. A 900-lot excursion must also pay the exit crossing
    and sweep slippage (≥ 1 tick/lot) against 1000–5000 penalty for 0.1–0.5 s. Consistent with the oracle study's
    conclusion; not tested.

11. **A revealed order-ID gap marks when C003's forecast pays** ([gap_onset.py](gap_onset.py)). An unseen market
    insert (non-trading IOC, or insert beyond 20 ticks) is revealed when a higher ID appears in a snapshot or trade.
    Reveals within 5 ms after a market trade are dropped. That leaves 30.9 reveals/min; a 100 ms window arms 2.9% of
    calm time. Calm, spread 1, |pred+fv| > .5, IOC edge at 1 s: gap within 100 ms only +0.99 (n 922; thirds
    +.81/+1.30/+.95, pre-onset share .02); fast RV > 2 only +0.69; both +5.86 (n 57); neither +0.03 (n 23,872).
    Gaps also raise P(gate onset within 1 s) from 1.1% to 10.8%. Unlike the prior gap studies (jump alarm,
    directionless pull, size-up), this uses the gap only as a timing signal for C003's own directional forecast.
12. **Gap × regime × spread** ([gap_actions.py](gap_actions.py)). IOC edge at 1 s, |pred+fv| > .5, with vs without a
    gap in the last 100 ms: gated spread 1 +3.77 vs +1.52; gated spread 2 +0.90 (n 135) vs −0.18; calm spread 2 +0.67
    (n 69) vs −0.62. (The "adverse-side passive" column is −IOC by construction and carries no extra information.)

Walk-forward tests:
[r3-20261108-042502z-gap-armed-takes](../../experiments/r3-20261108-042502z-gap-armed-takes/README.md)
(+9.04%, t 1.90, markout-PnL t 2.14 at 5 s, delayed placebo −1.30%; pending, strongest lead) and
[r3-20261108-042843z-gap-spread2-takes](../../experiments/r3-20261108-042843z-gap-spread2-takes/README.md)
(+0.49%, t 1.03; delayed placebo −1.63%, t −2.42; archived).

Walk-forward test of 4–5: [r3-20261108-041427z-fast-onset-takes](../../experiments/r3-20261108-041427z-fast-onset-takes/README.md)
(+7.6%, t 1.59, 5/5 folds positive, concentrated in two jumps; pending).
