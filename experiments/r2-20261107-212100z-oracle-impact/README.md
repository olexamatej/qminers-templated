# Round 2 IOC hindsight — target 1.3 million

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member / model / effort: LufyCZ / gpt-6.1-sol / high. 2026-11-07 21:21 UTC.
Branch: `experiments/r2-20261107-212100z-oracle-impact`.
Parent: [full-tape IOC oracle](../../archive/round2/experiments/r2-20261107-210700z-oracle-ioc/README.md).
Baseline: `strategies/round2_hindsight_ioc.py`, SHA-256 `5d6ca9774ea768843db82698347e19673877fb49db7f45959210ae1c06c32f01`, net PnL 1137360.42, flat ending; original source/result retained in parent band-1000-dense-p2.

## Hypothesis

Replanning IOC paths against actual replayed books, instead of only the market-only reference, reduces execution shortfalls and costly inventory holds enough to reach at least 1300000 net PnL. All future full Round 2 tape knowledge remains explicitly authorized by the user. This is a full-tape oracle diagnostic overriding the usual train-only causal benchmark; no untouched holdout or submission claim.

Dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, all 2193064 events. Same native simulator, 5 ms latency, depth 20, free band ±100, hard potential ±1000, actual penalty 10000/s. Only IOC orders. Baseline is freshly reconciled through the collection pass.

## Proposed mechanism

Reuse parent penalty-aware DP and export helper. Replay the selected schedule, capture aggregated market depth immediately before each reference action opportunity (public callback at event i-1 for activation before event i), then replan using those conditional reference books. Keep true execution and account state in the simulator; do not treat planning values as achieved PnL. Try planning-penalty weights around the prior winner and retain all attempts. Iteratively use improvements as new references. Supplement with schedule edits if impact iteration stalls. Exact parameter choices and iterations will be logged before each measured batch. Require exported strategy parity and improvement over baseline; target >=1.3m. No global optimum claim.

## Results

Not run. Preserve all failed/no-gain attempts. Promote only an actually higher replayed net PnL.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 21:21 | LufyCZ / gpt-6.1-sol / high | Register full-tape impact refinement toward 1.3m | not run |

2026-11-07 21:23 UTC: user raised target to **1.5m** during the first batch. Initial refinement passes 1.3m; best first-round candidate experiments/r2-20261107-212100z-oracle-impact/iteration-1/p2/result.json is selected as the second conditional reference before new measurement. Next batch retains weights 1, 1.5, 2, 3 on the same slots and full-tape execution rules.

2026-11-07 21:24 UTC: supplementary send-time edits, registered before measurement: take iteration-1/p2 schedule (1342128.86), shift all requested callback times by −10/−5/−2/−1/+1/+2/+5 ms to the most recent real callback. Keep sign, limit, quantity and order ordering unchanged. Zero-offset control must reproduce every baseline metric. Score every edit through actual native execution; retain losing edits. This tests whether the reference DP's limited action times miss usable liquidity.

2026-11-07 21:26 UTC: iteration 2 failed to beat iteration-1/p2; fixed schedule retiming causes severe inventory drift. Next mechanism: retain all 42320 original opportunities and add globally spaced 20 ms reachable activation slots, reconstruct their conditional books against iteration-1/p2, then replan weights 1, 1.5, 2. This changes available decisions, not latency. New density logic has a latency-reachability self-check. Target remains 1.5m.

2026-11-07 21:28 UTC: while the dense grid runs, test a bounded schedule-edit family on iteration-1/p2. Reconcile actual fill cash, inventory and penalty against the engine, shrink requests to exact previously filled lots (zero-edit parity required), identify outside-band excursions returning to their identical starting inventory, and omit the worst 1/2/4/8/all negative-PnL excursions. A local accounting loss is only a proposal; score every edited schedule through the full simulator because shared-book effects can change later trades. Preserve failures.

Pruning control initially failed strict float equality: all fills, cash, inventory and other metrics matched, but fewer empty requests changed floating penalty summation by 1.8e-10. Diagnostic result is retained in pruning-1/omit-0. Reconciled control uses absolute tolerance 1e-6 for numerical metrics; only one losing excursion exists (−606), so evaluate the distinct omit counts 0 and 1 once each.

