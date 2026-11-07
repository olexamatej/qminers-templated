# D1 proxy-label validation: does market-only touch toxicity stand in for OUR passive fills?

Adversarial pre-interpretation check for campaign `r2-20261107-203000z-toxicity-model` (D1 TOX, hypothesis revision 2 with 8th feature `s2`).
Reviewer: Dominik Huml / claude-opus-5-5 / high (review sub-agent). Diagnostic only: no `experiment.py run`, no registration,
validation/test not opened. Data: R2 train only, nothing read at or beyond 3600000000 µs. Markouts are 1 s mid markouts, **not PnL**.

## Verdict: PARTLY valid

- **The label is valid as a row-level measurement** (measured). Our actual 1 s markout and the proxy label of the same market row agree: Pearson 0.995 and Spearman 0.971 across 3982 of 4153 passive maker fills. 92.9 % of lots fill at the prior touch `a_{k-1}`/`b_{k-1}`. The first trade of every hit is at the prior touch (100 %), and the online-minus-pure markout mid difference is 0.0007 tick/lot.
- **The D1 model does not rank our actual fills** (measured, F4–F5 out of fit). Pooled Spearman with realized toxicity is +0.002 to +0.040 for the model and +0.01 to +0.03 for pv10. Every 90 % block-bootstrap CI for (full8 − pv10) contains 0, except one: on the inside-spread and behind fills described below, the model ranks **worse** than pv10.
- The model's skill on proxy events in F4–F5 (Spearman 0.100) sits mostly in **events we were not filled on** (0.112 vs 0.049 on events TSL0 filled). This is consistent with a selection effect (interpretation): the policy is already absent from the toxicity the proxy can predict.

## Key numbers (F4–F5, refit policies, our passive maker fills, 1 s markout tick/lot, + = maker loss)

Fills come from the lead's refit logs `/home/dev/.t3/r2-refit-logs-20261107/{tsl0,vol21}-f{4,5}/fills.csv`. They are byte-equal on (t, side, price, qty, kind, inv_before) to this worktree's replays, which reproduce the WF fold PnLs exactly: TSL0 11446/17365 and VOL21 9823/18123. Model: weighted ridge fitted on proxy events with `t_k+1s < 2700000016`, 22 235 events.

| Policy, group (pooled F4+F5) | fills / lots | mean tox | ρ full8 | ρ full7 | ρ pv10 | ρ VOL21 flag | 90 % CI ρ(full8)−ρ(pv10) |
|---|---|---:|---:|---:|---:|---:|---|
| TSL0 all passive | 2235 / 145887 | −0.142 | +0.002 | +0.018 | +0.030 | +0.024 | [−0.082, +0.024] |
| TSL0 increase | 723 / 23603 | +0.159 | +0.048 | +0.063 | +0.057 | +0.063 | [−0.106, +0.091] |
| TSL0 reduce/flip | 1512 / 122284 | −0.200 | −0.019 | −0.003 | +0.015 | +0.003 | [−0.092, +0.024] |
| **TSL0 spread==1 at touch** | 1849 / 121209 | −0.211 | +0.022 | +0.020 | +0.010 | −0.006 | [−0.041, +0.063] |
| TSL0 spread1 touch, reduce/flip | 1250 / 101067 | −0.239 | +0.001 | −0.002 | +0.004 | −0.025 | [−0.067, +0.061] |
| TSL0 spread1 touch, increase | 599 / 20142 | −0.074 | +0.071 | +0.071 | +0.019 | +0.032 | [−0.059, +0.159] |
| TSL0 not spread1-touch (improve/behind/spread≥2) | 386 / 24678 | +0.200 | **−0.111** | −0.041 | +0.089 | +0.079 | **[−0.330, −0.060]** |
| **VOL21 spread==1 at touch** | 1623 / 107538 | −0.192 | +0.040 | +0.038 | +0.009 | −0.018 | [−0.026, +0.088] |
| VOL21 not spread1-touch | 295 / 19415 | +0.066 | **−0.142** | −0.086 | +0.075 | +0.011 | **[−0.405, −0.007]** |

