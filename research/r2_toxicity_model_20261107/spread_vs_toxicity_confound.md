# Is the VOL21 "toxicity" effect just the spread ≥ 2 / improve-inside effect?

Adversarial verifier for campaign `r2-20261107-203000z-toxicity-model` (D4 and the D1 baseline).
Run by Dominik Huml / `claude-opus-5-5` (review sub-agent of the lead; reasoning effort set by the lead's
delegation and not visible to the agent), 2026-11-07 ~20:35–21:05 UTC. Worktree
`/home/dev/.t3/worktrees/qminers-templated/t3-f4d7cdfd` from `bab68cf4`.

Scope: R2 train only (CSV `88ff641e…`, `[67, 3600000000)` µs). Expanding WF plan, 5 folds, init 0.375,
refit `hb25-ols-v1`, native engine. **No runner records were created**, no WF was registered or run,
and validation/test were not opened. Every number below comes from existing refit WF records or from
exact re-runs of their folds (PnL asserted equal to the record). R2 train is exposed and many variants
have already run on these same folds, so this is development evidence, not confirmation.

## Verdict

**Mostly yes, but not entirely.** Static spread ≥ 2 widening, which uses no volatility information,
reproduces about half of VOL21's gain over TSL0. That share is 57% inside the F2 episode that carries the
gain. The rest is volatility information. The spread == 1 part, which is pure toxicity with no spread
state, is about a third of the gain (+14.2k), and 81% of that third comes from F2. Stopping inside-spread
improvement (`MAX_IMPROVE 0`) is a **different** channel. It does not touch the F2 episode.

### Exact policy-ablation chain (realized WF PnL, refit; measurement)

Variant definitions (diffs checked in source):

- A `tsl0_e2.py`: TSL0 with `EDGE2 = 1.5` instead of 0.5. This is static widening at spread ≥ 2.
- B `tsl0_e2_vol21s1.py`: A plus VOL21 (+1 edge when the trailing 10 s Σ|Δmid| > 21) **only when spread == 1**.
- VOL21 `tsl0_vol21.py`: TSL0 plus the VOL flag at both spreads.

When the flag is on, VOL21 and B use identical edges: 0.15 + 1 at spread 1, and 0.5 + 1 = 1.5 at
spread ≥ 2. They differ **only** in flag-off spread ≥ 2 states, where VOL21 uses 0.5 and B uses 1.5.
Measured confirmation: inside the F2 episode (flag on throughout) B and VOL21 produce identical fills
and identical window PnL (+4544). The difference VOL21 − TSL0 therefore splits exactly into three steps:

| Step | What it isolates | F1 | F2 | F3 | F4 | F5 | Total | Share of +43,773.64 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A − TSL0 | static spread ≥ 2 widening, **no vol info** | +1,477 | +13,932 | +6,988 | +2,008 | −1,482 | **+22,923.35** | 52% |
| B − A | vol flag at **spread == 1** (toxicity only) | +518 | +11,589 | +3,480 | −508 | −843 | **+14,236.13** | 33% |
| VOL21 − B | vol gating of the spread ≥ 2 widening (no widening while calm) | +1,682 | +2,065 | +2,907 | −3,123 | +3,083 | **+6,614.16** | 15% |
| Σ = VOL21 − TSL0 | | +3,677 | +27,586 | +13,375 | −1,623 | +758 | 43,773.64 | |

Fold PnL: TSL0 `…856547763c07` [18230.16, −16090.17, 546.53, 11446, 17365]; A `…283e0ac760ad`
[19707, −2158, 7534.87, 13454, 15883]; B `…8c457a36963d` [20225, 9431, 11015, 12946, 15040];
VOL21 `…cacbe697918a` [21907.16, 11496, 13922, 9823, 18123]. Also: C − B = +14,485 (extra +1 at
spread ≥ 2 while flagged; C `…f4362ab1a83e`), with 11,765 of it in F2. MAX_IMPROVE 0 − TSL0 = +25,026.89
[−2,454, +4,483, +11,126, +8,197, +3,674] (`…54d732f88709`).