21:30 UTC: large-grid 1x candidate completed (1121960.97), but retained simulator/strategy context cycles kept its large value matrix alive into the next fit and caused memory pressure. Interrupted only the owned grid worker before the 1.5x result completed; retain that unfinished attempt. Explicitly release the post-replay context and collect cycles between candidates. Continue the remaining grid weights in a fresh process. Also test serial IOC execution (wait for the prior IOC to finish, preserve actual callback indices, use actual inventory) at weights 1/1.5/2 on the original slots; this directly tests overlapping-order fill assumptions.

21:33 UTC: register partial-exit rescue: recognize IOC requests intended to return expected inventory to the free ±100 band. If such an IOC cancels partly filled and actual inventory is still outside, send one retry from the next available public callback, only with no pending order, targeting ±100 with 20 ticks of extra slippage. Retry orders do not recursively retry. Test weights 1/1.5/2 on original slots against iteration-1/p2 reference. Actual fills, penalties and standalone parity determine benefit. This is execution work under the same full-tape objective.

21:35 UTC, premeasurement: full-hindsight schedule splicing. Capture each expert's actual filled-lot target trajectory and simulator PnL curve. Require its single-expert target controller (no retries) to reproduce the original within 1e-6 accounting precision. For fixed 30/60/120/300-second windows choose the expert with the highest observed PnL increment, reconcile target inventory at boundaries, and evaluate both no retries and up to two wider-price retries. Use iteration-1 weights 1/1.5/2/3 and rescue-20 weight 1 as experts. Actual account/fills/penalties and independent exported-file parity determine the score; the sum of independently selected expert increments is not claimed as achieved PnL. This selection deliberately uses all future knowledge as requested.

21:39 UTC: score-only inspection of the five measured expert curves yields descriptive sums of independently best increments: 1-second windows 1652724.68, 2-second 1539779.88, 5-second 1481155.76, versus 30-second 1419359.89. These are NOT achievable PnL claims. Register actual splicing on 1/2/5-second windows (same retry choices 0 and 2), using the same experts. Reuse earlier single-expert conversion controls only for byte-identical source hashes with freshly reconciled simulation metrics; save full target trajectories for evidence. This directly tests whether realized reconciliation costs leave >=1.5m.

21:42 UTC, premeasurement: 1-second naive switching performed poorly despite descriptive expert increments. Register a dynamic program over expert identity that subtracts C*absolute target-inventory change plus F per identity switch, with C in {0.5,1,2,5} and F in {0,250}; 8 paths. Use cent-rounded actual expert increments to suppress floating ties, cached byte-verified expert target trajectories, and the same actual target controller with two retries/20-tick retry limit. Small self-check verifies the DP changes its choice when switches are costly. Score real full-tape PnL and require exported-file parity; surrogate costs never change simulator settings.

21:43 UTC: small switching costs retain too much churn. Register costs 20/50 and a strict equal-target-inventory transition rule (cost sentinel >=1e6 forbids nonaligned changes), each with fixed switch penalties 250 and 1000. Score-only diagnostics of cent-rounded expert increments still exceed 1.61m under strict alignment, but this is not an achieved-profit claim; test all six through real execution and exact export parity.

21:45 UTC — root-cause correction before further measurement: PnL curves sample at 67+n*1000000 us, while expert selection used windows at n*1000000 us. Therefore bisect selected the preceding sample for each integer-second boundary, and the one-second selector applied the previous period's choice. This explains its severe gap; actual reported simulator PnLs remain valid. Fix both naive and cost-aware selectors to start at times[0]=67 us. Add a regression with nonzero timestamp origin where expert A wins the first second and B the second; old code wrongly selected A twice. Retest naive 1/2/5-second splices with correct clock before any new policy family. All earlier attempts retained and labeled as optimizer timing failures.

