# Public Round 1 artifact: useful evidence and next experiments

Reviewed 7 November 2026 by **Padias (Matyas), gpt-6-astra, high reasoning**. This is a source review and implementation assessment, **not a new trading experiment**. No strategy was changed, fitted, backtested, promoted or submitted.

## Source and provenance

- [Published artifact](https://claude.ai/artifact/BsvMM3h2WtDUmcDYNRjUi8), titled **Round 1 Live Screen**, retrieved around 14:45–14:46 UTC. It presents Qminers/Matfyz branding; authorship and the calculation pipeline were not independently authenticated.
- [Archived served HTML](source.html), version path `_f/1794062343-3927/`, artifact UUID `58177425-0d58-4316-80f3-d3b6bf916d0d`. Saved UTF-8 file SHA-256: `96713c21f727ebaab5143e5037bb60afb97c8c4028e7426cbf4822c11b2d1ed5` (91,438 bytes). The archive contains executable presentation code; treat it as source evidence, not a strategy dependency.
- Evidence locations: status-report slide; `const DATA` (`step_s`, `duration_s`, `mid`, `books`, `stats`); `const PNL` (`pts`, `summary`); countdown `tick()`; decorative-book `breathe()`.
- This is a static embedded dataset, not a live market or leaderboard feed. The animation and clock update locally; the displayed market/score data are hardcoded.

## What it publishes

| Published item | What we can take from it | Limit |
| --- | --- | --- |
| One-tick spread reported for 93% of time | Prioritize FIFO execution, fill quality and inventory turnover; at one tick there is no non-crossing integer price inside the spread | Aggregation method is absent; do not substitute it for train-only measurement |
| 4,411,336 events over 12,000 seconds; 375,234 trades; 13,446,993 lots | Broad workload and turnover context | Event count/duration are consistent with our registered Round 1 input, but the artifact supplies no CSV hash or trade-count methodology |
| Three book examples, with large queues at the touch | Queue-aware decisions are plausible research targets | Three selected snapshots establish neither typical queue size nor future fill probability |
| 34 teams; best-per-team mean 344,195, median 363,894, SD 142,817; leader 650,611 | A dated public-score benchmark | Not private ranking, not a target for parameter fitting, not directly comparable to our shorter local windows |
| Status slide says the leader changed seven times, 22/34 teams exceed half its score, and the top five are within about 25% | Public standings were competitive | No individual team history is provided to independently check these statements |

The status slide says **published 15:31**. The last embedded PnL observation is **15:27:15 Prague time** (`927.25` minutes after midnight). The mean curve changes cohort size from one to 34 teams; its upward path cannot be interpreted as a fixed group improving, and its SD band is cross-team dispersion rather than uncertainty in one strategy's PnL. A leader score alone cannot identify its mechanism.

The countdown targets **18:00 on the viewer's local date/timezone**, not an explicit Prague timestamp. This agrees with the supplied Round 1 schedule for a Prague-local viewer, but it is not an authoritative deadline service. The opening order-book animation uses `Math.random()` and contains no market signal.

## Recommendation

Continue from the existing capacity-sized `InventoryMarketMaker`. It already preserves same-price orders and reserves pending/canceling exposure. The useful next changes are more specific than simply adding inventory control or queue persistence:

1. **Safe replacement overlap:** remove the blanket same-side cancel barrier only when capacity remains after reserving all old and new residuals. Test whether it reduces unquoted time without penalties. This is the smallest isolated hypothesis; it may have little effect when capacity is fully allocated.
2. **Queue-aware adverse-selection gating:** condition withdrawal on spread, queue position/age and recent signed flow, with labels that respect the 5 ms action delay. Compare with both the ungated maker and a participation-matched random filter so avoiding trades alone is not mistaken for signal value.
3. **Stable shrink target:** retain a fixed reduced quantity during a moderately adverse signal episode, preserving priority; avoid recursively shrinking after every confirmation and prevent immediate replenishment from undoing the reduction. Compare against both full cancellation and the previous shrink implementation.
4. **Directional queue persistence:** retain an otherwise acceptable near-front quote briefly when chasing the touch would discard useful priority. Keep hard exits for adverse price changes. This is lower priority because the old persistence evidence is weak.

[Implementation notes](implementation-notes.md) link exact reuse targets, previous receipts, known failures and falsifiable acceptance criteria. In particular, earlier shrinking variants did not beat their cancel baseline, and the canonical replay named “modify” had pulling disabled. Its result is therefore not evidence that shrinking works. The higher-scoring archived QueueMarketMaker also changed risk behavior and incurred penalties; it does not isolate FIFO queue value.

For each follow-up: register one hypothesis, freeze the baseline/settings, use chronological TRAIN blocks with causal features and boundary label purging, then evaluate the frozen candidate under the existing validation policy. Keep zero penalty and drawdown constraints explicit. No current proposal is a demonstrated improvement.

## Exposure and non-conclusions

Reading the user-requested artifact exposed a 2,401-point, five-second price series spanning the full advertised tape, whole-tape summary statistics and three books (one in validation). The parent extraction returned that series into context before it was suppressed in subsequent inspection. This is an additional public-source exposure, not a claim of untouched validation/test data. Dataset identity is consistent by metadata but not hash-proven. No local raw CSV or reserved suffix was newly replayed or analyzed; no new price-path statistics, fitting or trading rules were derived from the published path.

Keep the existing split boundaries and historical exposure audit. Do not hardcode times, price extrema, a drift direction or future turning points from the artifact. Five-second samples cannot measure a five-millisecond execution edge. Public summary statistics motivate hypotheses; native event-level results establish whether a proposed mechanism helps.
