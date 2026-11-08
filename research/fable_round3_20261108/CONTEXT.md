# Qminers Round 3: evidence brief for the one-shot Fable design request

Read with [PROMPT.md](PROMPT.md). Assembled from the local repository on 2026-11-08; inspected checkout HEAD `beb1b477`. This is a synthesis of existing documents and strategy source, not a new experiment, exhaustive re-audit of every archived run, or claim that all reports are equally reliable. No raw tape analysis or new economic replay was performed to prepare it.

All information necessary to reason about the requested designs is included below. Links identify original evidence for the later repository agent. Fable need not fetch them. Numbers are copied from reports; rounded numbers should not be interpreted as new precision. Historical validation/full-tape information is exposure history, not permission to access those partitions again.

## E01 — Exchange, observation and scoring contract

Source: [agent briefing](../../CORE-KNOWLEDGE-AGENTIC.md), [core reference §§5–7](../../CORE_KNOWLEDGE.md), public strategy implementation. These are documented local mechanics; remote server equivalence is not independently certified here.

- One anonymous instrument, integer tick prices and positive integer lot sizes. No multi-asset, external news, options, funding or cross-venue API. No fees.
- Offline CSV fields: `Time,Operation,OrderId,Side,Volume,Price,Lifespan`. Time is seconds; API timestamps are microseconds. `Insert`/`Cancel`, buy `B`/sell `A`, LIMIT `G`/IOC `F`. **A live strategy does not receive the current CSV row.** Preserve chronological row order, including ties, in research.
- FIFO at each price, best price first, fills at the resting maker's price. A crossing LIMIT takes first and rests its residual; an IOC discards residual. User takers skip their own opposite orders; no self-trading.
- Future external instructions are fixed and do not respond to the strategy. The shared book and later matching do change when the strategy trades. Filtering user trades does not reconstruct an unaffected counterfactual market.
- `on_order_book_change(snapshot, trades)` fires after each market row, including rows with no visible change. It provides individual orders in best-price/FIFO order with `order_id, side, price, quantity, owner`. Owner is `market` or `user`, not participant identity.
- The snapshot covers prices strictly less than **20 ticks** from each side's best, not 20 orders or occupied levels. Best bid 10000 means bids through 9981, not 9980. Own quotes can set the best and change the depth window before filtering. Market-only features must exclude own orders but cannot recover already-hidden depth.
- Public `Trade` fields include timestamp, price, quantity, taker/maker order IDs and owners, and `book_side`. Ask book side means aggressive buy; bid means aggressive sell. Group split matches by taker ID when counting aggressive orders. Executed size is visible; original IOC size and unfilled residual generally are not.
- An order disappearing can be filled, canceled or outside the moving visible window. First-visible age is a lower bound; a reappearing order is not necessarily a new insert. Numeric market IDs were observed consecutive on R2/R3; that is an empirical feed property, not a universal participant code.
- Empty/one-sided books occur. A null callback cannot by itself distinguish an invisible insert, invisible cancel or non-trading IOC. No latent fair price, hidden-book API, future event, stable participant ID or independent timer is available.

### Timing and private state

All send/cancel/modify actions have **5 ms** latency. For market row time T: execute pending actions due by T against the pre-row book; advance/process the market row; then public callback. Equal-ready-time actions preserve insertion order within the processed batch. Private fills occur synchronously at activation/matching time. A send at 0 ms followed by the next market row at 6 ms can activate at 5 ms, with the public callback at 6 ms. An activation alone does not cause a public callback.

`send_order` returns a user ID immediately; this is not acceptance or a fill. Private `filled_quantity` is per match. Update actual inventory/cash exactly once from private fills. Acceptance does not imply that quantity rests. A canceled IOC may already be partially filled. Rejected cancel/modify does not imply the underlying order was removed. Private callbacks may enqueue more actions, but recursive execution within the current activation batch is not guaranteed.

`modify_order(id, new_quantity)` reduces quantity only, with `0 < new_quantity < remaining` at activation, and retains FIFO priority. Price changes or increases require replacement. A pending cancel is still fillable and consumes capacity until confirmed. At EOF there is one pass over then-pending actions, potentially beyond the last row; no further public callback and no guarantee of completing chains created by those private callbacks.

### Inventory and money

- Penalty-free band: **−100 ≤ inventory ≤ +100**.
- Outside it, penalty accrues at **10,000 per second**, independent of breach magnitude. Holding 101 and 1000 costs the same per second, but price/exit risk differs enormously.
- Acceptance check for a new order: `abs(I + s*(R_same_side + q)) <= 1000`. It includes same-side resting quantity; strategy risk must also account for pending sends/cancels. It is not a free 1000-lot order-size allowance.
- A conservative additional same-side capacity inside the free band is `max(0, 100 - s*I - R_reserved_same_side)`, where reservations include still-live and in-flight quantities. Opposing orders are not assumed to fill first.
- For side s and quantity q, closing quantity at decision/fill inventory I is `min(q, max(0, -s*I))`; opening is the remainder. A 200-lot buy at I=−100 closes 100 and opens 100. Recompute economic fill roles at each partial fill.
- PnL is cash + **executable opposite-side market-liquidity sweep value** of inventory − penalty, excluding user liquidity. This is neither midpoint marking nor an automatic closing trade. Terminal valuation can use depth outside the public snapshot. Do not assume unseen exit depth.
- Signed fill markout `s*(future_mid - actual_fill_price)` already includes entry spread. Do not subtract that spread twice. It omits an actual exit and altered future policy decisions. Markouts over overlapping holding periods cannot be summed as independent realized PnL.

