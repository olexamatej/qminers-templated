# Directional-efficiency controller: completed remote results

All **89 configurations / 445 native remote folds** completed. No candidate satisfies the predeclared acceptance rule. Archive the controller; no active strategy change or submission.

The primary IOC-all baseline earned **29032.03**. Best new directional variant (`dir-w3-m4-e20-f0`) earned **29242.00**, a gain of **209.97 / 0.72%**, below the required 5%. Maximum fold sampled drawdown rose from **3170 to 4451 (+40.4%)**, also failing the rule. It wins 3/5 pairs and is positive in all five accounts, with zero penalty. These strengths do not override the failed profit and risk criteria. Best symmetric cap is 28010; generic exposure reduction does not improve the primary baseline either.

The accounting-only control earns 26399 with zero penalty. The best directional policy beats this control by 2843, but its combined signal/accounting policy still fails against the actual IOC-all baseline. This distinction avoids presenting the stricter reservation change as a proven alpha improvement. The disabled-controller source exactly matches every IOC-all fold metric and all five PnL-curve hashes. Seven focused unit checks pass.

[Full screen and acceptance flags](screen.json), [frozen 89-configuration manifest](manifest.json), [remote job/run mapping](remote-jobs.json), [parity](parity.json), [standard comparison provenance limitation](comparison-provenance.json). Per-run central folders contain raw API responses, original outcome metrics, exact uploaded bytes and explicitly labelled client receipts. Native backend, returned engine settings, scored boundaries and PnL aggregates matched across all 445 folds. The API does not export original worker provenance, coefficient/purge receipts or curves, so this is a verified exported-fields screen rather than a complete source/environment compatibility certification. The standard compare path was attempted and cannot certify these client receipts.

| Policy | PnL | Max fold sampled DD | Penalty | Paired wins | Positive folds |
| --- | ---: | ---: | ---: | ---: | ---: |
| original | 9994.64 | 45488 | 1009.36 | 3/5 | 3/5 |
| reference | 27174.00 | 10738 | 100.00 | 3/5 | 4/5 |
| ioc-all | 29032.03 | 3170 | 538.97 | 0/5 | 5/5 |
| accounting | 26399.00 | 4802 | 0.00 | 3/5 | 5/5 |
| dir-w3-m4-e20-f0 | 29242.00 | 4451 | 0.00 | 3/5 | 5/5 |
| sym-w1-m4 | 28010.00 | 3729 | 0.00 | 3/5 | 5/5 |

These figures sum five reset 450-second accounts inside locked Round 2 train. The HB25 forecast is fit on each training prefix. Earlier fixed-weight 41820 results and continuous full-tape totals are different protocols. Whole Round 2 is already exposed development data; no independent-generalization claim.

## New stronger baseline discovered during this campaign

At the user's request, fetched origin/main at 20:48 UTC and found Lukáš's [volatility-gated HB5-R2](../r2-20261107-202500z-hb5-vol-extension/README.md), published after this campaign's initial pull. It reports **97133 on the same expanding benchmark** and **232308.75 on a continuous full-tape replay**; those are separate measures. This campaign's 29k controller is not competitive with that new benchmark. Its raw report records a user-authorized arena submission with outcome pending; this campaign does not submit or select it. Follow-up work should use that candidate as the baseline and freshly remeasure it on the same remote API.