Per-fold rows, decile tables, matched-lot selections and the VOL21 policy groups are in `proxy_label_validation.json` (`fill_eval`).

- **Spread==1 touch fills only** (the lead's requested split, i.e. beyond the spread≥2 and improve-inside effect): there is **no ranking**. Decile means of model-predicted toxicity are flat for TSL0 (−0.12 to −0.33) and for VOL21. On TSL0 in F4–F5, fills that VOL21 flags were *less* toxic than unflagged ones: −0.332 vs −0.196.
- Matched-lot selection: take the top-k fills by score with the same lots as the VOL21 flag. On TSL0, the model-selected set has mean toxicity −0.213, while VOL21/pv10 has −0.006. Neither set is toxic, and the CI of the difference is [−0.46, +0.25].
- Inventory role alone separates 1 s toxicity more than any feature: increase +0.159 vs reduce/flip −0.200 (TSL0). By design, role is not a D1 feature. This is a 1 s markout, not PnL; VOL_SIDE PnL results point the other way.

## Most dangerous design flaw: the label prices the fill at the market touch, but our risky fills are not there

`y = mid(t+1s) − a_{k-1}` folds the half-spread into the target. In the prefix, the weighted mean of y by spread at k−1 is +0.04, +0.43, +0.22 and −0.27 for spreads 1, 2, 3 and 4. So `spr`, `s2` and `lq` (standardized coefficients −0.18, +0.20, −0.17) learn "spread-capture at the touch". At spread ≥ 2, HB5-family policies quote **inside** the spread, and those improve fills are the most toxic population we have (TSL0 +0.975, VOL21 +0.724 tick/lot). The model scores them as low toxicity (mean prediction −0.11 / −0.18, against +0.23 / +0.14 for spread≥2 touch fills). This gives an inverted ranking on non-spread1-touch fills, with a CI excluding 0. Some fills (171 of 4153) have no proxy counterpart at all: the aggressor crosses only our inside quote and would not trade in the market-only tape.

Interpretation: if TOX beats VOL21 in WF, it is unlikely to come from toxicity ranking of our fills, given ≈0 rank skill at 1 s. It would more plausibly come from (a) more widening, (b) one-sided/directional widening, or (c) longer-horizon effects. The concurrent EDGE2/MAX_IMPROVE0 results attack the same inside-spread population directly.

## Alignment checks (measured)

| Check | Result |
|---|---|
| Callback granularity | 29 586 hit events in [0, 3600 s). First trade at the prior touch: 100 % (ask and bid). No callbacks have both bv>0 and sv>0. 11.7 % of events sweep beyond the prior touch and carry 26 % of hit volume, valued at `a_{k-1}` for all lots. Clip ±5 affects 4.7 % of labels. |
| 5 ms latency | 81.9 % of label events arrive < 5 ms after callback k−1 (median gap 1.9 ms), so the k−1 state is mostly not actionable. With features from the last callback ≤ t−5 ms, proxy OOS ρ goes 0.100 → 0.0975, and fill ρ is unchanged. The current features are slow, so this is not a leak today; any fast queue feature would be. |
| Own-order influence | Market-only touch inside our replay vs the pure replay at the same timestamp: price differs on 1.5–2.0 % of callbacks, touch **queue** on 47–54 % (our fills absorb aggressor volume). At fills: TOX flag offline vs online disagreement 1.8 %, ρ(offline pred, online pred) 0.970. The VOL21 flag from offline pv10 vs the strategy's own `vsum` disagrees on 1.6 %. |
| Matched-activation τ | p_vol = 0.280 on prefix label events, τ = 0.237 (not degenerate). It is **not matched where it matters**: in F4–F5 events, TOX 21.7 % vs VOL21 14.8 %. In F4–F5 time, TOX is on 18.7 % (ask side) and 18.1 % (bid side): any side 34.3 %, both sides only 2.4 %. VOL21 is on 13.0 % (both sides). So TOX-A widens **1.41×** VOL21's side-time and is about 93 % one-sided. The event-based p_vol (0.28) also differs from the prefix time share (18.7 %, Luna3). |
| Ridge | α = 1 on raw volume weights equals OLS (max coefficient difference 1.2e−6), so there is no shrinkage. Coefficients are unstable across expanding prefixes (pv10 0.06–0.17, sm10 0.02–0.18). `spr`/`s2` are collinear with opposite signs. |
| pv10 on proxy | ρ = −0.023 on F4–F5 proxy events, and ≈0 on our fills. Consistent with the Sol2 F5 FAIL. |

## Ways online and offline can diverge or leak (attack list)

1. **Fit population ≠ decision population** (flaw above): trade-conditional at-touch market events vs our quotes, often inside the spread. The label is right for the touch but wrong for the price we actually quote.
2. **hb25 cache ends at the last training cutoff.** If τ, p_vol, standardization or the clip are computed on all of `market.npy` rather than the fold prefix, folds 1–3 see F4–F5 data. The fit mask must apply to all of them, not only the regression rows.
3. **`ltc` units**: hb25 `tsl` is log1p(**ms**) while D1 specifies seconds. Reusing `features.npy` column 17 offline while computing seconds online (or the reverse) silently shifts the score.
4. **`lq` online** is the market-only queue inside our own replay, which differs from the fitted pure-replay queue on ~50 % of callbacks. There is a systematic bias whenever we are filled at the touch.
5. **`fimb` online** counts `taker_owner=='market'` trades including hits on us. Matched volume differs from the pure replay when our resting quote absorbs an aggressive limit that would otherwise rest.
6. **Fold warm-up**: each WF fold starts with empty online state (10 s windows, last-mid-change anchor), while offline labels use full history. This is a small mismatch for the first 10 s of each fold.
7. **Latency**: features at k−1 are not actionable for 82 % of events. This is harmless for slow features and a leak for fast ones.
8. **Matched activation is matched on label events, not on time or sides**, so a TOX-vs-VOL21 comparison also changes the amount and the one-sidedness of widening.
9. **Policy feedback**: widening changes which fills occur (VOL21 cut flagged lots to 2–3 %). Offline fill evaluation on TSL0 fills can't show the post-widening population.

## Proposed distinguishing test (register before reading TOX WF results)

Use the TSL0 refit fills from F1–F5 (refit logs exist) and run two offline arms with zero replays:

- **Arm 1:** an **adverse-move label** `s·(mid(t+1s) − mid_{k-1})`, fitted on spread==1 events only, scoring only spread==1 touch fills.
- **Arm 2:** the current proxy.

Pass only if ρ(model) − ρ(pv10) on our spread1 touch fills has a 90 % block-CI > 0 in at least F4 and F5 separately. If both fail, a TOX WF win must be attributed to amount, one-sidedness or horizon, not toxicity ranking.

To separate those in WF, add two controls with τ chosen to match **per-side time share** on prefix callbacks:

- **TOX-time:** the same model, with τ matched on per-side time share instead of label events.
- **DIR control:** widen the side indicated by `fimb`/`sm10` sign only, with the same per-side time share.

If TOX ≈ DIR, the effect is directional skew rather than toxicity selection.

## Gaps

- Only the 1 s horizon was measured (5 s/30 s not computed).
- Spearman is unweighted per fill; decile means are lot-weighted.
- F4–F5 only, about 1000 passive fills per policy-fold. Five folds and an exposed tape make this development evidence, not confirmation.
- The Luna2 fill-role outputs (68532229) are fixed-weight F2/F3 only (no refit cohort), so only their role definitions were reused; Luna3 regime shares are cited as context.

## Files

| File | What it does |
|---|---|
| `proxy_market.py` | Market-only Observer rows plus trade-price extremes, [0, 3600 s). |
| `proxy_replay.py` | F4/F5 refit replay with order IDs, online touch and vsum. Asserts that PnL equals the WF record. |
| `proxy_validate.py` | All tables above. |
| `proxy_label_validation.json` | Full numbers. |

Raw caches are in `logs/toxval/` (gitignored). Python: the toxicity-model venv, native backend, cwd outside the worktree.