Caveats (interpretation):

- The chain order matters, because the steps interact. A different order would assign shares differently.
- Each step is a single path realization; the paths diverge within 11–28 s of fold start.
- The only step without F2 dominance is VOL21 − B: 4 of 5 folds positive, but only +6.6k, and F4 is −3.1k.
- The pure-toxicity step B − A is 81% F2 and negative in F4/F5. That matches Opus C's finding that the
  whole family shows no gain in F4–F5.

### F2 episode `[2040, 2160)` s of tape (realized PnL from `pnl.csv`; measurement)

| Policy | Window PnL | Gap closed vs TSL0 → VOL21 (+27,688) |
| --- | ---: | ---: |
| TSL0 | −23,144 | 0% |
| MAX_IMPROVE 0 | −18,255 | 18% |
| A (static EDGE2 1.5) | −7,474 | 57% |
| B = VOL21 (identical in the window) | +4,544 | 100% |
| C (A + VOL at both spreads) | +11,098 | 124% |

Mid-based decomposition of the window, from the instrumented re-runs:

| Policy | Edge at fill vs mid | Inventory MTM | Sum |
| --- | ---: | ---: | ---: |
| TSL0 | +28.4k | −32.7k | −4.3k |
| VOL21 | +22.5k | −3.7k | +18.8k |

VOL21's window advantage is therefore **inventory MTM, not better fill edge**:

- The mid rose 73 ticks (9868.5 → 9941.5).
- Callback-level inventory sign changes: 294 for TSL0 vs 123 for VOL21.
- Mean inventory aligned with the window's move: +5.2 vs +21.5.

The passive fills that VOL21 avoids are the ones that flip or short the book into the rise.
Whether that is "toxicity" or "trend" is the concurrent campaign's vol-vs-trend question; it is not
tested here.

### Passive-fill markouts by state at quote send (measurement; markouts are not realized PnL)

Avoided passive markout, candidate minus base. Units are tick·lots; + means the candidate loses less.

| Comparison | spread 1, flag, join | spread 1, flag, behind | spread ≥ 2, flag, join + improve | spread ≥ 2, flag, behind | flag off (all) | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| VOL21 − TSL0, 1 s | −10.3k | +8.6k | +87.2k | −14.5k | +1.0k | +72.1k |
| VOL21 − TSL0, 5 s | **+12.9k (15%)** | +10.4k | **+73.1k (84%)** | −14.3k | +4.9k | +87.0k |
| VOL21 − TSL0, F2 episode, 5 s | +11.7k (17%) | +5.7k | +54.2k | −2.8k | 0 | +68.8k |
| B − A, 5 s (vol flag at spread 1 over static widening) | +29.0k | +23.1k | −11.8k | −6.4k | +4.2k | +38.1k |
| C − A, 5 s | +36.0k | +17.8k | −11.1k | −0.1k | +4.4k | +47.0k |
| A − TSL0, 5 s | −15.7k | −14.3k | +84.9k | −8.1k | +15.1k | +62.0k |
| MAX_IMPROVE 0 − TSL0, 5 s | +0.1k | +2.0k | +1.5k | −0.9k | +6.6k | +9.3k |

Answer to "what share falls in spread == 1 touch fills":

- Against TSL0, spread == 1 join (touch) fills with the flag on carry **15% of the avoided 5 s markout
  loss, and none of the 1 s loss** (−10.3k).
- All spread == 1 flag-on fills together carry 27% (5 s) and about 0% (1 s).
- About 84% (5 s) and over 100% (1 s) sit in flag-on spread ≥ 2 join/improve quotes. Static EDGE2 1.5
  already removes that loss (A − TSL0: +84.9k in the same cells).

