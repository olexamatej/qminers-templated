# Track AC research ledger

Started 2026-11-07 17:20 UTC. Scratch-only; no Git changes or submissions. Maximum two worker processes.

## AC01 — generator calibration (planned)
Hypothesis: independent insert/IOC arrivals, observed placements, rounded-lognormal sizes, and independently scheduled lifetimes suffice to reproduce the broad book regime. Fit only R1 a (<2400s); compare b/c without refitting. Old tape estimated separately.
Mechanism: causal touch-relative placement, FIFO book, cancel at birth plus sampled lifetime, seeded NumPy.
Verification: deterministic bytes; CSV shape/order/unique IDs; simple FIFO examples; compare custom replay with native no-trade snapshots; compare spread, queues, mid-change rates and native strategy PnL. Results pending.

## AC02 — robustness grid (planned)
Hypothesis: HB6 benefit persists across scaled rates, sizes, lifetimes and IOC share, but fixed forecast scales or take gates may fail.
Mechanism: paired seeds across independently changed generator parameters; frozen HB1/HB2/HB6/queue_mm on identical tapes. All runs via supplied harness, `PUSH1M_DATA=<synthetic>`, `all`. Results pending.

## AC01a — spread-only placement (completed, rejected as calibration)
Premise: spread-conditional touch placement plus independent arrivals/sizes/lifetimes reproduces book dynamics.
Result, 40min seed6101: spread1 97.894%, mid-change 0.832/s, touch q50 1045, n50 19 vs real-a 93.020%, 2.577/s, q50 904, n50 16. HB1 183152, HB2 172518, HB6 196208, queue_mm 195497; all penalties zero. PnL too high and forecast relation wrong; HB6 skill gate reaches zero. Preserve `generator_marginal_v1.py` and `calibration_v1.json`.

## AC01b — imbalance-conditioned placement (in progress)
Mechanism: fit placement conditional on spread and side-oriented order-count imbalance deciles, using a only. Result so far: spread1 94.846%, mid-change 1.791/s, q50 1040, n50 19. Improves but mid dynamics still too slow. Native generator checks pass on 877 independent no-trade snapshot samples, matching all touch prices, queues and counts.

## AC01c — test the shared memoryless-placement premise (planned)
Both placement kernels underproduce mid changes. Apply attack-the-premise: real insertion-price residuals show persistence (raw G lag1 .316, lag20 .226); test whether persistence remains after conditioning on spread and order-count imbalance, against generated data. If so, fit a latent diffusing price rather than another memoryless book kernel. This is an inferred stress model; organiser origin remains unknown.

## AC01c — memoryless premise rejected
After fitting the ni-conditional mean on a, real limit-price residual lag1 correlation remains .153, lag20 .093; ni-generator equivalents are -.002/-.002. Quote-center 1s variogram is .880 ticks² real vs .227 synthetic. `premise.py` reproduces the test.
New mechanism: latent Brownian quote center, volatility inferred from a's 0.5–5s insertion-center variogram; a-only scalar Kalman smoothing estimates placement widths, using rounded-interval likelihood. Inferred sigma R1 .977 ticks/sqrt(s), old .534. No strategy PnL used to fit generator.
Initial latent seed6101 (40min): R1 spread1 95.814%, mid-change 2.522/s, q50 847, n50 15; old spread1 61.864%, mid-change 1.951/s, q50 537, n50 18. R1 dynamics much closer; old mismatch remains substantial. Scoring pending. Width-support and old lifetime censoring are hypotheses to check, not organiser claims.

## AC01d — old tape cancellations and price-width support (completed)
All 389189 old-a cancel rows target live orders; 41937 G orders instead fully fill and never receive cancel rows. Fit independent lifetime using right-censored fill/open orders: exponential-sum means .0354+.7569s (uncensored cancel-only fit .0381+.6615s). Generator now omits dead cancels for old, retains scheduled dead cancels for R1.
A-only interval placement likelihood favors minimum signed G width .5 in R1, consistent with side-directed floor/ceil placement; narrow IOC widths deconvolved for center estimation uncertainty. This is an inferred law, not verified origin.