### Runtime envelope

One Python 3.13 file ≤1 MiB, one `BaseStrategy` subclass, constructor without required arguments, `super().__init__()`, public and private callbacks. One CPU, 2 GB RAM, 15-minute limit, no network. Scientific packages allowed include numpy/pandas/scipy/scikit-learn, but compact scalar inference is often more suitable per callback. Public simulator imports only (`simulator.models`, `BaseStrategy` from `simulator.strategy`). No file/system/network/introspection APIs, external model files, `open`, `eval`, `exec`, `getattr`, `type`, most dunders or `str.format`. Offline research can be richer; deployable state and inference must be bounded. Sandbox and runtime compliance require later verification, not an assumption from a backtest.

## E02 — Dataset and research boundaries

Sources: [Round 3 splits](../../experiments/ROUND3_SPLITS.cs.md), [training guide](../../experiments/TRAINING.cs.md), [market-experiment workflow](../../skills/market-experiment/SKILL.md).

Canonical Round 3 plain-CSV SHA-256:
`1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`.
Original input `data/round3.csv.gz`; full tape 2,412,805 events over roughly 100 minutes. Compressed-file hashes differ from the plain-CSV identity.

| Segment | Seconds | Current use |
| --- | --- | --- |
| Train | `[0.001095,3600)` | Only permitted segment for new research; 1,439,836 events |
| Validation | `[3600,4800)` | Closed to this request |
| Test | `[4800,5999.994334)` | Closed to this request |

Validation/test have already been exposed in separately authorized prior runs, including continuous full-tape and hindsight work. They are not untouched holdouts, and that history does not authorize opening them again. R1/R2 are archived and fully explored; their evidence may inform hypotheses, but this request does not authorize replaying them.

Default future evaluation: **five expanding walk-forward folds, initial train fraction .375, inside train**. Approximate scored intervals: `[1350,1800)`, `[1800,2250)`, `[2250,2700)`, `[2700,3150)`, `[3150,3600)`. Use the runner's exact microsecond plan, not hand-rounded boundaries. Each has fresh account/orders/strategy/online state and a reconstructed market book from the prefix. Warmup is distinct from book reconstruction. New learned fits/normalizers must use only the eligible prefix and complete labels. Fixed inherited artifacts require honest availability/provenance; a full-train fit cannot be scored on earlier folds as OOS.

The five-fold sum covers ~37.5 minutes with resets. It is not a continuous 60- or 100-minute result, and per-minute scaling does not repair the difference. Continuous train reports can include the fitted prefix. Purged K-fold can train on the future; it is supplementary, not the chronological default.

Current decision rule: matched paired block differences; **paired t ≥ 2** plus a preregistered practical gain floor (default 2% of |baseline|), penalty/drawdown budgets and concentration review. `|t| < 2` is noise: stop that grid, do not widen it. `pnl_se ≈16k` for one run is not the paired standard error. Repeated testing and shared data mean t≥2 is a development screen, not proof after unlimited search. Controls must reproduce baseline economics and preferably ordered actions/private events. Older reports often used 2% plus 3/5 or 4/5 fold wins; those historical rules do not replace the current paired rule.

## E03 — What Round 3 looks like

Sources: [train profile](../../data/quant/round3-train/AGENT_REPORT.md), [matched cross-round diagnosis](../../experiments/r3-20261108-001100z-top-three/CROSS_ROUND.md).

Train one-second profile: spread median 1 tick, p95 2, sampled max 7. Ten-second realized volatility median 1.342, p95 6.955, max 29.91 ticks/√s. Largest sampled peak-to-trough drawdown is 362.5 ticks. These are descriptions, not predictive features or universal future parameters; one-second sampling misses intrasecond extremes and short empty books.

Comparable R2/R3 measurements on 2249 one-second observations inside the scored time range:

| Statistic | R2 | R3 |
| --- | ---: | ---: |
| Events/s | 365.1 | 401.0 |
| Matched market lots/s | 1158.3 | 1164.6 |
| RMS one-second midpoint move, ticks | 3.365 | 4.215 |
| One-tick spread share | 86.84% | 82.44% |
| Mean spread, ticks | 1.181 | 1.234 |
| Median touch bid lots | 736 | 584 |
| Median touch ask lots | 761 | 510 |
| Mean total visible lots | 5624 | 9662 |

R3 is busier and more volatile, thinner at the touch but deeper away from it. Aggregate market traded volume is similar. There are quiet opportunities, slow cascades and rare abrupt repricings; “more volatile” alone does not identify an entry rule.

On unchanged joint6, R2→R3 gated time rises 13.06%→29.76%; passive filled lots fall 354782→208886 and forecast-take lots rise 92771→218998. Its 1s quote markout falls +.154→−.003 ticks/lot and forecast-take markout +1.007→+.545. Yet IFJ forecast correlation rises .186→.329 on the reported 0.5s post-latency target. Better aggregate correlation and worse economic execution coexist. Joint6's R3 accounting decomposition is −15635 immediate fill marking +182016.5 inventory repricing −291.5 terminal adjustment −500 penalty =165590. This is an accounting identity under one convention, not independent profit sources.

## E04 — Existing strategies and what they attack

