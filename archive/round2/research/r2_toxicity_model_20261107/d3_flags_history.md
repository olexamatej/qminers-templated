# D3 — HB5 flag history

**Origin.** Track G introduced the policy overlays; its source and report first appear in this repository in commit 487c18f9 (2026-11-07 16:16 UTC). Git log -S locates the constants in the promoted strategy at d9f12051 (16:45 UTC). The Track G ledger dates its hypothesis and measurements earlier, around 15:07–15:11, so those commits mark retained snapshots, not necessarily first coding (research/r1-20261107-151500z-take-replace/research/track-g/ledger.md:1-19).

**Evidence scope.** Numeric flag-treatment evidence comes from Track G, a research copy of HB1 with flag overlays, on Round 1 train windows a/b/c (Time < 7200 s), native engine, cold start per window. The restrictive-policy tests shown here are specifically window c. MIX=0 is causal; MIX=.2 blends in 20% of the true future 1 s mid move; MIX=1 substitutes the full future move. MIX=.2 and 1 are look-ahead diagnostics, not deployable signals. These are single-window replays, not CV or walk-forward. The archived ledger/results use batch tags, not durable experiments/runs IDs.

**R2 audit.** There are 340 direct experiments/runs/*/request.json records in this checkout; 44 use dataset hash 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Thirty-nine completed; five have no completed outcome. All 44 are expanding walk-forward, train-only, with fit fixed or hb25-ols-v1. Candidate params are empty, so the captured strategy sources were checked too: every R2 source had only the defaults below; no listed control was enabled as a treatment. For example, fixed HB5 request 20261107T193230405380Z-56e89ae94031 records the R2 hash and fit=fixed (experiments/runs/20261107T193230405380Z-56e89ae94031/request.json:13-15,48-52,131,206-216); the refit VOL21 source also retains all defaults (experiments/runs/20261107T200914766696Z-cacbe697918a/source/experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py:113-122). The separate full-tape HB5 replay used the unchanged strategy/defaults, one continuous account, and no R2 fit (experiments/r2-20261107-183000z-top-three/README.md:89-113). The flag-bearing code did run on R2, but no listed flag ran as a non-default treatment in any retained R2 protocol.

**R1 OLD audit.** The G take-replace candidate also ran on the dd4e00e2 old tape, but the listed controls stayed at defaults and were not compared as treatments. G scored 276,928 versus HB2-fairk 280,692 over train/validation/check; those are take-replace results, not flag effects (experiments/r1-20261107-151500z-take-replace/README.md:20-28,87-98).

Current `tsl0_vol21.py` defaults: `FLIP=0`, `FLIP_NEUTRAL=0`, `LIM_K=0.0`, `LIM0=1.0`, `LIM_LO=-1.0`, `LIM_HYST=0.0`, `TAKE_SLOW_TH=0.0`, `TAKE_SLOW_GAP=100`, `SLOW_EMA_US=0`, `SLOW_GAIN=1.0` (`experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py:113-122`).

## FLIP

Track G introduced the flip-controller overlay; `git log -S'FLIP' -- strategies/hybrid_mm_hb5.py` identifies promotion commit `d9f12051`. Hypothesis: target ±100 from sign of 1 s signal, hysteresis .5, and quote only toward target to turn information into carry (`research/track-g/ledger.md:14-19`). Current implementation: `strategies/hybrid_mm_hb5.py:422-435`.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `FLIP=1`, `LIM_HYST=.5`, slow horizon 1 s; `FLIP_NEUTRAL=0` | R1 train window c, MIX=0 and MIX=1 oracle | Fixed policy, single-window replay; fixed HB1 predictor, cold start | Track G tags `g1|flip_h0.5|0.0|c`, `g1|flip_h0.5|1.0|c`; experiments/r1-20261107-151500z-take-replace/research/track-g/results.jsonl:7-8 | MIX=0: 54,576 vs HB1 117,003 (Δ −62,427; −53.36%); MIX=1: 90,621 vs 234,481 (Δ −143,860; −61.35%) | Rejected: 0.98 PnL/lot but about 4× less volume (ledger.md:31-35). |

## FLIP_NEUTRAL

Introduced as flip-controller deadband mode; current logic at `strategies/hybrid_mm_hb5.py:422-435`. Hypothesis retained in `ledger.md:15-19`: deadband keeps two-sided HB1 quoting.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `FLIP=1`, `FLIP_NEUTRAL=1`, `LIM_HYST=.5` | R1 train window c, MIX=0, MIX=.2 blend, and MIX=1 oracle | Fixed policy, single-window replays; fixed HB1 predictor, cold start | Tags `g1|flipN_h0.5|0.0|c`, `g12|flipN_h0.5|0.2|c`, `g1|flipN_h0.5|1.0|c`; experiments/r1-20261107-151500z-take-replace/research/track-g/results.jsonl:9-10,103 | MIX=0: 107,168 vs 117,003 (Δ −9,835; −8.41%); MIX=.2: 151,272 vs 147,806 (Δ +3,466; +2.34%); MIX=1: 202,913 vs 234,481 (Δ −31,568; −13.46%) | Rejected for causal candidate; the small MIX=.2 gain uses future information (SUMMARY.md:24-31). |

## LIM_K

Track G continuous inventory-limit overlay; `git log -S'LIM_K' -- strategies/hybrid_mm_hb5.py` identifies promotion commit `d9f12051`. Hypothesis: `lim=100·clip(1 ± LIM_K·slow)` scales exposure by confidence (`ledger.md:17-19`). Current implementation: `strategies/hybrid_mm_hb5.py:436-450`.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `LIM_K=1.0`, 1 s slow horizon; `LIM0=1`, `LIM_LO=-1` held at defaults | R1 train window c, MIX=0, MIX=.2 blend, and MIX=1 oracle | Fixed policy, single-window replays; fixed HB1 predictor, cold start | Tags `g1|limK1|0.0|c`, `g12|limK1|0.2|c`, `g1|limK1|1.0|c`; experiments/r1-20261107-151500z-take-replace/research/track-g/results.jsonl:11-12,104 | MIX=0: 105,684 vs 117,003 (Δ −11,319; −9.67%); MIX=.2: 141,196 vs 147,806 (Δ −6,610; −4.47%); MIX=1: 222,963 vs 234,481 (Δ −11,518; −4.91%) | Rejected: restrictions lose even with oracle signal (ledger.md:31-35). |

## LIM0

Part of the limit-formula overlay, promoted with HB5 at `d9f12051`; current formula/default at `strategies/hybrid_mm_hb5.py:115-117,436-450`. No independent LIM0 sweep located.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `LIM0=1.0` only, as the center in the `LIM_K=1.0` combined test; no independent values | R1 train c formula context; no R1 OLD/R2 treatment | No independent evaluation; held fixed while LIM_K was varied | `experiments/r1-20261107-151500z-take-replace/research/track-g/ledger.md:17-19`; `experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py:115-117`; raw settings `experiments/r1-20261107-151500z-take-replace/research/track-g/results.jsonl:11-12,104` | No isolated PnL; LIM_K results cannot identify an LIM0 effect | No separate decision recorded. |

## LIM_LO

Lower clamp in the limit formula; promoted with HB5 at `d9f12051`; current default/use at `strategies/hybrid_mm_hb5.py:115-117,436-450`. No independent LIM_LO sweep located.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `LIM_LO=-1.0` only, as the lower clamp in the `LIM_K=1.0` combined test; no independent values | R1 train c formula context; no R1 OLD/R2 treatment | No independent evaluation; held fixed while LIM_K was varied | `experiments/r1-20261107-151500z-take-replace/research/track-g/ledger.md:17-19`; `experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py:115-117`; raw settings `experiments/r1-20261107-151500z-take-replace/research/track-g/results.jsonl:11-12,104` | No isolated PnL; LIM_K results cannot identify a clamp effect | No separate decision recorded. |

## LIM_HYST

Flip-controller hysteresis, introduced with Track G overlay; current use at `strategies/hybrid_mm_hb5.py:422-435`. Ledger specifies .5; no hysteresis sweep appears in retained report.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `.5` only, with `FLIP=1` and either `FLIP_NEUTRAL=0` or `1`; alternatives undocumented | R1 train c: hard flip MIX=0/1; neutral flip MIX=0/.2/1 | Fixed policy, single-window replays; fixed HB1 predictor, cold start | Tags `g1|flip_h0.5|0.0|c`, `g1|flip_h0.5|1.0|c`, `g1|flipN_h0.5|0.0|c`, `g12|flipN_h0.5|0.2|c`, `g1|flipN_h0.5|1.0|c`; `experiments/r1-20261107-151500z-take-replace/research/track-g/results.jsonl:7-10,103` | Associated outcomes are those in the FLIP rows above; neither controller beats HB1 causally or at MIX=1 | Both combined controllers rejected; no independent hysteresis decision. |

## TAKE_SLOW_TH

Slow-signal IOC gate, present at `strategies/hybrid_mm_hb5.py:452-456`; promotion commit from `git log -S'TAKE_SLOW_TH'` is `d9f12051`. The code sends an IOC toward the slow-signal target when the signal clears this threshold, but no separate experiment hypothesis or run varying it was located. R1 `TAKE_TH` take-replace experiments use the fast prediction and are distinct (`take-replace/README.md:59-65`).

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `TAKE_SLOW_TH=0.0` (off); no nonzero value documented | No R1/R1 OLD treatment; R2 sources at default | No recorded evaluation of this control | tsl0_vol21.py:121; R2 captured candidate source cited above; R1 TAKE_TH take-replace is distinct (take-replace/README.md:59-65) | None attributable to this flag | No separate decision recorded. |

## TAKE_SLOW_GAP

Target-gap condition for slow-signal IOC at `strategies/hybrid_mm_hb5.py:452-456`. The code also requires target distance to meet this gap; no retained run varies it. `TAKE_TH` take-replace tests do not exercise this distinct condition.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `TAKE_SLOW_GAP=100`; no alternative documented. Since TAKE_SLOW_TH=0.0, the pair is inactive at default. | No R1/R1 OLD treatment; R2 sources at default | No recorded evaluation of this control | tsl0_vol21.py:121-122; R2 captured candidate source cited above | None attributable to this flag | No separate decision recorded. |

## SLOW_EMA_US

Slow-signal smoother used by Track G overlays; the plausible noise-smoothing rationale is inferred from the EMA option, not stated as a measured hypothesis. Current behavior at `strategies/hybrid_mm_hb5.py:336-343`. Track G describes a 1 s signal horizon, but does not show an EMA-time-constant sweep or establish that `SLOW_EMA_US=1_000_000` was tested. Do not equate signal horizon to EMA constant.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `SLOW_EMA_US=0` (slow equals the fast prediction); no nonzero EMA constant documented as tested | R1 overlay context only; R2 sources at default | No independent evaluation documented | ledger.md:7-8,15-19; tsl0_vol21.py:113; R2 receipts cited above | None isolated | No separate decision recorded. |

## SLOW_GAIN

Multiplier on slow signal; treating it as an exposure-strength control is an inference from the code, not a recorded experiment hypothesis. Current behavior at `strategies/hybrid_mm_hb5.py:341-343`. No independent gain sweep located; LIM_K=1 does not represent changing SLOW_GAIN.

| Value | Data | Protocol | Run ID / source | PnL vs baseline | Recorded decision |
|---|---|---|---|---|---|
| `SLOW_GAIN=1.0`; no independent multiplier documented as tested | R1 overlay context only; R2 sources at default | No independent evaluation documented | ledger.md:7-8,15-19; tsl0_vol21.py:113-114; R2 receipts cited above | None isolated | No separate decision recorded. |

## What the R1 evidence says

**Recorded:** In the tested R1 window c, hard flip and confidence-sized limits reduce PnL versus two-sided HB1 quoting, including under MIX=1 oracle information. The deadband recovers much of hard-flip PnL but remains below HB1 for causal MIX=0 and oracle MIX=1. The report concludes that spread-capture flip volume dominates the carry gained by restrictive policies (ledger.md:21-35; SUMMARY.md:21-31).

**Interpretation:** Separating directional carry from two-sided spread capture did not help in the tested R1 c regime: the controller earned more per lot but lost PnL by cutting volume, while neutral mode preserved more volume and still trailed HB1. This points toward preserving two-sided spread capture in c and using forecasts to select or price fills. The restrictive flag treatments were not compared across regimes, so the evidence does not show a regime where they help. The slight MIX=.2 deadband gain is a future-information diagnostic, not evidence of a causal edge.

Related but distinct evidence: the full-R1 short-bias experiment changed INV_TARGET, not any flag in this file. Its best INV_TARGET=-50, INV_SKEW=0 variant was 0.6% below HB1 on train and 1.6% below on validation; the report rejected persistent directional inventory as adding variance without drift payoff on that tape (experiments/r1-20261107-151317z-short-bias/README.md:53-62,68-84). The old dd4e00e2 tape has no direct treatment of these flags; the separate take-replace policy lost 1.34% to HB2-fairk over its three splits (experiments/r1-20261107-151500z-take-replace/README.md:81,93,98).

## Five-line summary

1. **Recorded:** Track G source/report was retained at 487c18f9, then copied into HB5 at d9f12051; defaults are experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py:113-122.
2. **Recorded:** On R1 train window c, causal FLIP, deadband FLIP, and LIM_K scored 54,576 / 107,168 / 105,684 versus HB1 117,003 (experiments/r1-20261107-151500z-take-replace/research/track-g/results.jsonl:1,7,9,11).
3. **Recorded:** MIX=1 oracle versions also trailed HB1: 90,621 / 202,913 / 222,963 versus 234,481 (experiments/r1-20261107-151500z-take-replace/research/track-g/results.jsonl:5,8,10,12).
4. **Recorded:** All 44 R2-hash runner requests used only default flag settings; fixed and refit WF settings are visible in requests 20261107T193230405380Z-56e89ae94031 and 20261107T200914766696Z-cacbe697918a.
5. **Interpretation:** R1 evidence favors retaining two-sided flip volume in window c; it does not establish a universal regime rule or support a directional-inventory overlay (experiments/r1-20261107-151500z-take-replace/research/track-g/ledger.md:31-35; experiments/r1-20261107-151317z-short-bias/README.md:81-84).
