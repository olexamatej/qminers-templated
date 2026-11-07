# K1 + EDGE2 at spread >= 3

Implementation worker: Dominik Huml / gpt-6.1-sol / low.

Hypothesis: the spread >=3 passive-edge mechanism from Opus D may combine with K1
(`tsl0_noimp_noflip.py`). This handoff implements the combination; it does not
measure its profitability or run WF. The parent's positive results are prior
research evidence, not evidence for this combination.

`k1_e2s3.py` copies K1 and changes exactly two source locations (see
`strategy.diff`): `EDGE2_S3 = 1.5` and conditional edge selection. Spread 2 keeps
EDGE2 0.5; spread >=3 uses the flag's value. None or 0 disables the override.
Spread 1 retains EDGE and K1's inventory-dependent edge overrides.

Verification uses the read-only lead worktree, its Python and native simulator,
Round 2 CSV SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4,
and only train window [1800000032,2250000024) microseconds. Fit COEF/INTERCEPT
come from `20261107T183344112005Z-a7af836057c5/folds/2/fit.json`.
The simulator reconstructs the prefix book and starts a cold strategy/account at
the window boundary; depth 20, latency 5 ms, limits 100/1000, penalty 10000/s.

Run from this worktree:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first /home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/.venv/bin/python research/r2_k1_e2s3_20261107/verify.py
```

The check executes the actual AST edge expression for spreads 1,2,3,5 with flags
None,0,1.5,2.0 (16 cases), asserts the exact two-location source diff, then replays
baseline and both disabled settings. Full result dictionaries match exactly:
PnL 661.79; 1235 filled order IDs; traded volume 109006; inventory 100;
penalty 125.21. The user's 662.00 reference differs by 0.21. The historical K1
refit F2 result `20261107T203857195521Z-9384d1d9921f/folds/2/result.json`
also records 661.79 and matches the reproduced full result exactly.

See `verification.json` for source/data/fit hashes, per-case results and complete
simulation results; `verification.log` contains run output. These are bounded
implementation checks, not a new expanding-WF evaluation. No validation/test,
submission, promotion, or lead-worktree changes were performed. Activated
candidate profitability remains unmeasured for the lead to evaluate.