Sources: [active registry](../../strategies/active.json), [R1 lessons](../../experiments/KEY_FINDINGS.cs.md), [R3 sprint](../../sprint/README.md), [C003 correction](../../sprint/R3_CANDIDATE_CORRECTION.cs.md). Numerical scores below are labeled by round/protocol; do not mix them into one leaderboard.

| Family | Economic mechanism / decision structure | Status and relevance |
| --- | --- | --- |
| queue-mm | Passive spread capture, fair-value adjustment from queue imbalance, FIFO retention and use of the free inventory band | Simple fallback/control; no HB forecast |
| HB1 | queue-mm plus short linear book/flow/momentum forecast for fair-price skew and adverse-side decisions | Passive forecast control; predecessor to current line |
| G | Forecast-based spread-1 IOC take-replace alongside passive quoting; cancel same-side quote commitments to make room | Execution integration mattered; generic takes alone had failed |
| V | G plus time-since-price-change and minimum opposite-queue gates; causal online calibration raises taking threshold when forecast is weak | Calibration applies to taking, not blanket forecast suppression |
| HB5 | V plus ENTRY adjustment on reducing side when not at touch and forecast is mildly adverse | R1 submitted incumbent; historical R1 WF 262916 vs V 258573/G 255385/HB1 218188/queue 179678 |
| HB6/HB8 and expert blends | Skill gating, causal expert selection and blends; HB8 combines retained R/U-style alternatives | Research alternatives with historical selection; not demonstrated R3 improvements |
| hb5-r2vol / r2-pnlmax | Protect passive making during high realized volatility; pnlmax chosen from 47 R2 development settings | Historical R2 WF 97133 /107900; PnL-max selection is not new information |
| r2-regime = C001 | HB25/HB5-style calm maker-taker, separate volatile state that pulls passive quotes but keeps more responsive forecast takes | R3 WF **206293**, continuous train **316057**; beats joint6 in all five R3 folds |
| IFJ | Estimate value from newly visible insert prices, quote skew/pulls and cost-gated IOC; volatility/jump execution | Historical R2 strength; naive transfer is weaker on R3 than C001/C003 |
| IFJ joint5/joint6/filltox | IFJ regime variants, including a second HB25 take trigger/fallback and toxicity-related variants | R3 WF joint6 **165590**, joint5 **163952**, filltox **160363**; joint6 continuous train **244986** |
| C002/C003 | Add R3 prefix-fitted insert-price value to C001, weight .5; C003 filters walls/ladder arrivals in this value channel | C002 WF **215759**; C003 **217012**, the recommended candidate |
| C004/C005 | Passive guards: volatile touch-only/smaller quotes plus deep-insert precursor pulls; C005 adds guards to C003 | C004 WF **208133**; C005 **215315**. Guards did not stack usefully with C003 FV |
| C006/C007 | C003 residual forecast: deep visible inserts and momentum (C006 DMR); deep-only (C007 D) | C006 **221018** (+1.85%, 3/5), C007 **219582** (+1.2%). Neither clears the promotion screen; C006 retained |
| Stale-value standalone | Small actual round trips when fresh-quote value disagrees with old touch liquidity | **11898** WF; positive but failed own drawdown gate; integration nearly neutral; E10 |
| R2/R3 hindsight IOC | Embedded future-informed callback/time schedules and combinations | Oracle references only, never a causal strategy or fit source for current plans |

C003 is a repository recommendation, not a claim about the live Arena final selection. Historical reports contain an earlier C006 promotion that was corrected. A later R3x report argues for C006 using already-exposed validation/full data and approximate statistics, but explicitly does not change the recommendation. Treat that dispute as uncertainty, not permission to select on those data.

### C003 details sufficient to design an extension

Source: [hybrid_mm_r3_regime_fv.py](../../strategies/hybrid_mm_r3_regime_fv.py). Current registered SHA-256 `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`; original source in several reports `2fe9d821…`. The newer file retains optional `CLOSE_ONLY_IMPROVE=False`; later disabled-control evidence reproduces its baseline. Freeze exact source/config when implementing later.

