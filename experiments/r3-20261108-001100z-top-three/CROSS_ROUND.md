# Why Round 3 looks worse than Round 2

Analysis: LufyCZ / gpt-6.1-sol / high, 2026-11-08. This is a diagnosis of frozen strategies, with no policy changes, offline fitting or tuning. Scope: Round 3 train and historical Round 2 reproduction only. [Machine-readable analysis](cross-round-analysis.json), [ten parity-checked diagnostics](diagnostics/), [source and raw schemas/hashes](diagnostics/verification.json).

## The headline overstates the decline

The earlier joint6 **495302.83** was a **100-minute continuous Round 2 replay**. The new **165590.00** is the sum of **five fresh accounts covering 37.5 minutes**, approximately [1350,3600) s, within Round 3 train. These differ in duration, market coverage, account continuity and warm-up. Scaling the shorter total to 100 minutes does not recreate a continuous replay.

Using the same frozen source and matching five-fold protocol:

| Model | Round 2 | Round 3 | Change |
| --- | ---: | ---: | ---: |
| joint6 | 182303.64 | 165590.00 | −9.17% |
| joint5 | 181305.64 | 163952.00 | −9.57% |
| filltox | 178023.00 | 160362.72 | −9.92% |

The new account settings, 5ms latency and source weights match the old policy. For joint6, observation-only native reproductions match **all ten original folds exactly** on net PnL, penalty, filled-order count, traded lots and closing inventory. This rules out an economic reproduction mismatch for these recorded settings/windows. It does not audit the remote worker beyond the matching outcomes.

Joint6's 16713.64 decline has this arithmetic bridge, holding Round 2 gross PnL per lot fixed for the volume step:

- **8730.49** from fewer own traded lots: 452650 → 431012 (−4.78%).
- **7814.51** from lower gross PnL per lot on the remaining volume.
- **168.64** from additional inventory penalties: 331.36 → 500.

These components sum exactly to the decline; the first two are an order-dependent accounting bridge, not independent causal effects. Net PnL per traded lot falls from 0.40275 to 0.38419 (−4.61%). Penalties explain only 1% of the total loss.

## The market changed around the same policy

The following statistics use the same **2249 one-second samples at 1351…3599 s**, not the full tape. Book statistics are regularly sampled, not exact event-time integrals. Profile manifests fix train-only scope, source/output hashes, missing-book treatment, units and retrospective fields.

| Market statistic | Round 2 | Round 3 | Interpretation |
| --- | ---: | ---: | --- |
| Events/second | 365.1 | 401.0 | 9.8% more feed activity |
| Matched market lots/second | 1158.3 | 1164.6 | Essentially unchanged (+0.55%) |
| RMS one-second mid move, ticks | 3.365 | 4.215 | 25.3% larger moves |
| One-second absolute moves ≥10 ticks | 36 | 57 | More large moves |
| One-tick spread share | 86.84% | 82.44% | Fewer narrow-spread observations |
| Mean spread, ticks | 1.181 | 1.234 | Wider average spread |
| Median touch bid lots | 736 | 584 | 20.7% thinner best bid |
| Median touch ask lots | 761 | 510 | 33.0% thinner best ask |
| Mean total visible lots, both sides | 5624 | 9662 | More depth away from the best prices |

Round 3 is **busier, more volatile and thinner at the touch, with more liquidity further away**. Calling it simply “less liquid” or “deeper queues” would lose that distinction. Market traded volume is stable, so there is no evidence that a broad collapse in market activity caused the lower own turnover.

These differences alone do not identify a causal trading mechanism. The unchanged strategy's observed response below connects them to execution.

## The volatility gate changes our execution mix

Joint6 measures event-mid realized volatility over two seconds and uses the fixed threshold `VG_TH=1.5`. When gated it disables passive quotes (`VG_RED=0`, `VG_WIDE=0`) while retaining aggressive takes, using a smaller take margin, zero volatile-state cooldown and the extra HB25 trigger.

| Joint6 observation, matching five folds | Round 2 | Round 3 |
| --- | ---: | ---: |
| Time gated | 13.06% | 29.76% |
| Passive-quote filled lots | 354782 | 208886 |
| Forecast-take filled lots | 92771 | 218998 |
| Jump-take filled lots | 4826 | 2631 |
| Forecast-take orders sent | 743 | 1755 |

Gate time more than doubles; passive filled volume falls **41.1%**, while forecast-take filled volume increases **136.1%**. Thus the apparent small change in total turnover hides a large change from passive to aggressive execution. The source establishes the gate's quoting behavior; these observations do **not** estimate what disabling or changing the gate would earn. No such ablation was run.

## Actual fill quality deteriorates

Markout is `sign × (future market mid − actual fill price)`, lot-weighted. It already includes entry spread cost, excludes labels that would pass the observed endpoint, and does not include the eventual exit. Quotes/takes are the strategy's order-purpose tags; a submitted LIMIT is not assumed to be passive liquidity at activation. Markouts overlap and **must not be added as a PnL decomposition**.

| Fill-purpose markout, ticks per lot | Round 2 | Round 3 |
| --- | ---: | ---: |
| Quotes, +200ms | +0.286 | +0.200 |
| Quotes, +1s | +0.154 | −0.003 |
| Forecast takes, +200ms | +0.389 | −0.037 |
| Forecast takes, +1s | +1.007 | +0.545 |
| Jump takes, +1s | +3.403 | +9.496 |