**Displacement.** Under A, the spread == 1 flag-on cells get *worse* than under TSL0 (−30k at 5 s).
The toxic flow that A dodges at spread ≥ 2 hits it a moment later at spread 1. Behind-touch fills at
spread 1 with the flag on run −3.65/lot (5 s) under A vs −1.50 under TSL0. The flag at spread 1 (B − A)
removes this displaced loss. Once static widening is in place, the remaining VOL value therefore lives
at spread 1 (B − A: +52k at 5 s in spread-1 flag cells), consistent with B − A = +14.2k realized.

Within-TSL0 per-lot markouts (1 s / 5 s; all folds):

| Spread, role | Flag on | Flag off |
| --- | --- | --- |
| Spread 1, join | +0.14 / −0.28 (42.5k lots) | +0.23 / +0.34 (195.5k lots) |
| Spread 1, behind | −1.12 / −1.50 | +0.05 / −0.20 |
| Spread ≥ 2, join | −1.68 / −2.07 | −0.03 / −0.39 |
| Spread ≥ 2, improve | −1.11 / −0.58 | −0.14 / −0.65 |

The flag separates good from bad fills inside each spread state. The worst cell is flag-on spread ≥ 2
join. That cell is **not** about improving: with improvement disabled (MAX_IMPROVE 0), the same quotes
become joins at −1.69/lot (5 s, 44.9k lots), and the F2 episode is as bad as under TSL0.

Per fold, the spread-1 flag discrimination is clear in F2 (behind −3.48/lot at 5 s) and in F1 behind
fills. It is mixed in F3–F5: join with the flag on at 5 s is +0.36, −0.53, −0.55, +0.50 and −0.38 for
F1–F5, on 4–17k lots per fold.

**MAX_IMPROVE 0 is a separate channel.**

- Its gain is in F3–F5 (+11.1k, +8.2k, +3.7k) and sits in flag-off cells. TSL0's improve fills with the
  flag off run −0.65/lot at 5 s.
- It recovers only 18% of the F2 episode.
- Static EDGE2 1.5 removes most improve fills (5.3k lots vs 50.2k for TSL0) but does not reproduce
  MAX_IMPROVE 0's F4/F5 gains (A − TSL0 F4/F5: +2.0k / −1.5k). Markouts track realized PnL poorly in the
  calm folds.

## Method and integrity

- `falsify/quote_state_replay.py` re-runs one WF fold exactly as `experiment_tools.evaluation.worker` does:
  - same `SimulationConfig`, flat cold start with market-history book rebuild, and the fold's `fit.json`
    coefficients;
  - a subclass of the captured strategy records market-only touch, our quote-send state and every fill,
    without changing behaviour;
  - it asserts fold PnL equals `result.json`.
- 35 re-runs: TSL0, VOL21, VOL_RED, A, B, C and MAX_IMPROVE 0 × 5 folds. **All 35 matched their records
  exactly.** Run records for A/B/C/MAX_IMPROVE 0 were read from the concurrent worktree
  `research-r2-information-first` (read-only).
- Cross-check against the read-only refit full logs `/home/dev/.t3/r2-refit-logs-20261107/`: the replay
  fill multiset `(t, sign, price, qty, kind)` is **identical** to `fills.csv` in all 15 TSL0/VOL21/VOL21red
  fold logs. The logs and these re-runs are the same paths.
- `falsify/spread_tox_decomp.py` builds the cell tables (`out/decomp.json`), using these definitions:

  | Term | Definition |
  | --- | --- |
  | Role | Order kind at send: 0 join touch, 1 improve one tick inside, < 0 behind touch. Takes (8) and unwinds (9) are excluded. |
  | Spread at send | Market-only `a1 − b1` at the callback that sent the order. |
  | Flag | Trailing 10 s Σ\|Δmid\| > 21, the VOL21 rule recomputed market-only for every policy. |
  | Action | increase / reduce / flip, from inventory before the fill. |
  | Markout | `sign × (mid(t+h) − price)` × lots, using the last callback ≤ t+h, clipped at fold end. |

  The tables also exist with fill-time state. By fill-time state, spread-1 flag-on fills carry a larger
  share of VOL21 − TSL0: 43% at 5 s and 34% at 1 s. Many orders sent at spread ≥ 2 fill after the spread
  closes onto them. The conclusion "spread ≥ 2 states carry the majority" holds under both
  classifications; the exact split does not.