- HB25 is a fixed historical linear forecast of roughly 1s movement after activation. Features: top quantity/count imbalance, second-level/cumulative imbalance and nonlinear/interacting terms; signed aggressive flow at 100/300ms and 1/3/10s; volume; midpoint changes at 100/300ms and 1/10/60s; elapsed time/last direction since a price change; spread, parity and log touch sizes. Flow uses market takers, including their fills against us, not exclusively market–market matches. Own-order-filtered prices still reflect earlier own impact.
- QMM fair adjustment for spread 1 is `.096*qi + .296*qi^3`; otherwise `.521*qi - .222*qi^3`, scaled by spread/2 if spread>2. The HB forecast additionally skews fair with `FAIR_K=.5`, or `.2` at spread≥2.
- FV observes newly visible numeric IDs above its high-water mark, using order price minus preceding valid market midpoint, clipped to ±10 ticks. It maintains bid/ask average offsets over 100/500ms, centered by slowly adapted side-specific typical offsets (update .0002 per accepted insert).
- Filtered FV excludes quantity≥1000 walls and causal same-side ladder pairs at depths 2–7 ticks separated by exactly 2ms. Arrivals are held for over 2ms before inclusion so later evidence can identify the pair causally. This filtering belongs to FV; global cleaning of HB25 was a failed separate experiment.
- FV linear coefficients on `[bid100,ask100,bid500,ask500]` are approximately `[.419308,.343335,.243744,.362314]`; clip prediction to ±6, then multiply by `.5`. R3 fit used only `[0,1350)` and was available before first scored fold. `FV_MODE=3`: use for passive skew/pull and volatile takes; regular takes use the base forecast.
- `MAX_POS=100`, `ORDER_SIZE=200`, `TAKE_MAX=200`, `MAX_ORDERS=5`, improve at most 1 tick, quote at most 2 ticks behind touch. A nominal 200 lot order can flip −100→+100; it does not mean holding 200 by design.
- Passive edges: `.15` at spread 1, `.75` otherwise; spread-1 opening edge `.2`, reducing `.1`. `PULL_TH=.6`. Inventory skew zero. ENTRY uses shift −.2 when reducing, not at touch, and signed forecast in `[−.6,−.1)`.
- Calm taking: spread 1, forecast threshold `.85`, cooldown 200ms, wait at least 100ms since midpoint change, opposite touch at least 30 lots. Online calibration has 1s matured horizon, ≥100ms sample interval, 300 observation/prior scale, reference slope .9; it can raise the taking hurdle/disable poor tails.
- Volatility: trailing 5s event-mid realized volatility, threshold 1.5 ticks/√s. Volatile state pulls passive quotes; forecast takes remain, with threshold `.5`, 50ms cooldown, zero post-price-change wait, calibration off. Default takes do not allow extra slippage through the touch.
- Current source has optimistic cancellation/replacement behavior (`OVERSUB=True`, `TAKE_OVERSUB=True`) plus fill guard/unwind. Small observed penalties do not prove pending exposure is safe. Preserve exact parent behavior for a disabled control; treat a reservation/race fix as a separately measured change, not a free improvement.

Do not copy source header claims about coefficient provenance uncritically: inherited literals, R3 prefix FV and later attempted refits are different artifacts. The source, fit records and availability must agree for a future comparison.

## E05 — Where the incumbent earns and loses

Sources: [viewer audit](../../research/r3_viewer_checklist_20261108/README.md), [sprint lessons](../../sprint/R3_LESSONS.md), [peak scorecard](../../research/r3_peaks_20261108/README.cs.md), [oracle diagnostic](../../sprint/betC/REPORT.cs.md).

C003 WF folds: **27010 /41347 /71905 /29355 /47395**. Deltas versus C001: **−176 /+34 /+6677 /+1760 /+2424**. F3 supplies 62.3% of the gain, but excluding F3 leaves +4042. Largest paired minute contributes 45% of the total gain; excluding it still leaves +5896. Parent/C003 minute-PnL correlation .984; same two losing minute blocks. This is improved selection, not demonstrated diversification.

C003 trades 361516 lots versus parent 398843 (−9.4%), with one-second maker markout +.2423 versus +.1671 and taker +.8746 versus +.8169 ticks/lot. It spends 74.4% of time at |I|≥100 (79.4% at ≥80). WF penalty 350 implies 35ms outside ±100; worst one-second-sampled fold drawdown 9624. Four folds end at ±100 and are sweep-valued. Carry and terminal inventory matter.

Continuous train C003: **330084.76** PnL, 889.24 penalty, 4794 distinct filled order IDs, 589494 traded lots. These are different accounts from WF. Sprint segmentation attributes roughly 70–75% of continuous PnL to volatile episodes; this is descriptive attribution, not a sum of independent strategies.

Peak diagnostic: threshold 10 ticks within 2s yields 150 episodes/hour. Windows `[t0−2s,t0+5s]` occupy 27% of train time but contain 68% of C003 continuous PnL. Threshold 30 yields only 10 episodes, threshold 50 only five. Definitions change the sample; none of these counts contradict a different study's ≥15-tick discrete-jump count without reconciling definitions.

C003 with variance-matched **future** midpoint direction substituted into the forecast earned 508505 at 1s (+54%), 491636 at .5s and 387868 at 5s, on continuous train. Size 400 instead of 200 changed nothing while MAX_POS remained 100; size 50 lost versus the oracle-200 setting. This suggests forecast quality at .5–1s is worth attacking relative to tested sizing. It is not a global optimal-policy ceiling. Roughly 84% of that oracle gap lies around the peak diagnostic's episodes, much of it in slow cascades rather than only the few discontinuities.

A diagnosed worst loss involved a weakly supported 200-lot improved buy flipping −100→+100 about 280ms **before** the jump. It was exposure carried into the move, not simply a quote hit during the cancellation delay. Retrospective timestamps are for diagnosis only and must never enter a live policy.

## E06 — Hidden inserts, jumps and the elusive large-position edge

Sources: [future strategies](../../experiments/FUTURE_STRATEGIES.md), [jump tell](../../research/jump_tell_20261108/README.md), [ID-gap economics](../../experiments/r3-20261108-001500z-id-gap-jump/README.md), [alarm discrimination](../../experiments/r3-20261108-001600z-jump-guard/README.md), [frozen gap-pull](../../experiments/r3-20261108-005100z-gap-pull/README.md), E05.

Historical R2 leaderboard: Delfini 1.875M versus ~1.02M median ranks 2–20; our team 1.18M. Much of its extra profit is concentrated in a few 25s intervals, with unusually small losses. Up to 14× peer movement in jump intervals suggests large inventory, but this is **inference from PnL curves**. Their positions, code and trigger are unknown; leaderboard and local R2 tapes differ. Do not reverse-engineer an imaginary known opponent.

