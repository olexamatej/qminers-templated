# Fill feedback: 98 remote configurations completed

The new mechanism produces a small measured gain, but **none of the 96 new variants passes the predeclared improvement rule**. Archive this search; retain the implementation and exact best observation for a separately registered confirmation if desired. Lukáš's volatility-gated model remains the research reference. No active-policy change or organizer submission.

The unchanged volatility-gated baseline reproduced **97133.00**, including all five historical parent folds. Best feedback variant earns **98180.00**, delta **1047.00 (+1.08%)**. It wins 3/5 paired folds, all five accounts are profitable, max sampled fold drawdown is unchanged at 4750, and penalties decline from 250 to 200. These pass every registered check except profit magnitude: the 5% hurdle is 101989.65. After 96 configurations, a 1.08% best-observed gain on one exposed tape is insufficient for promotion.

## Exact best observation

- Horizon 1 second, EW memory8000 lots, gain0.25, apply surcharge to both sides.
- The feedback learner sees only matured intended-quote fill-to-mid marks; no IOC or emergency fills enter its state.
- [Exact candidate observation and all acceptance flags](best-observation.json); [frozen source](uploads/fill-h1000-n8000-g25-s0.py); [original remote response](../runs/20261107T205333163970Z-12901b094497/remote-response.json).
- This source's default constructor contains its tested parameters. The shared strategy.py defaults have FB_GAIN=0 and preserve the parent.

| Fold | Volatility baseline | Feedback best | Delta |
| --- | ---: | ---: | ---: |
| 1 | 29014.00 | 29289.00 | +275.00 |
| 2 | 25885.00 | 25885.00 | +0.00 |
| 3 | 13601.00 | 13342.00 | -259.00 |
| 4 | 13091.00 | 13980.00 | +889.00 |
| 5 | 15542.00 | 15684.00 | +142.00 |

## What the whole search shows

All **98 configurations / 490 native remote folds** completed, including both controls. 22/96 new variants beat baseline nominally. Median new-policy PnL is 95129.00; worst is 45671.00 (fill-h3000-n500-g200-s0). The highest results come from restrained adjustments and longer averaging memory. Strong penalties on both sides often sacrifice too much queue/spread capture; excluding inventory-reducing quotes largely avoids the worst damage. These are observed PnL patterns, not directly measured causal fill-markout attribution.

The 0.25/1/3-second horizon cohorts have median PnL 96738 / 95546 / 92810. Stronger, longer-horizon corrections are generally detrimental in this suite. Do not infer significance or universal causal superiority from this single-path grid.

[Full 98-policy screen](screen.json), [all immutable upload parameters/hashes](manifest.json), [job/run mapping](remote-jobs.json), [disabled-copy parity](parity.json), [comparison provenance boundary](comparison-provenance.json). Every folded metric and PnL-curve hash in the disabled copy equals the baseline. Six focused tests cover feature identity, maturity timing, as-of endpoints, side signs, evidence threshold, edge cap, reduction scope, bounded queue and private-fill accounting.

## Evidence and limits

Five default expanding train-only reset accounts with per-prefix HB25 OLS fits. Whole public Round2 was previously exposed. No new continuous/full replay, validation, test or submission was run. The parent's **232308.75 continuous full-tape** result is a different protocol and was read as existing evidence only; it is not compared numerically to these 37.5-minute walk-forward sums.

All economic experiments ran on the remote upload service. Exported native backend, engine settings, scored windows, aggregate/fold totals and uploaded source hashes were checked. Original worker environment/source/fit receipts and curve bytes remain remotely retained but unavailable through the upload API. Central request.json records are clearly marked client receipts and raw response/outcome bytes are preserved. Standard experiment.py compare cannot certify these incomplete receipts, as recorded in comparison-provenance.json. No local source/environment assumption is represented as remotely verified.

Together with the preceding [directional-efficiency search](../../archive/round2/experiments/r2-20261107-204000z-directional-efficiency/RESULTS.md), this session completes **187 configurations / 935 remote native folds** across two new mechanisms. Neither family satisfies its acceptance rule. There is no selected-candidate repeat because no candidate qualifies; this follows the preregistered budget.

[Interactive chart of both experiment grids](results.html) · [source/remote checks and 13 passing unit tests](verification.json). Local optional native compilation was attempted but this host has no cc compiler; this did not affect the 935 economic folds, all of which ran remotely and report the native backend. No local economic replay was substituted.