- `falsify/summarize.py` → `out/summary.txt`: per-fold splits, per-lot tables and the episode
  decomposition.
- State occupancy (TSL0 F2, duration-weighted) shows how strongly flag and spread are confounded:

  | State | Flag on | Flag off |
  | --- | ---: | ---: |
  | Spread 1 | 20.2% | 55.8% |
  | Spread ≥ 2 | 19.2% | 4.8% |

  P(spread ≥ 2 | flag) ≈ 0.49 vs 0.08 without the flag. In F4/F5, spread ≥ 2 with the flag on covers
  only 2.2% / 0.9% of time.

Reproduce (re-runs write outside the repo):

```bash
uv run python research/r2_toxicity_model_20261107/falsify/quote_state_replay.py <runs_root> <run_id> <fold> /tmp/vol21f/qs/<policy>_f<fold>.npz
uv run python research/r2_toxicity_model_20261107/falsify/spread_tox_decomp.py /tmp/vol21f/qs out/decomp.json /home/dev/.t3/r2-refit-logs-20261107
uv run python research/r2_toxicity_model_20261107/falsify/summarize.py /tmp/vol21f/qs out/decomp.json
```

## Cross-check with the lead's D4 and Opus C (not recomputed beyond this)

`falsify/blocks_recompute.py` recomputes the lead's `paired_97918a_vs_763c07.json` from raw
`pnl.csv` and `result.json` with absolute-time block edges. The numbers are identical: 14/16/10 at 60 s,
top-2 = 50%, total − top-5 = +2,158.47, and every fold reconciles to `evaluation_result`.

Opus C (`research-r2-information-first/research/r2_opus_c_evidence_20261107/`) agrees. The only
difference is the block-boundary convention, which moves one sample: in F2 the lead has
`[…, 1436, 16701, 10908, …]` and Opus C has `[…, 1627, 16244, 11444, …]`. The 30 s variant is covered
by both.

Interpretation notes not already in Opus C:

- "Total minus top-5 blocks" is a one-sided trim. Trimming top-5 **and** bottom-5 leaves +6.0k
  (60 s blocks) and +14.9k (30 s).
- VOL21 and TSL0 run identical policies whenever the flag is off, so 10 of the 40 60 s blocks are exactly
  zero. Concentration of the gain where the flag is active is partly mechanical, so concentration alone
  neither supports nor refutes the mechanism.
- The D1/D4 baseline is incomplete. Half of VOL21 − TSL0 needs no volatility information, so a
  "toxicity" claim should be measured against A, or better against B, not against TSL0.

## Most informative next tests (not run; for the lead to register)

1. **Is the pure-toxicity component real outside F2?** B − A is the only step that isolates volatility
   information at spread == 1, and 81% of it is F2.
   - Run B (`tsl0_e2_vol21s1`) with the same supplementary purged-K-fold plan the concurrent campaign
     already uses for A and C. That is one run, and it does not duplicate their no-flip, vol-vs-trend,
     VOL_SIDE or threshold work.
   - Compare B − A and C − B per fold.
   - Pre-stated reading: if B − A ≤ 0 in the folds that do not contain the F2 episode, the spread-1
     toxicity effect is a single-episode artifact, and the robust part of VOL21 reduces to static
     spread ≥ 2 widening plus a small (+6.6k) calm-time un-widening.
2. **Re-base D1 (TOX).** Static widening is free, so give TOX-A/TOX-B a base of A, use B or C as the
   benchmark, and accept only if TOX improves the spread-1 flag-on and spread ≥ 2 cells **outside F2**.
   This decomposition gives a per-cell readout that complements the PnL criterion.
   - Optional, lower priority: MAX_IMPROVE 0 + B, to test whether the two disjoint channels add up
     (F3–F5 from MAX_IMPROVE 0, F2 from VOL).