Raw-tape diagnostic found hidden LIMIT inserts ≥20 ticks behind their own side's best preceding repricing: R2 29/29 followed by same-direction ≥15 tick jumps, covering 10/18 jumps; R3 train 30/30, covering 8/11 in that study. Raw payload contains the direction/price; the live snapshot does not.

Live clue: after considering visible IDs and executed taker IDs, a later numeric ID gap indicates unseen inserted orders. R3 has ~32.3 non-trading IOCs/min versus .5 hidden inserts/min, so a plain gap is only ~1.5% precise. A ≥3-ID/30ms burst gives ~23% overall precision but catches only 10/29 hidden inserts; precision shifts 53% in first 22.5min to 7% later. Gaps within 5ms after a market trade contained zero hidden inserts in a 50-case diagnostic, a small observed exclusion, not a proof. Visible confirmation was often too late. No reliable live discrimination/direction rule passed.

Economics on joint6: gap-confirmed size-up lost ~286k, including 155k penalty. A 100ms passive pull after any gap gained ~2.4k/+1.4%, only 2/5 folds; about half recovered by a 2s-late placebo, and one +67 tick jump dominates. Not promoted. Later C006 gap guards also fail train/WF; the 2s-late placebo shares the insurance-like behavior.

Historical R2: visible-touch followers found stale liquidity already gone in 16/18 jumps after ≥5 tick movement. Thin-side entries lost .5–1.7 ticks/lot; big visible cancellations had only .2–.5 tick average drift and ≤.2% incidence of a ≥10 tick/200ms move.

R3 differs: many moves are multi-second cascades. In a later raw-hidden-insert diagnostic with seven eligible clusters, touch remained unchanged 5ms later in six, with 8–214 lots available; a hindsight-informed touch take marked +46 ticks/lot at 1s. That is **conditional on an unobservable true event**, not an achievable live rule. Visible 12–19 tick inserts were far weaker; ≥8 tick precursor policies had already missed WF. Four hidden-insert episodes account for ~44k of oracle-versus-C003 gap in that diagnostic. Different counting and clustering definitions must be preserved.

Flat-penalty economics makes intentional breach theoretically conceivable: for signed extra exposure q over duration τ, expected incremental price/exit value must exceed `10000*E[time outside band]`, extra execution costs, false-trigger losses and displaced baseline value. Neither a directionless alarm nor a predicted jump with no reachable liquidity meets that condition. Do not mistake the hard cap for executable capacity or free exit liquidity.

## E07 — Flow, replenishment and the supposed “bait bot”

Sources: [bait/order-class analysis](../../research/r3_bait_orders_20261108/README.md), [large IOC follow experiment](../../experiments/r3-20261108-015600z-large-ioc-follow/README.md).

No distinct inventory-managed participant was identified. Offline order classes are not owners. Market-class inventory histories showed no useful bounded mean reversion. Do not assume a known bot position, reserve price or inventory limit.

- “Trap refill”: LIMIT arrives at a recently vacated opposite-touch price, normally rests in the no-user tape, but hits our quote left there. ~17430/hour and 1.22M offered lots; hypothetical stale-quote markout −.95 ticks/lot at 5ms, −2.44 at 1s. 67% of vacated levels were eaten, 33% canceled. 90% of arrivals are ≥5ms later, but the fast unreactable subset is especially toxic. These orders are not proven predatory; their class itself loses to later flow.
- Of 1939 non-crossing IOCs, 1385 were at/behind their own touch and could not hit a valid resting opposite quote. 538 were inside wider spreads and could fill improving user quotes profitably (+1.6 ticks/lot at 1s in a small probe). Improving quotes also attracted much more toxic trap volume. “Turn pennying off” is not automatically the answer.
- IOC residuals can hit user orders behind touch; they were mildly toxic in a probe. Original residual size is hidden live.
- Large executed IOCs have a short lead. Their own per-trade markout is +.94 ticks/lot at 1s, fading by 60s. A hypothetical follow 5ms later has 1s midpoint markout −.26 for <60 executed lots, −.09 for 60–149, +.17 for 150–299, +.50 for 300–599, +1.16 for ≥600. These event-weighted proxies omit actual exits and reachable-size constraints; large sweeps often deplete several levels.
- C003 already follows many of these events promptly through its forecast. A dedicated ≥600-lot follow loses ~10.7k, sweep follow −3.3k, 1s pull −5.5k, combined −15.8k. Five-second-late follow loses ~71.9k. At C003's 2s horizon its existing flow-side fills earn ~+1.25/lot versus ~+.75 for the explicit follower. New orders crowd out existing profitable behavior; removed passive fills can be useful at the parent's 2–5s horizon.

A new strategy should account for short-term aggressive-flow information. Repeating the same follow overlay is not new alpha. Different inference about surprise, exhaustion, replenishment or conditional persistence needs its own mechanism and comparison.

## E08 — R3 systematic screens that did not produce a successor

Sources: [pressure lifecycle](../../experiments/r3-20261108-003623z-pressure-lifecycle/README.md), [92-setting sensitivity study](../../experiments/r3-20261108-005942z-feature-sensitivity/README.md), [sprint](../../sprint/README.md), [residual features](../../sprint/betA/REPORT.cs.md), [age/survival](../../sprint/laneG/RESULTS.cs.md).