The retained quote fills lose essentially all their average one-second markout. Forecast takes still have positive one-second markout, but it roughly halves, and their average 200ms markout turns slightly negative. Jump fills become more favorable per lot but are rarer and small in total volume; they do not compensate for the much larger execution streams.

This supports reduced fill quality and changed trade selection/timing as the next area to investigate. It does not isolate whether latency, inventory conditioning, HB25-triggered orders, quote cancellations or changed forecast calibration is responsible. The actual five-ms latency was unchanged; the opportunity can still change within that latency.

## The forecast has not broadly stopped working

On callback-spaced 100ms samples after a 60s warm-up in each fold, the frozen IFJ forecast's correlation with `mid(t+505ms) − mid(t+5ms)` is **0.186 in R2 and 0.329 in R3**. Inside gated samples it rises from 0.166 to 0.391; in calm samples it slips from 0.223 to 0.206.

This is descriptive prediction evidence from each own-impact replay, without fitting anything, not an independent no-impact forecast study or proof of stronger executable alpha. The regime mixture and label distributions differ. Nevertheless, these observations contradict a simple claim that the entire predictive signal collapsed. Better aggregate correlation coexists with worse actual fill outcomes.

The weights and execution thresholds were selected on heavily explored Round 2 data. Some regression toward weaker performance on a new tape is plausible; this analysis does not quantify an overfitting penalty separately from the market change.

## Profit now relies more on inventory revaluation

An exact accounting identity, using the preceding observable public market-only mid for fills and repricing inventory at each valid public midpoint, reconciles to simulator net PnL:

| Component | Round 2 | Round 3 | Change |
| --- | ---: | ---: | ---: |
| All fills marked to preceding public mid | 131724.0 | −15635.0 | −147359.0 |
| Inventory repricing as mid changes | 51139.0 | 182016.5 | +130877.5 |
| Terminal sweep value versus last mid | −228.0 | −291.5 | −63.5 |
| Inventory penalty | −331.36 | −500.00 | −168.64 |
| **Net** | **182303.64** | **165590.00** | **−16713.64** |

The fill component includes spread paid by takes; negative immediate marking does not make takes losing trades, since their subsequent forecast gains enter inventory repricing. The split depends on the marking convention. It shows the new policy mix requires much more subsequent price movement to repay entry costs; it does not identify separate strategy profits.

The decline is not uniform. Joint6's per-fold changes are **−21651, −20776, +16762, −4796, +13748**. The first two windows lose 42427 together; later windows recover much of it. R3 folds 3 and 5 account for 60% of R3 net PnL and have 55%/41% gate time. A single total hides this regime dependence.

## What this supports next

Preserve joint6 as the measured reference. The next bounded experiment should distinguish **which aggressive orders retain enough post-fill edge, and which passive fills become adverse**, while keeping the five-fold expanding train benchmark. Compare candidate changes with their control, including turnover, gate time and markout; avoid choosing a new volatility threshold from this descriptive report alone. An offline forecast refit can be a separate experiment, but the current evidence does not make wholesale loss of signal the leading explanation.

No strategy was tuned or promoted. Round 3 validation/test and the competition submission API were not used.

## Reproduction and checks

Existing R2 sources/results: [`joint7_runner.jsonl`](../r2-20261107-211600z-regime-switch/results/joint7_runner.jsonl), [`joint6_runner.jsonl`](../r2-20261107-211600z-regime-switch/results/joint6_runner.jsonl), [filltox outcome](../../archive/round2/experiments/runs/20261107T220259825131Z-dd3c6fdfe363/outcome.json). Source identity is in [selection.json](selection.json). Main cross-round source is frozen joint6 SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`.

The [diagnostic harness](diagnose_transfer.py) has assertions for native backend, exact frozen source hash, saved fold outcomes, inventory/cash consistency, traded-volume reconciliation and exact PnL identity. All ten folds passed. [Raw arrays](diagnostics/raw/) preserve fill rows, market-mid changes and observed state samples; [verification](diagnostics/verification.json) records their schema/hashes. Replays do not alter order decisions; the initial harness code is recorded before measurement in commit `b800253f` (later changes only retain raw arrays with the report).

Run a single diagnostic in a fresh output checkout from the repository root:

```bash
uv run --no-sync python -m experiments.r3-20261108-001100z-top-three.diagnose_transfer --round 3 --fold 1
```

Saved diagnostic JSON files refuse replacement. Recompute the derived cross-round analysis from saved raw arrays plus the local profile packs:

```bash
uv run --no-sync python -m experiments.r3-20261108-001100z-top-three.summarize_transfer --profile-root /absolute/main-checkout/data/quant
```

The profile commands were `python -m tools.profile_data --input data/round3.csv.gz --out-dir data/quant/round3-train --end 3600` and the identical historical R2 invocation using `data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz` and `data/quant/round2-train-comparison`. [R3 manifest](diagnostics/r3-profile-manifest.json) and [R2 manifest](diagnostics/r2-profile-manifest.json) preserve precise scope and output identities. Native backend was verified before all measurements. Bulk ignored profile packs can be regenerated; compact supporting evidence is retained here.
