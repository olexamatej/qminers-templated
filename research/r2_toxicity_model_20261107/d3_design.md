# D3 design: separating directional position from spread capture

Design sub-agent for campaign `r2-20261107-203000z-toxicity-model`, direction D3.
Dominik Huml / `claude-opus-5-5` (reasoning effort set by the lead's delegation; not visible to the agent), 2026-11-07
~20:51–21:12 UTC. Worktree `/home/dev/.t3/worktrees/qminers-templated/t3-24bb3659`, started at `4ceb64ea` and
fast-forwarded to `9d963790` to pick up the Luna-D3 flag history.

Scope of this memo: design only. No `experiment.py run`, no registration, no runner records. Validation and test
were not opened. The mechanics probes are short native replays on R2 train. PnL was neither printed nor stored, and
no flag value was chosen by comparing PnL.

## Recommendation: no WF run

**I recommend 0 runs.** The prior evidence makes every D3 setting a poor bet against the stated criteria:

- R1 history: every restrictive policy lost.
- Out-of-sample prefix fill markouts point the wrong way at the horizon where we actually hold inventory.
- The carry the slow signal could earn is bounded at about 2.5–7.8k over all five folds, even with perfect capture.
  Matching C alone needs +7.9k over VOL21.

One fully specified setting, D3-1, is kept on file in §3 in case the lead wants a recorded negative result. It is
**not recommended**. A second setting is not proposed.

## 1. Mechanism in this code and the flags that implement it

**Status quo: inventory is a by-product of fills.** In `_side` (`tsl0_vol21.py:609-646`):

- The quote size is `min(ORDER_SIZE=200, lim − sign·inv − expo)`, with `lim = MAX_POS = 100`.
- At `inv = ±100` the reducing-side quote is therefore 200 lots, and every reducing passive fill is a **flip** to ∓100.
- The sign of the position is simply the side that was hit last.
- In a trending, toxic episode the side that gets hit is the adverse one. Opus-B measured this in the F2 window
  2040–2160 s:
  - TSL0 changed inventory sign 294 times, VOL21 123 times.
  - Inventory MTM was −32.7k for TSL0 and −3.7k for VOL21.
  - Fill edge was +28.4k for TSL0 and +22.5k for VOL21.
  - VOL21's advantage is therefore inventory moving against mid, not better fill prices.

**Separation flags already in the file:**

| Flag(s) | Code | Semantics |
| --- | --- | --- |
| `SLOW_EMA_US`, `SLOW_GAIN` | 344–353 | `slow = SLOW_GAIN · EMA(pred)` with irregular-time weight `dt/(dt+τ)`. `pred` is the refit 1 s forecast. It is built from market-only book and `taker_owner=='market'` trades, so it does not depend on the policy. |
| `FLIP`, `FLIP_NEUTRAL`, `LIM_HYST` | 452-465 | Target ±100 by the sign of `slow`, with hysteresis. The limits become `(100, −100)` or `(−100, 100)`, so the policy quotes only toward the target. With `FLIP_NEUTRAL=1` it keeps both sides inside the deadband. |
| `LIM_K`, `LIM0`, `LIM_LO` | 466-474 | Continuous per-side limits: `lb = 100·clip(LIM0 + LIM_K·slow, LIM_LO, 1)` and `ls = 100·clip(LIM0 − LIM_K·slow, LIM_LO, 1)`. |
| `TAKE_SLOW_TH`, `TAKE_SLOW_GAP` | 482-486 | IOC toward the slow target. |

**How the limits act.** The limits act only through `_side`:

- `over = sign·inv ≥ lim` cancels the whole side.
- Otherwise new quotes are capped at `lim − sign·inv − expo`.

They are **not** applied in three places:

- `_take`: room uses `MAX_POS`.
- `_guard`: uses `MAX_POS`.
- Already-resting orders whose price is unchanged. Such an order can still fill past a newly shrunk limit; this is
  the "leak" counted below.

**`TAKE_SLOW_*` is not usable as it stands.** It has no cooldown, no `spread == 1` gate and no `OPPQ_LO` gate. It
re-fires on every callback once the previous IOC resolves, and it can cross a spread ≥ 2.

**How the existing flags separate the two components.** With `LIM0 > 1`, the formula gets a deadband:
`ls = 100` while `slow ≤ d = (LIM0 − 1)/LIM_K`.

- **Weak signal (|slow| ≤ d):** quoting is exactly the parent's, so spread capture is untouched.
- **Strong signal, adverse side:** with `LIM_LO = 0`, the adverse side may still trade down to flat, so spread
  capture continues, but it can never flip against the signal.
- **Strong signal, favourable side:** keeps ±100, so flips *toward* the signal stay allowed.

The result is a direction-aware no-flip rule driven by forecast strength.

**Difference from the concurrent NOFLIP_HI** (`tsl0_noflip_hi.py`, owned by information-first):

| | NOFLIP_HI | D3 limits |
| --- | --- | --- |
| Gate | VOL flag (`vsum > 21`) | Forecast-direction strength (`\|slow\| > d`) |
| Which flips are blocked | Both sides, direction-agnostic | Only flips against the sign of `slow`; flips toward it allowed |
| Enforcement | Trims resting orders by modify | Cancels via `over` and caps new quotes; resting orders leak |
| Base in their run | TSL0 with `VOL_EDGE 0` | TSL0+VOL21 (widening kept) |

The gates overlap only partly. On the prefix with the fold-1 fit, P(VOL flag | \|EMA10\| > p80) = 0.44 and
P(\|EMA10\| > p80 | flag) = 0.50.

## 2. Why it could help, and why I judge it will not here

### Case for (measured)

- **F2 episode:** VOL21's gain over TSL0 is inventory MTM (see §1). Mean inventory aligned with the window's
  +73-tick move was +21.5 for VOL21 vs +5.2 for TSL0.
- **Concurrent campaign, "Test B":** in the losing folds, passive flips against the forecast had a 1 s markout of
  −1.0 to −1.6.
- **Proxy validation:** fill role separates toxicity more than any D1 feature. Increasing fills are +0.159 tick/lot
  (maker loss) and reducing or flip fills −0.200 (F4–F5, 1 s).
- **The slow EMA carries directional drift at 10–30 s and is unbiased.**
  - Prefix `[67 µs, 1350 s)`, R1 coefficients, so out-of-sample on R2.
  - Mean of EMA10 is 0.000 and it is positive 51% of the time. Mean of EMA30 is −0.005, positive 53%.
  - At \|EMA10\| > p80, the mid moves +1.66 ticks in the signal's direction over 30 s. At \|EMA30\| > p80 it moves
    +7.16. These samples are taken once per second and overlap, so the effective n is small.
- **Fold-fit bias check:** the refit intercepts range from −0.10 to +0.78. On fold windows F2, F3 and F5, I checked
  only signal statistics (no PnL, no fills). The means of `pred` and EMA10 stay within ±0.044, positive 0.43–0.55
  of the time. The intercept offsets feature means, so EMA(pred) has no level bias.

### Case against (decisive)

1. **R1 history (Luna-D3, `d3_flags_history.md`).** On R1 window c:

   | Policy | Causal (MIX 0) | Oracle (MIX 1) |
   | --- | ---: | ---: |
   | HB1 | 117,003 | 234,481 |
   | FLIP | 54,576 | 90,621 |
   | FLIP_NEUTRAL | 107,168 | 202,913 |
   | LIM_K 1 | 105,684 | 222,963 |

   Every restrictive policy trails HB1, even with oracle information, because flip volume (spread capture) dominates.
   The R1 short-bias experiment (INV_TARGET) also rejected persistent directional inventory. None of these flags was
   ever enabled on R2 (all 44 R2 requests used defaults), so there is no R2 evidence for them either.

2. **Out-of-sample markouts point the wrong way at the holding horizon.** These are passive flip fills of TSL0+VOL21
   on the prefix with R1 coefficients, split by EMA10 at fill time (\|EMA10\| > p80 = 0.085). Units are tick/lot;
   + means a gain for us.

   | Flip population | Lots | 1 s | 5 s | 30 s |
   | --- | ---: | ---: | ---: | ---: |
   | Against the slow signal | 11.8k | **+0.37** | **+0.31** | −2.15 |
   | With the slow signal | 12.3k | −0.60 | −0.51 | +2.36 |
   | Weak signal | 100k | +0.10 | +0.11 | −0.01 |

   The direction only separates at 30 s. With the fold-1 refit, which is **in-sample** on this prefix, the 1–5 s
   numbers reverse: against −1.07 / −1.18, with +0.61 / +2.79. So the short-horizon premise rests on in-sample
   evidence only.

3. **The policy does not hold inventory long enough to collect a 30 s drift.** Under TSL0+VOL21, inventory changes
   sign 53–63 times per minute, so a position is held for about 1 s.

   D3-1 mechanics (§3; prefix, fold-1 fit):

   - Inventory sign changes are 59.3/min vs 62.8.
   - Flip lots are 108.6k vs 120.9k (−10%).
   - Most blocked against-flips become reduce-to-flat fills instead: reduce-against lots are 7.4k vs 3.1k, and those
     still mark out at −1.77/lot at 5 s (in-sample).

   D3 therefore mostly halves each adverse exposure. It does not build carry.

4. **The carry bound is too small for the criterion.** Assume +100 lots aligned for the whole ~20% active time,
   at the measured drift, with no loss of spread capture:

   - Out-of-sample: 100 × (1.66/30) × 270 s ≈ 1.5k per 1350 s, about **2.5k** over the 2250 s of the five folds.
   - In-sample: 100 × (5.21/30) × 270 s ≈ 4.7k per 1350 s, about **7.8k** over the folds.

   C − VOL21 is +7.87k, so even the optimistic bound only ties C. The realistic effect is the spread capture traded
   away: about 10% of flip lots, which mark out at +0.3/lot out-of-sample over 1–5 s.

5. **In high volatility, direction does not separate toxic flips.** Flagged-state flips on the prefix (R1
   coefficients, 5 s): weak signal −1.17 (7.5k lots), with the signal −5.67 (0.5k), against −0.52 (1.5k). All are
   toxic regardless of direction. What helps there is direction-agnostic flip prevention or widening, which
   NOFLIP_HI, VOL21 and C already cover. VOL21 has already removed most of this volume: flagged passive lots are 7%
   of passive lots on the prefix (12.9k of 183k).

6. **Activation would concentrate in F2.** A fixed deadband fires much more in F2: \|EMA10\| p80 is 0.35 in F2 vs
   0.14 on the prefix, 0.18 in F3 and 0.14 in F5. Any gain would again come from the discovery episode, where
   VOL21 and C already earn theirs (C F2 21196 vs VOL21 11496).

7. **Related failures.**
   - TOX-A widens one side about 93% of the time, i.e. a directional skew. It lost 0/5 to VOL21.
   - Revision-4 offline gate failed for every arm, closing D1. No side-specific signal has been shown to rank our
     fills.

## 3. Setting on file (not recommended): D3-1

**Base:** `experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py`. The variant would be a byte
copy that changes only these constants:

`SLOW_EMA_US = 10_000_000`, `SLOW_GAIN = 1.0`, `LIM_K = 20.0`, `LIM0 = 4.0`, `LIM_LO = 0.0`.
Everything else stays at default: `FLIP 0`, `TAKE_SLOW_TH 0`, `VOL_HI 21`, refit `hb25-ols-v1`.

**Why these values** (code semantics and prefix mechanics, not PnL):

- **τ = 10 s** matches `VOL_WIN_US`. The fast `pred` changes sign about 370 times per minute; that flicker is
  likely why R1's LIM_K failed. EMA10 changes sign 8–11 times per minute, and with the p80 deadband its active
  direction switches only about 0.8 times per minute.
- **Deadband `d = (LIM0−1)/LIM_K = 0.15`** is about the prefix p80 of \|EMA10\| under the fold-1 fit (0.144). That
  gives roughly 20% active time, close to VOL21's flag share of 17%, so the activation budget is matched.
- **Ramp width `1/LIM_K = 0.05`.**
- **`LIM_LO = 0`:** the adverse side may reduce to flat but never flip against the signal.

**Measured mechanics** (prefix, fold-1 fit, PnL not computed):

- At least one side is limited 18.6% of the time.
- The limit state changes 4.7 times per minute.
- Leaks (fills beyond the per-side limit) are 19 fills / 1.8k lots, 1.7% of the variant's flip lots.
- Take lots are about unchanged (85k vs 89k).

**Pre-registered criterion (only if the lead overrides and runs it).** Same expanding plan `4f4e3444`, 5 folds,
init 0.375, refit, native. The candidate must pass all four checks against each reference:

| Check | vs TSL0+VOL21 `…cacbe697918a` | vs C `…f4362ab1a83e` |
| --- | --- | --- |
| Reference folds | [21907.16, 11496, 13922, 9823, 18123] | [20973, 21196, 13021, 12938, 15014] |
| Total | > 75271.16 | > 83142.00 |
| Paired fold wins | ≥ 3/5 | ≥ 3/5 |
| Worst fold | ≥ 9823 | ≥ 12938 |
| Penalty | ≤ 1009 | ≤ 1009 |

- **Additional interpretation reading:** Δ vs VOL21 summed over F1+F4+F5 must be > 0. Otherwise any gain is an
  F2 artifact.
- **Prediction stated before any run:** fails both criteria. Δ vs VOL21 within about ±5k, and ≤ 0 summed over F4+F5.

**Ablation: does a gain come from direction or from reduced fill volume?** Run **D3-1R**, identical except
`SLOW_GAIN = −1.0`. It needs no code change.

- It activates at exactly the same times with the same limit magnitudes; only the blocked direction is reversed.
- **Direction reading:** D3-1 > VOL21, D3-1R ≤ VOL21, and D3-1 > D3-1R in ≥ 4/5 folds.
- **Volume or flip-prevention reading:** D3-1R ≥ D3-1, or both gain by similar amounts.
- Report total lots and passive flip lots for both. In a trend the adverse side is hit more often, so D3-1 removes
  more volume than D3-1R. If their lots differ by more than 5%, the reading is limited.
- **Run D3-1R only if D3-1 passes**, which keeps D3 within its 1–2-run budget.

## 4. Verification plan

1. **Flag-off parity.** The diff against the parent must be only the five constants (record it). With those
   constants restored to defaults, the variant must reproduce one VOL21 refit fold exactly. Use the
   `falsify/quote_state_replay.py` pattern, which asserts PnL equals `result.json`. It must also give identical
   fills on a short prefix window.
2. **Online signal equals the offline reference. Done on the prefix (`d3_mechanics.py`):**
   - `max |self.slow − offline EMA10(pred)| = 0.0` over 491,954 callbacks.
   - The per-side limits recomputed from the offline formula mismatch on **0** callbacks.
   - `slow` is market-only, so it is identical across policies at the same timestamps.
   - Repeat on one fold with the fold's fit before any run.
3. **Leak accounting.** Report fills that leave inventory beyond the per-side limit (prefix: 19 / 1.8k lots). If
   leaks exceed 5% of blocked lots, the test does not measure the intended policy.
4. **Risk.** The limits only shrink the passive band, and `_take` and `_unwind` are unchanged, so there is no new
   breach mechanism. Check penalty ≤ 1009.

## 5. What would change the recommendation

- **Evidence that flip prevention pays outside F2 on a VOL21 base.** That would be the concurrent campaign's
  NOFLIP-on-VOL21 work, not D3. In that case the D3 contrast would be a direction-aware, vol-gated no-flip, which
  needs a new gate flag. But the prefix flagged-state markouts above show no direction separation there, so the
  prior would stay low.
- **A slow signal with a demonstrated out-of-sample edge of ≥ 3 ticks per 30 s *and* a policy that actually holds
  aligned inventory.** For example, `TAKE_SLOW` with a cooldown, a `spread == 1` gate and an `OPPQ_LO` gate. That
  requires code changes, and the ±100 band caps carry at the bound in §2.4.

## Files and reproduction

- `d3_mechanics.py`: the probe. It uses a recorder subclass, ignores PnL, and has a signal-only mode for fold
  windows.
- Outputs are outside the repo in `/home/dev/.t3/d3mech-20261107/`:
  - `base_r1.json`, `base_f1fit.json`: TSL0+VOL21 on the prefix with R1 and fold-1 coefficients.
  - `d3_prefix_f1fit.json`: D3-1 on the prefix.
  - `sig_f{2,3,5}.json`: signal-only statistics on fold windows.
- Disclosures:
  - Fold-1 coefficients are in-sample on the prefix.
  - The signal-only fold runs looked at fold windows, but only at slow-signal statistics. No PnL or fill outputs
    were produced.

```bash
# cwd outside the repo; native backend; D3_DATA = path to the R2 snapshot CSV 88ff641e…
python -I research/r2_toxicity_model_20261107/d3_mechanics.py \
  experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py <r1|fold fit.json> '<params json>' out.json [start_us end_us]
```