## AC01e — IOC-linked latent price innovations (completed fit; primary model frozen next)
Event study on a: signed inferred center response over [-1,+1]s around IOC .2905 R1, -.0075 old; around limit sign approximately zero. This is an association; it does not establish whether IOC flow drives latent changes or co-moves with them.
R1 size bins (raw IOC lots) signed response: 1–9 .059; 10–29 .132; 30–59 .166; 60–99 .275; 100–199 .402; 200–499 .458; 500–999 .856; >=1000 .955. Fit J=.03010*side*sqrt(min(q,1000)) on a. This has lower event-study residual MSE 1.835 than fixed signed jump .2905 (1.879), so choose sqrt based on event-study fit, not strategy PnL. Retain fixed jump and independent full-variance Brownian as structural model stresses. The inferred jump variance slightly exceeds the coarse variogram estimate; residual Brownian sigma floored at .1, explicitly a calibration limitation.
Fixed-jump pilot: HB1 141087, HB2 145169, HB6 144585, queue_mm 142417; HB6 take volume 16559 vs real-a 73100. Real matching failures remain visible; a successful mid/spread match alone is insufficient.

## AC02 — primary robustness grid (running)
Frozen before grid outcomes: 22 scenarios × three common-prefix seeds (6101/6102/6103), 2400s each, four frozen policies; two worker processes, serial strategies within each tape. `grid_manifest.json` records every case. Primary impact law is sqrt-clipped by a event-study fit; shifted width chosen by a-only placement likelihood. `calibration_final.json` is frozen. Initial base seed6101: HB1 129037, HB2 132555, HB6 141802, queue_mm 113601; penalties 100/0/150/100. This still overestimates passive-strategy PnL relative to R1, so the grid will be interpreted as sensitivity evidence with calibration gaps, not proof of private-data performance.

### AC02 intermediate observation, 17:46 UTC
Three-seed primary base PnL means: HB1 129596, HB2 134544, HB6 142059, queue_mm 114853. HB6 wins against HB2 and queue_mm in all base seeds. Rate ×0.5 and ×2 and size ×0.5/×2 completed seeds also preserve HB6's lead. These are descriptive grid results, not final conclusions; other scenarios still running. Planned next: component ablations on losses/borderline regimes, exact-PnL-parity observation diagnostics, then fresh-seed confirmation of worst failures.

## AC02 — complete primary grid, 18:06 UTC
All 66 tapes / 264 native strategy runs completed. Complete table is generated in SUMMARY.md from results/grid.jsonl. HB6 wins all seeds of the core rate, size, lifetime, IOC-share and combined liquidity changes. Three-seed exceptions: fixed IOC jump loses to HB2 (all 3 seeds); independent latent price loses to queue_mm (all 3) and mean HB2; fast +.5 tick/s trend loses to HB2 on 2/3 seeds with a small mean deficit. These are frozen-model stress outcomes, not private-market performance claims.

## AC03 — component diagnosis (running)
Hypothesis: structural failures come from fixed passive forecast/ENTRY or the take policy rather than absolute OPPQ_LO=30 alone. Mechanism: remove passive forecast, all forecast decisions, takes, ENTRY, global skill gate, tail calibration, q30 gate, or 100ms post-change gate, one intervention at a time. Seed6101 discovery, then confirm important deltas on other seeds. Native observation-only strategy must reproduce all accounting exactly; diagnostics record raw/gated forecast, beta, cal_r, touch quantities, and actual fill markouts.

## AC04 — fresh-seed confirmation (planned, manifest frozen)
Four fresh seeds 7101–7104 for base, fixed-jump, independent-price and fast-uptrend scenarios. Frozen policies and generator parameters; no tuning after seeing new seeds. Report seed-paired deltas and wins without claiming private-data significance.

### AC03 first diagnostic correction, 18:08 UTC
On independent-price seed6101, original HB6 149757 vs queue_mm 155046. Removing fair forecast: -15812; all forecast decisions off: -11124; no ENTRY: -941; no takes: -240; no skill gate: exactly 0; OPPQ=0: -12; TSL=0: +20. Turning off take calibration: -11417 (267 takes vs original 7). Thus the forecast and ENTRY help within HB6, and q30/takes do not explain its remaining deficit. The initial forecast-mis-transfer hypothesis is insufficient. Test the inherited edge differences vs queue_mm: HB6 reducing edge .1 vs queue_mm .2; EDGE2 .5 vs .6. Add individual edge interventions and a forecast-off, queue-edge control; require exact queue_mm accounting for that control before interpreting it.

