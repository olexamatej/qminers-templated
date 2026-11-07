# EDGE2 matched-volume placebo — frozen before measurement

Dominik Huml / gpt-6.1-sol / low. 2026-11-07.

User-authorized diagnostic window replay; L is read-only. Parent: L/research/r2_opus_d_edge2_20261107/{PREREG.md,README.md}, decisive proposed test. Output isolated in this worktree; no main merge or submission.

Hypothesis: EDGE2 selects valuable fills beyond reducing passive participation.
Base L/experiments/r2-20261107-193000z-information-first/variants/hb5_tsl0.py; A tsl0_e2.py. Delta A fixed +22923.

p*=0.70 FROZEN, selected solely from prior Opus D seed-0 observation: 28951 passive spread>=2 lots (target 27810 ±5%, [26419.5,29200.5]). No new calibration PnL examined. User explicitly permits calibration from Opus D data. No retuning after seeds 1–10.

Exact hash ((block*2654435761)+12345+seed*97531) % 2**32; block=floor(now_us/1000000). Both passive quote permissions disabled at spread>=2 when hash/2**32 < p*. Seeds 1 through 10, all retained. Other d_base diagnostics disabled.

Five expanding train-only scored windows, refit coef/intercept from L/experiments/runs/20261107T183344112005Z-a7af836057c5/folds/k/fit.json assigned strategy.COEF/INTERCEPT. Reset account per fold and prefix reconstruct book using native simulator window API. Data SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Windows [1350000041,1800000032), [1800000032,2250000024), [2250000024,2700000016), [2700000016,3150000008), [3150000008,3600000000). No validation/test.

PASS: delta A >= max placebo delta AND delta A - median placebo delta >=5000. FAIL: delta A <= median placebo delta. Otherwise inconclusive. Volume matching is frozen-calibration criterion; report realized seed volumes without seed rejection or retuning.

Verification: native backend assertion; TSL0 replay rounded cents = [18230.16,-16090.17,546.53,11446.00,17365.00]. Passive lots counted from private fill callback, order kind<8 and last callback a1-b1>=2, same definition as Opus D instrumentation. Compare instrumented/plain complete result for baseline folds to establish neutrality. Save full result, source/fit hashes, windows and timing per replay. Four workers initially, max eight; observe uptime; global process visibility limited by sandbox PID namespace.

Results: not run.