21:48 UTC: clock correction improves the 1-second splice but does not eliminate the shared-book gap; the sample-origin bug contributed but was not its sole cause. Register two further conditional reference paths, iteration-1/p1 and rescue-20/p1, at weights 1/1.25/1.5/2. Earlier iteration 2 used only the more conservative aggregate winner p2; these references explore the actual liquidity trajectory of more aggressive successful trades, which may expose a different useful local solution. Same IOC-only mechanism, real execution and exact standalone parity; target 1.5m unchanged.

21:50 UTC, premeasurement: aggressive-reference/p1 reaches 1423750.28 and rescue-reference/p1 reaches 1432750.45, both flat and exactly exported. Use the latter already-completed path as a fresh conditional reference before the other settings finish; test weights 0.75/1/1.25/1.5. This continues the same impact iteration without selecting from future unfinished outcomes. All prior candidates remain intact.

21:51 UTC: rescue-reference/p1.25 reaches 1454414.87 (cash 2116142, penalty 661727.13, inventory 0), independently reproduced. Register the same reference (`rescue-20/p1`) and same 1.25 planning weight with the existing partial-exit rescue at slips 20 and 100. This isolates tactical exit retry from the reference-path contribution; baseline remains the just-measured no-rescue 1454414.87 setup. Both retries retain actual 5 ms delay and full actual slippage cost.

21:52 UTC: next conditional iteration's 1x candidate reaches 1461884.68, flat, exact export. Register a coarse 60/120-second splice of the improved path family (rescue-reference-2/p1, rescue-reference/p1.25, rescue-reference/p1, aggressive-reference/p1.25, iteration-1/p3). Coarse splices had the smallest measured shared-book gap; fine selectors were counterproductive. Reuse unchanged controls only where source hashes and fresh metrics match, validate all new experts, use the corrected 67-us clock, and score both existing retry modes. All new evidence remains full hindsight, not generalization evidence.

21:53 UTC: rescue-reference-2/p1.25 reaches 1471692.08, flat and exactly exported. Register a further conditional pass from that completed path with weights 1.1/1.25/1.4. It is chosen before the pending coarse splice outcomes; all execution/risk settings stay fixed. The exit-retry ablation on the earlier best reduced net PnL and is retained as a negative result.

21:55 UTC: improved-path 60-second splice reaches 1492698.93, flat and exactly reproduced. Register the identical coarse splice family with a sixth expert, rescue-reference-2/p1.25 (1471692.08), which was not completed when the prior expert set was chosen. Reuse the five already captured and controlled expert target/curve records under byte-identical source hashes, identical fixed data hash/config and unchanged simulator sources in this worktree; capture/control the new expert. This avoids rerunning unchanged control evidence. Evaluate 60/120-second windows and both existing retry modes.

## Completed result — 2026-11-07T21:58:35.867158+00:00

**Decision: promote the selected oracle reference. Both requested thresholds (1.3m, then 1.5m) are achieved.**

The final standalone [round2_hindsight_ioc.py](../../strategies/round2_hindsight_ioc.py) scores **1502597.57 net PnL**, ending flat. It is byte-identical to [splicing-expanded/window-60-retry-0/strategy.py](splicing-expanded/window-60-retry-0/strategy.py). SHA-256 `64a4e7e6a6791ba23b7a9c915b009de9e6d9ce0eea98428a6821c01b4deb481d`; 129364 bytes; 5320 IOC requests. It contains one no-argument BaseStrategy subclass and embeds its full future-dependent schedule. No market making or passive LIMIT orders.

| Metric | Original oracle baseline | Selected oracle |
| --- | ---: | ---: |
| Net PnL | 1137360.42 | 1502597.57 |
| Improvement | — | +365237.15 / +32.11% |
| Cash | 1579067 | 2205041 |
| Inventory | 0 | 0 |
| Actual penalty | 441706.58 | 702443.43 |
| Filled order IDs | 4941 | 5319 |
| Traded lots | 434992 | 523496 |

All real scores include the unchanged 10000/s outside-band penalty, 5 ms send latency, full shared-book effects, and original hard potential limit ±1000. The selected schedule pays 702443.43 penalty; this is deliberately tolerated because the resulting cash profit is higher. The planning penalty weights never alter actual simulator rules.

### What contributed