### AC03 component sweep complete, 18:15 UTC
All 80 single-component native runs completed. Full seed6101 delta table is in MECHANISMS.md / results/ablation_summary.json. Independent-price: no_fair_forecast -15812, forecast_off -11124, no_take -240, no_ENTRY -941, no_SK 0, no_CAL -11417, OPPQ0 -12, TSL0 +20. Fixed-jump: no_take +2203, no_ENTRY +39, no_CAL -4566, OPPQ0 -611, TSL0 -5229. Thus positive forecast skill does not guarantee winning against queue_mm; removing all prediction is not itself a fix inside HB6's more aggressive inherited edges. Controlled edge and exact HB2/queue policy tests now run across all three primary seeds.

### AC03 policy economics and edge controls, 18:20 UTC
All 36 edge/exact-policy controls complete across three seeds; edge_table.txt / results/edge_summary.json retain deltas. Merely setting EDGE_RED .2 or queue edges worsens HB6 in the independent-price model (-3649/-4414 mean), while the full queue policy improves it +3253. Controlled HB2 restoration gives +3692 in fixed-jump, +722 independent, +376 fast-uptrend, exactly the primary comparator gaps. This is an interaction, not a single harmless edge retune.
Independent-price seed6101: HB6 303746 lots, .4930 PnL/lot, 8669 cancels vs queue_mm 355664 lots, .4359 PnL/lot, 6664 cancels. HB6's improved per-lot economics do not offset 14.6% lower volume. Fixed-jump: HB6 368058 lots at .3822 vs HB2 353276 at .4085. Taking increases volume but lowers its value; removing takes improves HB6 +2203 on that seed. Final diagnostics and exact accounting audit pending before reporting markouts.

### AC04 partial fresh-seed correction, 18:25 UTC
Fresh base seeds7101–7104 all beat HB2 and queue_mm. Fixed-jump fresh mean HB6 145014 vs HB2 144686 (+327), winning 2/4, so the primary all-three loss is not confirmed as a stable mean deficit. Do not call fixed-jump a robust negative result. Independent-price first two fresh seeds lose to queue_mm by 5916 and 6072. Remaining fresh independent/trend runs still pending. Both source checkout and bound workspace preflight remain clean at their initial HEADs; no Git changes or submissions.

## AC04 — complete fresh confirmation, 18:28 UTC
All 16 additional tapes / 64 native policy runs completed. Fresh base HB6 136743 vs HB2 129299 and queue_mm 110288, wins 4/4 against each. Independent-price HB6 147774 vs HB2 150126 and queue_mm 151778, losses 4/4 against each. Together with primary seeds, independent-price loses to queue_mm 7/7. Fixed-jump fresh mean is +327 over HB2, wins 2/4, so its initial -3692 mean does not confirm. Fast-uptrend fresh mean is +2701 over HB2, wins 4/4, so its initial -376 deficit also does not confirm. Do not present either as a stable failure.

## AC05 — final verification complete, 18:28 UTC
458 primary, confirmation, ablation, edge-control and diagnostic native runs in the final audit, zero errors. This excludes 40 retained pilot runs and no-trade verification replays. All generator/tape/strategy hashes match. All 14 observation-only runs reproduce PnL, cash, inventory, filled-order count, traded volume and penalty exactly. Eighteen HB2/queue policy controls reproduce the corresponding comparator accounting exactly. Full synthetic no-trade native replays agree with generated touch prices, touch quantities and touch order counts at 93134 sampled states across base, old, thin and deep tapes. Deterministic seed, CSV chronology/IDs/cancel semantics, FIFO examples and full-field CSV round-trip checks also pass.
R1 train-prefix hash remains fd2ca8719a58eb9c94ec6489224709368ceeedeefd86e021fcbf953ff8d13b40. Old source hash matches dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08. No R1 suffix was read. All new fits use a only; b/c source-law diagnostics do not change the generator. Their signed IOC/center responses are .2695/.2544 ticks and observed sqrt-size slopes .02746/.02668 vs a-fitted .03010, preserving the positive association at slightly lower strength.

## Final decision
Deliver the generator and evidence as a conditional robustness experiment. HB6 is robust to the tested scale changes in this family, but the independent-price counterexample persists on fresh seeds despite positive global forecast skill. No strategy promotion or universal retune. No Git changes, submissions, external publication, or work outside AC. The source checkout and bound workspace remained clean at the read-only preflight check at 18:25 UTC.
For rejected-model replay, use the source snapshot matching a tape receipt's generator_sha256 and that receipt's embedded calibration/params. The v1 CLI can read calibration_v1.json explicitly. Receipts retain their original inputs even where the current default calibration evolved.
