# Round 2 organizer submission — 2026-11-07 21:18:23 UTC

- Requested explicitly by the user ("can you submit pls"). Submitted by LufyCZ / claude-opus-5-5 / xhigh via `submit_strategy.py`.
- Arena evaluation ID: `175d5a58-6e7b-48dd-bab4-d80b95b9c872` (response in `submit_response.json`; exit 0). Check the dashboard for the result before any retry; it counts toward the 10 Round 2 submissions.
- File: `ifj_submit_r2.py`, a byte copy of the working `strategy.py` at submission time, SHA-256 prefix `e5e5fe0247820c6b0b02`, 22810 bytes. Imports are limited to math, simulator.models and simulator.strategy.
- Configuration: stage-2 walk-forward winner (MAX_IMPROVE 0, EDGE2 0.5, VG_WIN_US 2 s, VG_TH 1.5, PULL_TH 0.6, EDGE1 0.15, FAIR_K 0.6, TAKE_TH 0.4, TAKE_COOL_US 50 ms) plus TAKE_TH_G 0.1 (lower take margin while volatility-gated). Forecast coefficients are the H = 0.5 s OLS fit on R2 [0, 1350) s (`results/fit_v1.json`); there was no refit on more data.
- Evidence:
  - Runner walk-forward config `s4_TKG0.1` (`results/stage4.jsonl`): 171682, 5/5 positive folds, penalty 250 (baseline HB5-R2-VOL 97133).
  - Local continuous full tape (user-requested): 469088, penalty 917, 12741 fills / 1.32M lots, all ten 10-minute blocks positive (`results/full/working_e5e5fe02_full.json`).
  - The committed HEAD 7959787 with the stage-2 parameters only gave 432116 on the full tape.
- Limits: the full tape includes [3600, 6000), which was explored and excluded from selection, so it is not holdout evidence. The private tape is unseen.
