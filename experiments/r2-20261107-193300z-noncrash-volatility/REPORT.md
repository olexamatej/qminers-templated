# Ordinary volatility is moderately larger, and existing fills already capture some of it

The matched market-only grids show **20.0% higher ordinary one-second SD** in Round 2 under the registered 5-tick exclusion. The much larger raw increase is predominantly tail/jump variation. Ordinary-period quote and IOC marks are positive; the opportunity is improving selection and execution allocation, rather than assuming volatility itself is an unexploited signal.

Attribution: LufyCZ / gpt-6.1-sol / xhigh. No new backtests or strategy changes. [Registered protocol](README.md), [machine market statistics](results/market.json), [execution diagnostics](results/execution.json), [serial checks](results/supplement.json), [verification](results/final-verification.json), [input manifests and source identities](results/request.json), [supplement provenance](results/supplement-provenance.json).

![Volatility comparison and ordinary fill capture](volatility.png)

## Is non-crash volatility larger?

Primary comparison reuses the verified committed market-only 1 s grids: R1 train (7199 points), R2 train (3599 points). Both are as-of grid observations from the same builder and simulator source hashes. The main previously identified crash at 60–70 min is entirely outside the R2 train grid. Smaller jumps still exist before it.

The registered ordinary screen removes each absolute one-second change >5 ticks, its full one-second interval, and five seconds either side, identically in both rounds. Returns never bridge removed gaps.

| Metric | R1 train | R2 train |
| --- | ---: | ---: |
| Raw 1 s SD, ticks | 0.927 | 2.898 |
| Ordinary 1 s SD, ticks | 0.927 | 1.113 |
| Ordinary mean absolute 1 s change, ticks | 0.643 | 0.751 |
| Ordinary median absolute change, ticks | 0.50 | 1.00 |
| Ordinary p90 absolute change, ticks | 1.50 | 2.00 |
| Ordinary p95 absolute change, ticks | 2.00 | 2.00 |
| Retained valid seconds | 7198 | 3026 |
| Mean quoted spread, ticks (raw) | 1.068 | 1.173 |
| Mean touch lots per side (raw) | 1290 | 1197 |

In R2 train **3.39% of one-second changes exceed 5 ticks but contribute 81.37% of squared changes**. Thus quoting a 3–6x increase as ordinary volatility would be misleading. The median does double on this half-tick grid, while the p95 stays at 2 ticks after screening: there are more everyday moves, plus a much heavier tail.

Sensitivity (all predeclared): excluding moves >3 ticks gives ordinary SD 0.916 vs 1.054 (+15.1%); >10 ticks gives 0.927 vs 1.373 (+48.1%), retaining more moderate jumps. Against duration-matched R1 first hour the primary increase is 17.0%. Basis-point SD is 0.922 vs 1.121; lower R2 price levels do not explain the increase.

The registered >=25% ordinary-SD hypothesis fails under the primary definition (observed ratio 1.200). This does not mean no increase; its measured size is closer to 15–20% under the stricter screens. On full R2 replay books the analogous 100 ms-grid ordinary SD is about 1.082 ticks, versus raw 3.806; that is a separate, strategy-interacted sensitivity, not a perfectly matched historical comparison.

## Are we capturing ordinary movement?

Reuse the two existing exact-policy npz records. Their final PnL and fill-ledger cash/inventory/volume reconcile to the recorded original full runs. These books include our impact. Valid market-only touch snapshots are resampled as-of onto 100 ms points, never backfilled from the future; absent, crossed or stale states are excluded. A fill's complete marked interval must avoid excluded/missing points. Ordinary screens use the same >5-tick one-second criterion and ±5 s buffer at this finer resolution.

| Existing strategy / order role | Retained lots at 5 s | Ordinary 1 s mark, ticks/lot | Ordinary 5 s mark, ticks/lot | Ordinary 30 s mark, ticks/lot |
| --- | ---: | ---: | ---: | ---: |
| HB5 / quote | 731976 | +0.208 | +0.213 | +0.291 |
| HB5 / take | 89451 | +0.601 | +0.653 | +0.107 |
| G / quote | 737154 | +0.190 | +0.167 | +0.233 |
| G / take | 154978 | +0.507 | +0.636 | +0.387 |