Pressure had +.161 tick directional drift over 100ms after 5ms latency, but −1.156 tick one-lot crossing proxy. A stateful opening-cap response gained +1345 on joint6 (all five folds), instant response +1044, reversed −1711; below the 2% floor. It supports separating signal, action and lifecycle.

Ninety-two fixed evaluations explored nine feature families, window/threshold/recovery/response variants and controls. **None passed the complete screen.** Selected best outcomes are development maxima, not winners:

| Feature/action lesson | Recorded result on joint6 |
| --- | --- |
| Flow opening cap, preserve existing queues | 200ms window +2469, 100ms +1345, 50ms −142; pulling existing pure-opening quotes −3242 |
| Touch imbalance cap | 40ms +2829; .5 entry worse than .7/.9; aggressive queue disruption generally hurts |
| Depth cap/pull | Best +2500 but only 2/5 folds |
| Microprice cap | .5 tick entry +3057, 4/5, risk within budget but <2% |
| OFI | Forward best +2532, **reversed +2936**; not evidence for assumed direction |
| Momentum lifecycle | Slow recovery +3134, but penalty 550 versus 500; some .25/.5 boundaries yield identical actions due to half-tick quantization |
| Quote age | Best +1991; wider/longer not necessarily better |
| Burst gate | Best only +44 |
| Conditional spread improvement | Forcing 1–2 ticks more aggression loses 10555–17126; zero-change control reproduces parent |

Other C003/C001 sprint findings:

- Follow triggers based on IOC≥300+momentum or sweeps: eight variants lose 9.5k–39.6k continuous train.
- Regime threshold/cooldown recalibration: no stable plateau. FV weight/horizon/smoothing extensions: no meaningful gain; .5 weight remains the useful reference.
- Per-fold HB25 R3 refit: C001 194266 versus 206293 fixed; C003 194340 versus 217012. “Refit because newer data” was not enough.
- Calm inventory skew toward zero loses 4.6k–24.6k; queue-aware stepbacks/removal lose 12k–22k. Faster rejoin adds <.3% continuous train, unproved economically.
- Filtering walls/ladder out of HB25 with unchanged weights loses .3k–4k. Zeroing signed flow loses ~49k. FV-channel filtering success does not justify global filtering.
- Deep visible insert residuals (100/500ms) add OOS 1s residual correlations .0935/.1202; 1s momentum .0489; ladder/cancel residuals small. C006 DMR weight .5 has +11.2k continuous train, but neighboring variants weak and WF +1.85% below floor. More features are not automatically additive.
- Order-age/touch survival had max residual correlation .0445, falling to .021 after controlling for QI. No policy run after failed signal gate. A 1s-old order survived another .5s with 47% probability versus 33% for a new one; “old means about to cancel” is not generally supported. Pure age as forecast and age conditioned on value disagreement are different questions.

The historical .05 correlation gate belongs to one study, not a universal significance threshold. Any new signal's relevance depends on economic scale, incremental information and appropriate sampling.

## E09 — Failed risk/execution “obvious improvements”

Sources: [inventory release](../../experiments/r3-20261108-012300z-inventory-release/README.md), [supported improvement](../../experiments/r3-20261108-013500z-supported-improvement/README.md), [closing-only improved quotes](../../experiments/r3-20261108-014000z-reducing-improvement/README.md), [vacated-level guard](../../experiments/r3-20261108-012200z-vacated-level-guard/README.md), [spread lock](../../experiments/r3-20261108-014200z-spread-position-lock/README.md), [R3x](../../research/r3x_20261108/REPORT.cs.md).

- Releasing “unsupported” inventory after 1s cuts saturation 74.4%→62.5% but loses 8.45% PnL without improving worst drawdown. Cap 60 loses 33.9%.
- Never improving quotes gains 5.42% aggregate WF and roughly halves sampled DD, but loses three folds and lowers maker markout; one jump dominates. A forecast threshold for improvement loses 4.7%.
- Preserve closing improved quotes but restrict weak opening flips: WF 215608 versus 217012; DD 3494 versus 9624, yet fold/markout criteria fail. Retained as `CLOSE_ONLY_IMPROVE=True`, default off. This is a measured risk/PnL tradeoff, not a promoted improvement.
- Vacated-level guards: 50ms −296; 250ms −5451. Toxicity diagnostics did not translate into useful total-account prevention.
- Freeze position when spread≥4–5 ticks: −25.6k versus −2.9k for a 10s-late placebo. Inventory had already flipped 2–3s earlier.
- R3x C006 aggressive IOC slippage +1/+2 ticks loses ~19.7k/23.4k WF; allowing more price crossing is not a free way to recover unfilled good-looking takes.
- Holding passive exposure based on weak forecast, stale cancel rules, higher calm take threshold and several guards fail their reported comparisons. Many knobs are inert because existing thresholds dominate them.
- Volatile cooldown 0/20ms yields only +223 WF on C006 (~.1%), with a historical combined train/validation t around 1.8. That report's “PASS” is not the current paired/gain screen.
- Passive guards sometimes gain in separately authorized historical validation while losing on train. Delayed placebos do similarly. This looks like costly insurance against a few badly positioned jumps, not a precise predictive alarm. Historical validation timestamps are not new features or tuning opportunities.

## E10 — Age-conditioned fresh value: real standalone profit, weak additive value

