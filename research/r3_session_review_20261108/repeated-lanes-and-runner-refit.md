# Review of Round 3 research sessions (2026-11-08)

Who: Padias, `claude-opus-5-5` (reasoning effort not recorded). Diagnostic review only, no strategy changes and no data access beyond what the cited sessions already used.

Sources: 22 Claude Code transcripts in this repo (21 on Opus, 2026-11-07 10:18 to 2026-11-08 03:36 UTC), the 380 commits since 2026-11-07 23:00, `sprint/README.md`, `sprint/R3_LESSONS.md` and the runner fit check in [`research/runner_fit_check_20261108/`](../runner_fit_check_20261108/README.md).

## Summary

- **The sessions are running in circles.** `sprint/README.md` declared a local optimum at 01:25 UTC (C003, WF 217 012). From about 01:45 to 03:36 UTC, parallel Opus sessions ran about 200 runner jobs, 8 Qwen agents, one Opus subagent and 3 Astra consultations. Nothing was promoted, and almost every lane repeated a family the sprint had already closed.
- **The runner measured a different model from the one we'd submit.** Its WF refits the HB25 forecast on every fold. With each file's own coefficients, the variants that won 5/5 folds on the runner win 1/5 folds. Details are in the [runner fit check](../runner_fit_check_20261108/README.md).
- **Only new information has moved PnL on R3:** insert-price fair value (C003, +5.2 % WF) and, marginally, Bet A (C006). Execution, exposure and threshold changes have all failed.

## Ideas tested again after being closed

| Idea | Already closed as | Retried after 01:25 as | Result |
|---|---|---|---|
| Trading in the direction of a jump after detecting it | Lane 1 | Lane X takes priced 1–2 ticks through the touch, lane H T/T3, over-band agents a4, a7 and a8 | All negative (lane X −16k/−20k, lane H −22k/−24k, a4 −2 % to −18 % WF) |
| Limiting or pulling passive quotes | Lane 4, Bet D | Lane X thin-touch pull and no quote after a take, lane B caps (fc/os), lane L layering, Astra token bucket, deeper flip, IOC-cluster pull and 1-lot probes, lane P earlier volatile entry, a3 | +1–2 % on the runner WF. Every variant checked on R1/R2 lost there, and none holds with fixed coefficients |
| Moving inventory toward zero | Bet D ("holding ±100 earns") | Lane X calm quotes only toward zero, Astra hazard flatten | −4.7k and −150 % |
| New features for the forecast | Bet A, lane G, lane E | Lane X (requotes, deep imbalance, GBM on 46 features), ladder bot, pre-event direction | Out-of-sample correlation < 0.05, the ladder signal is already in C006, pre-event direction AUC 0.44–0.60 |
| Retuning regime thresholds | Lane 3 | Lane P: calm TAKE_TH plateau, calm fade, volatile triggers | +1.5–2 % on the runner WF, but loses in both train halves of a continuous replay |
| Holding more than ±100 inventory | — | 8 Qwen agents for about 40 minutes | `blocked_edge.py` had already shown edge ~0.5 tick/lot vs ~10 needed before they launched. All 8 archived |

The literature-features session started at 03:35 UTC includes order-age filtering and queue-depletion speed. That is lane G again.

## Why ideas kept looking good and then dying

1. **The runner refits HB25 per fold.** `runner/service.py` runs `experiment.py run` without `--fit`, so `resolve_fit()` picks `hb25-ols-v1` for any file that has the HB25 `FEATS` and `_features`. Reproduced exactly on the laptop:

   | | Runner (refit) | Local, own coefficients |
   |---|---:|---:|
   | C003 | 194 339.53 | 217 012 |
   | C006 | 194 618.53 | 221 017.56 |

   | Variant vs C003 | Runner (refit) | Own coefficients |
   |---|---|---|
   | Token bucket tb75s | +3 378, 5/5 folds, t = 1.37 | +552, 1/5 folds, t = 0.17 |
   | fc75 + os100 | +2 306, 5/5 folds, t = 1.47 | −1 378, 1/5 folds, t = −1.15 |

   The refit also hides most of C006's advantage over C003: +279 on the runner vs +4 006 with the files' own coefficients. The gap between runner and local WF had been noticed earlier and never investigated.