1. Replanning against depth observed in actual reference-path replays materially improves over the original market-only approximation. Exploring aggressive reference trajectories mattered more than repeatedly following only the aggregate best conservative path.
2. A partial-exit retry generated a useful reference trajectory, although applying that same retry directly to later winners hurt. Its ablation failures remain recorded.
3. The selected strategy uses a full-hindsight **60-second expert selector with no retries**, using six improved reference paths. Expert identity is selected using full future PnL increments. Inventory is reconciled through actual private fills during construction, then the exact resulting IOC requests are exported. No predictor or private-data performance is claimed.
4. The final selector uses windows anchored at the true 67-us sample origin. The nonzero-origin regression prevents the discovered one-period alignment error. Correcting that bug did not make fine selectors superior: book-state transfer and frequent switching still hurt. Those failed optimization paths remain real measured outcomes.

### Verified progression

| Source / mechanism | Achieved net PnL |
| --- | ---: |
| Original parent oracle | 1137360.42 |
| Conditional impact iteration-1/p2 | 1342128.86 |
| Aggressive rescued reference / 1.25 planning penalty | 1454414.87 |
| Next conditional reference / 1.25 | 1471692.08 |
| Five improved experts / 60 s | 1492698.93 |
| **Six improved experts / 60 s, no retries** | **1502597.57** |

### Evidence and reproduction

[selection.json](selection.json) ranks 88 completed candidate records, including poor edits and diagnostic controls; it records every source path, source hash, metrics and whether explicit export parity was required. [provenance.json](provenance.json) records source identities, exact Git history, model/effort, data hash and final CLI command. Each candidate directory contains its own source/result; [diagnostics](diagnostics/) retains all phase stdout/stderr, including failures. Intermediate field headings are progress notes; immutable run artifacts and commit timestamps identify the measured versions.

The optimizer's final standalone replay matches **every SimulationResult field exactly**. A further standard CLI replay of the promoted file also matches every field exactly. Original [CLI result](final-verification/result.json), [metadata](final-verification/metadata.json), and [PnL curve](final-verification/pnl.csv) are retained. The CLI uses normal automatic native selection, with source-hash invalidation intact.

To verify the final file, run the command in provenance.json using the canonical full Round 2 CSV snapshot. To regenerate selection, follow phase commands in each reference/request JSON and the premeasurement progress notes above. Parent market-only/dense caches are derived from the locked full tape and can be reconstructed with the parent's max_gain replay helper and recorded dense-windows.json. No data are fitted from another round.

### Checks and failed approaches

- Full data SHA-256 verified at each optimization entry; native module asserted and build restored before runs.
- Depth aggregation, penalty-aware DP/brute-force checks, density reachability, switch-cost DP checks, and the nonzero timestamp-origin regression pass.
- Every parent/conditional/spliced policy claiming export parity was independently replayed from its standalone file. Single-expert target controls pass, with 1e-6 used only when removing empty requests changes floating penalty summation at ~1e-10.
- Standard CLI promoted-file equality, source hash, one-class constructor, IOC-only AST, allowed import surface and <1 MiB checks pass.
- Fixed global timing shifts produced severe inventory drift and losses; retained, not promoted. Losing-excursion pruning improved only 606. Denser grids, serial decisions, fine splices and switching surrogates did not reach the target by themselves.
- A large-grid fit was interrupted for retained-array memory pressure, with no invented score; its [failure record](grid-20ms/p1.5/outcome.json) and the resumed candidates remain. Context cleanup fixed the offline memory retention. This does not affect the bounded final strategy.

### Limits

This is an achieved **lower bound** on the full simulator optimum, not a global optimality certificate. It intentionally uses the entire future public tape, including previously named validation/test segments, under the user's explicit authorization. It is not an out-of-sample prediction result. The exported callback-index schedule fits this exact tape; no claim is made for another tape, live trading or organizer-private data. No submission or network action was performed.

| Final attempt | Member / model / effort | Result |
| --- | --- | --- |
| Full-tape continuation toward 1.3m then 1.5m | LufyCZ / gpt-6.1-sol / high | Target achieved; exact standalone and CLI parity; promote oracle reference |