Sources: [decision record](../../experiments/decisions/age-aware-quote-value.md), [initial overlay](../../experiments/r3-20261108-011000z-stale-liquidity/README.md), [capacity study](../../experiments/r3-20261108-012500z-stale-capacity/README.md), [exit study](../../experiments/r3-20261108-013500z-stale-passive-exit/README.md), [C006 integration](../../experiments/r3-20261108-021500z-c006-stale-overlay/README.md).

Exact tested detector: center=(median fresh bids+median fresh asks)/2 over trailing 100ms; ≥2 inserts per side. Fresh numeric ID must exceed previously observed IDs; first snapshot is warmup. Opposite touch must have ≥50% quantity continuously visible ≥100ms. Buy if center−ask≥1 tick, sell if bid−center≥1; spread≤4, 200ms warmup, 50ms cooldown, 25 lots maximum, no slippage. Reset observations on invalid book or >1s callback gap. These are empirical defaults, not proven optimal values.

| Policy / protocol: R3 WF | PnL / contribution | Important qualification |
| --- | --- | --- |
| Add aged takes to joint6 | −79 vs parent | +.507/lot 1s markout on 607 extra lots still does not add account profit |
| No age filter | −4184 vs parent | Extra fill markout −1.900/lot |
| Mirrored fresh-value direction | −22919 vs parent | Wrong direction loses materially |
| Standalone aged 25-lot packets, IOC exit 1s from first fill | **11898**; completed cash11940 | Five positive folds, zero penalty, DD1118 fails fixed1000 gate; F3 supplies59% |
| Standalone passive +1 tick exit then timeout IOC | 2490 | Worse profit and DD1256; changed holding/entry selection, not just saved spread |
| Reserve25 lots on joint6, no stale trading | −44256 vs full parent | Capacity has large opportunity cost |
| Same reserve plus stale trading | −10827 vs full parent | Stale signal improves reserve-only but does not repay reserve cost |
| Add timed spare-capacity stale packet to C006 | +110 (+.0498%) | Three positive folds; parent-exit-only ablation +363; neither meets gain gate |

C006 integration counts every fill once, lets parent fills close stale opening commitments and reserves pending parent closes before timeout orders. Its 1079 stale entry lots contain 806 closing and273 opening; parent fills later close191 opening lots and timeout closes82. About94.6% of signal callbacks wait for capacity; callbacks are repeated observations, not distinct forgone trades. Fixed reserve already failed. The observer and account reconciliation are reusable; default trading adoption is not supported. C003 already has fresh-price information, so an age/availability interaction or a different allocation decision must add something beyond a duplicate FV signal.

## E11 — Predicting trades and learning fill quality

Sources: [trade-history predictor](../../experiments/r3-20261108-004800z-trade-history/README.md), [opening IOC quality](../../experiments/r3-20261108-020000z-opening-ioc-quality/README.md), [markout decision](../../experiments/decisions/fill-markout-is-not-policy-profit.md).

Trade-only predictor uses matched taker history: buy/sell counts/log volumes over20/100/500/2000ms and last8 signs/sizes/gaps/price changes. Target is neither/buy-only/sell-only/both in `(t+5ms,t+105ms]`. Logistic C=1 beats unconditional/last-sign Markov by .697%/.620% log loss, wins all5 folds, but misses1% criterion. Mean buy/sell AUC ~.544/.548; depth6 tree does not improve log loss. No orders were sent; zero PnL is intentional. Its full-train frozen export is unsuitable as a pre1350s artifact for WF. Weak predictable activity is not proven tradeable direction or a known bot.

Opening-quality learner on C003:5-feature ridge using signed forecast, inventory, regime and volatility; targets1s signed actual-fill midpoint markout on opening quantity, clipped±5, labels mature strictly later. Prior approximates forecast−halfspread;64 matches warmup; update every16. Gates nonpositive predicted opening quality but preserves closing quantity. Net PnL **−2468**; prequential MSE7.3739 vs prior7.1650. Selected opening markout nevertheless improves .8504→.8745 ticks/lot. Blanket closing-only IOC loses180345 (−83.1%). The recipe fails; it does not refute all policy-value learning. On-policy fill selection, missing rejected-action labels, clipping of tails and self-suppression are known limits.

## E12 — Earlier research and future plans already on the table

Sources: [R1 findings](../../experiments/KEY_FINDINGS.cs.md), [IFJ synthesis](../../archive/round2/research/ifj_deep_research_20261107/REPORT.cs.md), [HMM study](../../archive/round2/experiments/r2-20261107-225600z-hmm-regimes/README.md), [refresh clocks](../../archive/round2/experiments/r2-20261107-225200z-niche-refresh-clock/README.md), [next-round backlog](../../research/next_round_campaign_20261107/BACKLOG.cs.md), [event-scorecard plan](../../research/event_scorecard_20261108/PLAN.cs.md).

Historical lessons worth preserving:

