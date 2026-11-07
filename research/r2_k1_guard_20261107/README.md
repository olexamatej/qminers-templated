# K1 + Opus D post-take unwind guard

Attribution: Dominik Huml / gpt-6.1-sol / low. Implementation worker, 2026-11-07.
Parent: `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/r2-20261107-193000z-information-first/variants/tsl0_noimp_noflip.py`.
Definition: L/research/r2_opus_d_edge2_20261107/PREREG.md and variants/d_g2.py.
Source SHA-256: `a055a2a75fdcd251ea7ca4471ffcee8f6100387f368515ca802c178deef26f91`.

## Hypothesis and mechanism

Prepare K1 + G for the lead's later evaluation; no profitability claim or promotion.
GUARD_US = 2_000_000; 0 disables. Last own `_TAKE` fill timestamp and sign are
recorded exactly as in Opus D. At spread >=2 and elapsed < GUARD_US, set the
opposite passive target to zero. Existing `_side` cancels outstanding quotes.
No inventory-sign condition, no change to IOC, emergency unwind, coefficients,
execution limits, or other K1 parameters. Diff is only flag, two state fields,
fill tracking and target suppression; see k1_guard.diff.

## Verification results

Requested bounded historical F2 replay only, NOT a new WF run: R2 train
[1800000032,2250000024) us, prefix reconstruction by native simulator,
fold-2 fit from run 20261107T183344112005Z-a7af836057c5. No refitting.
Native backend asserted. Settings: depth 20, latency 5ms, max position 100,
max potential position 1000, breach penalty 10000/second. Account reset per run.

- K1 versus GUARD_US=0: exact complete result equality AND exact ordered private
  fill-event equality. PnL **661.79**, fills **1235**, volume **109006**,
  private fill events **1981**. Full evidence in verification.json.
- The requested 662.00 is a rounded README number. Historical authoritative
  `experiments/runs/20261107T203857195521Z-9384d1d9921f/folds/2/result.json`
  has **661.79**, and the entire result matches exactly.
- 18 synthetic actual callback/_side/send-boundary cases passed: both take
  directions, spreads 1/2/3, elapsed 0/1999999/2000000 us. Guarded cases
  cancel the resting opposite quote and send no new opposite passive order;
  hence those new orders cannot produce passive fills. Spread 1 and expiry
  leave the existing quote intact. A supplied late fill for the old quote
  is processed correctly, explicitly demonstrating the cancellation exception.
- This is a synthetic send/cancel check, not an active-guard tape fill audit.
  Previously sent orders can fill before cancellation activates (5ms). This
  includes pre-take orders, and potentially orders sent after take while spread
  was 1 before it widened; exact Opus D semantics do not eliminate these.
- Active-guard PnL and five-fold WF deliberately not measured. Only R2 train used.

Reproduce from this worktree:

```sh
PYTHONPATH=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first PYTHONDONTWRITEBYTECODE=1 \
/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/.venv/bin/python research/r2_k1_guard_20261107/verify.py
```

The verification script reads L only and writes verification.json here. Data SHA-256
`88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4` verified; fit SHA-256 `be7c3e0dddf57c33772761db4645d452bee6dd34e33de3c95920783c708a8842`.
No source worktree edits, submission, catalog/runtime changes or merge.