2. **One jump carries most of the wins.** C008, C5, layering (+4.4k) and H02 get most of their gain from the jump at 2617 s, in a single fold.
3. **Combinations were picked on the same folds they were scored on.** C5 + fc75 + os100 won 5/5 runner folds, then lost the second half of train in a continuous replay (−1 389).
4. **Grids kept widening around effects below 2 %** (TAKE_TH, fc/os, token bucket), which CLAUDE.md forbids. No R3 session used `experiment.py try` or the paired t test. Three acceptance rules were in use at once: sprint +2 % with ≥3/5 folds, both train halves, and paired t ≥ 2.
5. **The R1/R2 cross-round check came last.** It rejected every exposure limiter in one pass. Run first, it would have saved about 100 jobs.
6. **WF and continuous replay disagree on small effects.** Calm fade 0.25 won 5/5 runner folds and lost −13.5k in the continuous train replay.

## Operational failures

- **Leaked credentials:** session `ffee1338` printed `~/.pi/agent/auth.json` (an OAuth token and an API key) into its transcript. Rotate them.
- **Unwanted push:** a handoff was pushed against instructions and reverted in `fd06fd09`.
- **Crashed runner jobs:** an edit inside `_features` broke the runner's hash check, so 39 jobs crashed and had to be resubmitted.
- **Overloaded laptop:** load reached 145–150 with 24–29 simulators running from concurrent sessions plus local agents.
- **Baseline flip-flop:** the recommended candidate switched between C003 and C006 about four times, so lanes were built on different baselines and lane L ran on both.
- **Round 2 marathon (`6a5fc8d3`):**
  - Qwen agents pushed branches against instructions twice.
  - The lead stopped a still-running BO agent.
  - About 600 BO trials were spent on a flat ridge that LufyCZ's 845-config grid had already mapped.
  - The session hit the 5-hour limit.
- **Pressure toward noise:** requests like "only report improvements" and "more agents" pushed sessions toward fold-picking and wider grids. The agents still rejected the overfit results, but they spent the budget doing it.

## What worked

- **New-information lanes:** insert-price fair value (C003) and Bet A (C006).
- **Diagnostics:** the R3 jump catalog and scorecard (`research/r3_peaks_20261108/`), the order-book moments viewer, the pre-event analysis (`research/r3_preevent_20261108/`) and the R1/R2 cross-round replays. They produced no PnL, but they show where the gap is: 103k of the 150k gap from C003 to the oracle is in slow cascades of ≥1 s, and 32k is in 8 fast vacuum jumps.

## Recommendations

1. **Stop execution, exposure and threshold work on R3.** Each of those families has been closed two to five times.
2. **Gate every new idea in this order, before any grid:**
   - Check the closed lanes in `sprint/README.md` and this file.
   - Require residual correlation ≥ 0.05 against the current forecast.
   - Run the R1/R2 cross-round check.
   - Run paired t via `experiment.py try`.
3. **Upload with `X-Fit: fixed`.** Send `X-Model-Available-Us: 1350000000` for C003/C006. Treat runner deltas from jobs uploaded without these headers as measured on the refit model. The `FEATS: tuple = (...)` loophole, which skips both the refit and the availability check, should still be closed.
4. **Work only where there is measured headroom:** forecast quality during slow cascades. Otherwise keep C003/C006 and prepare the R4 bootstrap (`sprint/r4/bootstrap.sh`).
5. **Run one research session at a time on the laptop**, and send heavy sweeps to the runner only after its fit mode is fixed.

## Update: runner fixed-fit mode (04:11 UTC)

The deployed runner now reports `fit_modes: [auto, fixed]`, with `auto` as the default. Four uploads with `X-Fit: fixed` and `X-Model-Available-Us: 1350000000` reproduce the local fixed-coefficient WF exactly. The job records are in `research/runner_fit_check_20261108/runner_fixed/`.

| Upload | F1 | F2 | F3 | F4 | F5 | Σ | Δ vs C003 | Folds won |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| C003 | 27 010 | 41 347 | 71 905 | 29 355 | 47 395 | 217 012 | — | — |
| C006 | 27 643.53 | 44 552 | 74 093 | 28 172.03 | 46 557 | 221 017.56 | +4 006 | 3/5 |
| tb75s | 26 903 | 40 478 | 71 464 | 29 056 | 49 663 | 217 564 | +552 | 1/5 |
| fc75 + os100 | 26 821 | 40 099 | 71 544 | 29 151 | 48 019 | 215 634 | −1 378 | 1/5 |

Runs: `20261108T041118515273Z-9f6cb7f5e1b7`, `…523430Z-988f2c37961f`, `…768876Z-95ae1d0aa520` and `…874107Z-0d6f6297d9c8`.