- R1: queue retention, forecast skew and the specific take-replace integration helped. Blanket withdrawal often lost to stepping back one tick. Broad policy-coefficient tuning (176 variants), indiscriminate inventory skew, capacity-blocking deep layers and more model R² without a better action were not reliable successors.
- R2 IFJ: a247-evaluation price/take/cooldown campaign found a maximum only74 above the known slip reference. Confidence, RLS, intensity, fill feedback and regime switching already have implementations in the archive; names alone are not novel. Increasing size outside the free band, universal reduce gates, calm take-profit and conservative FIFO retention had failed examples.
- Removing stale insert memory or correcting uncertain insert origins failed prefix residual screens. First visibility can misclassify a revealed old order, but a bug possible in a synthetic case is not proof of a large economic effect.
- R2 three-state diagonal Gaussian HMM with six emissions,50ms forward updates and state-conditioned affine forecast correction: full −3.77%; ten ablations, none beats baseline. One-state calibration and passive-only were less harmful; Markov transition memory contributed only20. Different targets/emissions/control uses remain hypotheses, not automatic extensions of a winning model.
- R2 local refresh-clock hazard test failed its preregistered periodicity gate before economic replay. Distinguish stable periodic synchronization from ordinary age-dependent hazard; absolute tape phase is not a legitimate general strategy.
- Archived Yx registrations include quantile/distribution takes, confidence sizing, conditional capacity, adaptive/three-expert blending, rolling/recursive fits, robust targets, bandits, policy schedulers, disagreement/uncertainty, event bootstrap, queue-reactive generators and synthetic stress/training. Their titles/statuses do **not** establish success or universal failure. Several are registrations or incomplete/unconfirmed directions. Fable should specify a concrete distinct mechanism, and the later agent should check the closest archive before implementation.

Four serious previously proposed open directions from the IFJ synthesis:

1. **Marginal value of an IOC under policy continuation.** At an identical checkpoint compare original action versus up to50 fewer opening lots, preserve closing quantity, continue the unchanged policy for2s (5s diagnostic), and label actual account-value difference including sweep/penalty. Must preserve FIFO, pending actions, strategy and clock. Full checkpoint fork is **not established tooling**; an exploratory deepcopy exposed a context-clock alias. A faithful no-change continuation is prerequisite. Fresh-order proxies are inadequate.
2. **Fit on states actually visited by the trading policy.** Separate market-only versus own-policy distribution shift from changes in model, sampling or target. Excluding user trades does not eliminate our effect on later market–market trades.
3. **Signed event surprise after conditional expected intensity.** Compare innovations against equal-complexity raw-count and unsigned controls, and avoid duplicating existing intensity code.
4. **First reachable price event and time-to-event.** Forecast up/down/timeout after5ms rather than a fixed .5s midpoint, while distinguishing a midpoint hit from an attainable fill.

Other existing plans:

- The32-item next-round backlog covers identity/FIFO/timing/order lifecycle, liquidity, QI/MLOFI/flow/momentum/reversion/replenishment, passive/taker variants, latency/size/cost stresses, matched random filters and ablations. It was written as a future generic campaign; it is not evidence these items remain wholly untried after R3.
- A reusable event scorecard is planned: retrospective event catalog, causal trigger logs, matched PnL attribution, false starts, exclusive assignment of overlapping windows. A minimal R3 peak diagnostic exists, but the full proposed modules/CLI are not assumed implemented. It helps diagnose tail concentration; it supplies no live future-event labels.
- A shared read-only age/value observer plus one account manager is proposed, with concrete C006 integration now tested (E10). Recommending the original unmodified integration ignores its result.
- Older generic reports recommended inventory caps80–90, simple skew and deferring complex models; those were hypotheses from earlier markets. Current evidence of valuable ±100 exposure overrides treating those suggestions as rules. The legacy documents also contain an OFI sign discrepancy; use the implemented, explicitly defined sign convention, not copied prose.

## E13 — Reuse and later execution pointers

These are existing repository entry points; they are **not commands for Fable to execute**:

- `experiment.py focus --baseline RUN`: compatible saved variants and paired screens.
- `experiment.py explain RUN --baseline RUN`: PnL accounting and send-site execution/markouts, plus first action divergence. This command can replay; it was not run to prepare this brief.
- `tools/signal_lab.py --feature NAME` or `--features-file F.py --base A,B`: causal incremental signal and post-latency cost screening. A new target/feature may need an adapter, not just a new flag.
- `tools/tape_toolbox.py` / `tools/tape_toolbox.md`: causal callback features and pattern lifecycle tooling. Raw tape diagnostics and live observable features must stay separate.
- `experiment.py idea ID --baseline RUN --claim ... --mechanism ... --control ...`, then `try ID --variant off --variant on:FLAG=1`: registered bounded trading comparisons and catalog updates.
- Native simulator by default; source/evaluator identity and actual backend must match before later measurements. Preserve Python-reference equivalence and replay windows when adding tooling.
- Current useful C003 reference run: `20261108T014214795881Z-2280d24274f4`; [later tooling-parity record](../../experiments/r3-20261108-024100z-tooling-parity/README.md) reproduces217012, all five folds and350 penalty under the current try/paired workflow. A future agent must resolve current compatibility rather than trusting a stale run ID blindly.
- Existing standalone stale packet: `experiments/r3-20261108-013500z-stale-passive-exit/frozen/stale_round_trip.py`. Trade-only predictor export: `experiments/r3-20261108-004800z-trade-history/frozen/predictor.py`; its full-train fit cannot be reused for early WF scoring.
- Record hypothesis→mechanism→actual results, all failed attempts and exact member/model/effort (detected, never guessed). Campaign state stays in its existing `runtime.json`; generated catalogs are refreshed by tooling. Shared checkout/index must be respected, with commits via `tools/commit_paths.py` when the later execution work calls for them.

No new strategy, promoted candidate, authorized submission or economic claim is created by this prompt bundle. The desired Fable contribution is a set of technically complete, distinctive hypotheses with parameterized designs that a later agent can evaluate under these constraints.
