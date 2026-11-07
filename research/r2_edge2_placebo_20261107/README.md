# EDGE2 matched-volume placebo

Dominik Huml / gpt-6.1-sol / low. R2 train, five expanding refit window replays. p*=0.70 frozen in preregistration commit c41973b9 before measurement, based on prior seed-0 volume 28951. No tuning on measured seeds. Hypothesis and mechanism: EDGE2 selection adds value beyond reduced participation; placebo withdraws both passive quotes in seeded 1s blocks at spread≥2.

**Verdict: FAIL.** Fixed ΔA +22923; placebo median +25812.34, max +25812.34; ΔA−median -2889.34. A replay sum 54420.87, TSL0 31497.52 (actual unrounded Δ 22923.35).

| Seed | F1 | F2 | F3 | F4 | F5 | Δ vs TSL0 | S≥2 pasivní loty |
|---|---:|---:|---:|---:|---:|---:|---:|
| base | 18230.16 | -16090.17 | 546.53 | 11446.00 | 17365.00 | +0.00 | 89858 |
| A | 19707.00 | -2158.00 | 7534.87 | 13454.00 | 15883.00 | +22923.35 | 27810 |
| seed1 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed2 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed3 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed4 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed5 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed6 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed7 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed8 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed9 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |
| seed10 | 17630.66 | 2048.00 | 15693.28 | 9001.92 | 12936.00 | +25812.34 | 28951 |


Fold cells are absolute PnL; delta is five-fold sum minus TSL0. Full per-fold volumes are in table.csv and results/*.json. All ten seeds retained. Realized volume range 28951–28951; target [26419.5,29200.5]. No post-measurement volume matching or seed rejection. All measured seeds meet the volume tolerance. Crucial limitation: the prescribed seed offset is tiny relative to 2**32. Across seconds 1350–3599, seeds 1–10 give only three distinct masks; seeds 1–4 equal seed 0, seeds 5–7 differ only at second 2645, seeds 8–10 only at seconds 2584 and 2645. All ten yield identical PnL and volumes. These are not ten independent randomizations; the formal FAIL replicates essentially the original seed-0 result and does not establish a robust placebo distribution. See hash_diagnostic.json. No hash change or additional seed search was performed.

Verification: all five TSL0 folds equal requested WF cents; instrumented and plain complete result dictionaries agree in all five. Additional verification.json proves zero-pull placebo source equals TSL0 in all five folds and seed1 plain/instrumented full results agree in all five folds. TSL0 passive S≥2 lots 89858 and A 27810 reproduce Opus D. Native backend asserted on each replay; local accelerator built before runs. Data SHA verified, prefix book reconstruction with start_us/end_us and account reset per process; fit coef/intercept injected per fold. End timestamps asserted inside R2 train. Four concurrent workers; uptime observed near 9–11, global process count unavailable in sandbox PID namespace, so ≤12 across campaigns cannot be independently certified.

This is train-only mechanism evidence, not independent holdout or submission authorization. All reference files in L were read-only. Source identities, settings and full simulator results are retained in provenance.json/results. reproduce with run.py and summarize.py; no persistent verification target created. Checks: experiment.py catalog --check returned stale=[]; git diff --check passed. No promotion or merge to main performed by this implementation worker.