These are quantity-weighted signed future-midpoint marks from actual execution prices, not per-lot closed-trade profit. IOC entry crossing is already reflected in execution price; an aggressive exit still pays its own spread. Horizons have different retained samples. Marks overlap and must not be added together or multiplied by all volume to infer counterfactual PnL.

Answer: yes, partially. Ordinary quotes retain positive 1/5/30 s marks, while IOC trades capture larger short-horizon directional moves. At 100 ms IOC marks are negative (about -0.32 tick), then positive by one second: timing/horizon matters. Merely removing the single 60–70 min block still leaves quote 5 s marks slightly negative (-0.023 HB5/-0.049 G), because other jumps/whipsaws remain.

The actual continuous-account PnL increments outside that known block sum to +32638.52 HB5 and +70945.85 G. This describes existing account history; omitting a loss interval retrospectively is not a tradable strategy or evidence those profits survive a live gate.

## Where is the additional opportunity?

**First: improve quote selection while keeping queue position in ordinary conditions.** Even on screened ordinary intervals, HB5 quote 5 s marks sort by the already available forecast: against the forecast -0.057 ticks/lot (146159 lots), neutral +0.154 (169257), supportive +0.332 (416560). G gives -0.186/+0.126/+0.321. This supports a train-only ablation that limits inventory-increasing quotes against the forecast, keeping supportive quotes and allowing risk-reducing exits. The existing PULL mechanism and inventory limits are reusable; the parent parameter study already found train improvements from PULL, but did not establish out-of-sample robustness.

**Second: keep maker and IOC policies separate.** On ordinary intervals G executes about 155k retained IOC lots versus HB5's 89k, with similar five-second marks (+0.636/+0.653). Test the individual time/queue/calibration gates separately, using calibrated expected move after spread and latency, rather than treating higher volatility as permission to trade more. Selection and book impact change with added orders; the recorded markouts do not establish the profit on additional volume.

**Third: investigate slower reversal as an input to passive inventory control, not a blind crossing strategy.** After an ordinary 30 s move, reversing its sign has +0.230 tick mean next-5 s midpoint return on 2119 nonzero-signal observations in R2, versus +0.047 in R1. That is a descriptive association selected from the registered lookbacks/horizons. It is below even one contemporaneous half-spread (~0.539 tick), before latency or an exit spread. Simple next-second momentum is only +0.068 tick, also below the crossing cost. A separate train-only hypothesis could combine a slower reversal/inventory target with the existing fast forecast; the current feature set already contains short/long price changes, so an incremental contribution requires an ablation.

A global “quote wider because vol increased” response is not demonstrated here. The earlier parameter-only study found constant wider edges materially reduced train PnL. Queue loss, changed fills and exit costs must be measured in the actual simulator. A causal trailing-volatility condition can distinguish regimes, but is a different question from hindsight excluding jumps.

## Causal volatility and hindsight exclusions are different

Using trailing 30 s RMS of one-second moves strictly before the fill, with no retrospective jump removal, HB5 ordinary quote 5 s marks are +0.183 below 1.5 ticks volatility, +0.034 at 1.5–2.5, then -0.770/-0.319/-0.754/-0.769 in successive higher bins. These agree qualitatively with the parent volatility study. After excluding future large moves, those same higher-volatility cells can turn positive: the screen has removed the damaging outcomes. It must not be presented as an online classifier with those future outcomes available.

## Decision and limits

Archive this descriptive analysis. No strategy changed, no fitting/parameter search/backtest/submission was performed, and no active model is promoted. The new mechanism suggestions require the repository's mandatory Round 2 train-only expanding walk-forward comparison; default schedules and appropriate fit/label purging apply there.

There is no uniquely objective crash threshold. Results depend on the explicit screen; all registered sensitivities are retained. Market-only comparisons use historical train grids of different lengths, with a matched-duration check. Full execution observations are sampled and strategy-interacted. Overlapping labels/fills and a single public path do not establish independent trials or private-data performance. No improvement from the proposed variants has been measured.
