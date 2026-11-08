# For future strategies — competition evidence and design lessons

Started 2026-11-08 after Round 2; extended with Round 3 development findings.
Round 2 evidence and scripts: [research/jump_tell_20261108](../research/jump_tell_20261108/README.md).
Live tests of the hidden-insert rule: [r3-20261108-001500z-id-gap-jump](r3-20261108-001500z-id-gap-jump/README.md) (economics), [r3-20261108-001600z-jump-guard](r3-20261108-001600z-jump-guard/README.md) (alarm discrimination).
Each item says how strong its evidence is. Re-check them when the engine or round data change.

## Decision records required for every entry

Each entry must link to **its own Markdown decision record** explaining and documenting
the decision with concrete reasoning and examples. Include the claim and decision
(adopt, reject or investigate), the causal mechanism, at least one worked numerical
or execution example, supporting and contrary evidence with source/run references,
data/round scope, limitations, and what would change the decision. Separate verified
mechanics, observed results and hypotheses. A shared results dump or a headline PnL
number does not replace an entry's explanation; preserve and link original evidence.

## General accounting decisions

- **[Separate opening and closing quantity before judging an order](decisions/opening-and-closing-quantity.md).**
  Verified inventory accounting; applicable to any net-position strategy. A 200-lot
  buy from -100 closes 100 short and opens 100 long. This does not establish that a
  closing-only restriction is profitable: the R3 implementation failed its screen.

- **[Do not equate fill markout with incremental policy profit](decisions/fill-markout-is-not-policy-profit.md).**
  A learned opening gate improved its selected opening-fill markout (.8504→.8745
  ticks/lot) while losing 2468 total PnL. Actual fill prices already include the
  entry spread; do not subtract it twice. Exit costs and inventory effects still
  require whole-policy evaluation.

## Reusable market observations

- **[Condition fresh-value disagreement on quote age](decisions/age-aware-quote-value.md) — investigate.**
  Share read-only age/value observations and use one account/order manager; enable
  trading only after a strategy-specific paired test. The R3 standalone 25-lot,
  one-second IOC policy earned 11898 across five train folds, but missed its risk
  gate and did not establish additive incumbent profit. The decision record gives
  the mechanism, worked examples, exact settings, original evidence, failed reserve
  and passive-exit controls, integration proposal and conditions for adoption.

- **[React to large executed IOCs](decisions/react-to-large-executed-iocs.md) — adopt the behavior; any channel
  will do.**
  - Large IOCs are the only takers with a per-trade edge: +0.94 ticks/lot after 1 s, gone by 60 s.
  - A strategy should move toward a big IOC within about a second and must not fade it. Executed size per
    `taker_order_id` is visible in `trades`.
  - C003 already covers this through its flow forecast and takes: within 2 s it trades 179k flow-side lots at
    +1.25/lot.
  - A dedicated follow/pull overlay on C003 lost 3.3k–15.8k (R3 train walk-forward). Firing it 5 s late lost 71.9k,
    so the timing is real.
  - Check that a new parent reacts within about 50 ms. Add an explicit follow (≥ 600 executed lots or 3+ level
    sweeps) only if it does not.

## Signal-to-action design — lessons from Round 3 train

Evidence: [pressure lifecycle test](r3-20261108-003623z-pressure-lifecycle/README.md)
and [92-case feature sensitivity study](r3-20261108-005942z-feature-sensitivity/README.md).
These paired comparisons used one frozen joint6 parent (165,590 PnL summed over
five reset-account train folds). They support the following **design heuristics**;
transfer to another parent or round remains unproved. The numerical settings are
examples from this study, not universal defaults.

1. **[Choose the action using edge after latency and execution cost](decisions/signal-edge-and-action.md).** Pressure
   predicted +0.161 ticks of directional movement after the 5 ms delay, but the
   one-lot crossing proxy averaged −1.156 ticks. The signal still helped some
   passive opening-size caps. Test taking, quoting and exposure control as separate
   uses of a feature; a correct directional prediction alone does not justify an IOC.

2. **[Test new opening capacity before discretionary disruption of existing queues](decisions/opening-cap-before-queue-disruption.md).**
   Flow's opening cap gained 1,345, while additionally pulling purely opening-side
   quotes lost 3,242. Pulls also hurt touch, microprice and OFI, but helped some
   depth/age settings. Response strength is feature-specific. Preserve reducing
   capacity and necessary stale-quote/risk cancellations; these results do not
   justify leaving a known stale order live.

3. **[Give each feature its own clock and termination rule](decisions/feature-clock-and-termination.md).** Declare warmup,
   entry/evidence requirements, recovery, observed timeout, cooldown and gap reset.
   Change window, threshold, exit and response one at a time. Flow improved from
   −142 at 50 ms to +2,469 at 200 ms; quote age worsened when widened from 20 to
   40 ms. Faster reaction and longer persistence are choices to measure, not
   properties implied by a stronger signal.

4. **[Keep an explicit edge budget when changing quote prices](decisions/quote-price-edge-budget.md).** Forcing one/two
   ticks of improvement during the tested wide-spread condition lost 10,555–17,126.
   Spread width alone did not justify that aggression. Test price changes separately
   from size changes, including their opening versus reducing role. This rejects
   the tested conditional response, not every inside-spread quoting policy.

5. **[Use controls and check whether parameters change actual behavior](decisions/controls-and-behavioral-equivalence.md).** OFI's
   reversal control gained 2,936, beating every forward setting (at most 2,532).
   Positive PnL alone therefore did not establish the assumed direction. Momentum
   entry thresholds 0.25/0.5 and recovery thresholds 0/0.25 produced identical
   ordered actions/private events because midpoint moves are half-tick quantized.
   Check disabled, reversal/timing and execution-stream controls before widening
   a grid. Equal aggregate PnL can also hide different execution paths.

6. **[Judge the whole policy and test combinations explicitly](decisions/whole-policy-risk-and-combinations.md).** Momentum's largest
   gain (+3,134) raised penalties from 500 to 550. Microprice's +3,057 stayed within
   the parent penalty/drawdown limits but missed the predeclared 2% gain floor.
   Keep fold consistency, concentration, penalties and drawdown beside PnL. Gates
   share inventory, queues and future matching, so their gains cannot be added;
   a combined policy needs its own matched evaluation.

All 92 configurations were selected/tested on exposed development data; none passed
the complete gain/risk/control screen. Retain these mechanisms and counterexamples
for future hypotheses without claiming optimal settings or independent robustness.

## Backtest viewer checklist — questions before trusting a better score

Use the exact frozen candidate and a compatible parent on the current round's locked
train-only expanding walk-forward plan. Record numbers and run/log references for each
answer; label observations, explanations and unknowns separately. A checklist is a
diagnostic, not permission to tune on validation/test or promote a strategy.

- [ ] **Fill quality:** Are buys followed by drops or sells by rises? Measure signed
  forward markouts from actual fill prices, separately for maker/taker liquidity and
  calm/jump periods. More fills alone do not establish better execution; LIMIT/IOC
  submission types are not the same as maker/taker roles.
- [ ] **Profit concentration:** Do we earn steadily or depend on a few moves? Inspect
  block PnL, losing blocks, worst drawdown and recovery; report the largest blocks'
  share of profit and the parent's improvement. Check what remains without them.
- [ ] **Directional and regime exposure:** Does block PnL follow market direction,
  volatility or flow? Inspect inventory entering the move and time near the inventory
  limit. Correlation and retrospective stress labels are descriptive, not causal signals.
- [ ] **Execution timing:** Around the worst losses, trace quote/send → cancel request
  → exchange confirmation → fill. Did we predict wrongly, react late, or get filled
  during the 5 ms delay? Check outstanding exposure while cancels are pending.
- [ ] **Shared failures:** Do the candidate and parent/other strategies lose in the same
  blocks? Compare aligned block PnL and downside overlap; different names or parameters
  do not establish diversification. A combined strategy still needs a separate test.
- [ ] **Inventory and liquidity accounting:** How much of final PnL is cash, inventory
  valued against executable opposite-side depth, and penalty? Check every fold's end
  position, time outside ±100, pending-order capacity and any EOF drain contribution.

Use full logs for event diagnosis or the existing execution observer for compact fill
markouts and inventory durations. Missing evidence means **unknown**, not passed.
One-second PnL can miss intrasecond drawdowns; the ladder aggregates levels and does
not show exact FIFO rank. Inspect the book's pre/post-event timestamp convention.

Applied to the R3 incumbent: [viewer checklist audit](../research/r3_viewer_checklist_20261108/README.md).

### Targeted R3 follow-ups (2026-11-08; train development evidence)

- [Inventory release](r3-20261108-012300z-inventory-release/README.md): lowering time
  at the band is not an objective by itself. A 1 s unsupported-position release cut
  saturation 74.4%→62.5% but lost 8.45% PnL without reducing worst DD; cap 60 lost
  33.9% PnL. Do not repeat a broad cap/age grid from this result.
- [Forecast-supported price improvement](r3-20261108-013500z-supported-improvement/README.md):
  simply banning improvement earns +5.42% overall and halves sampled DD, but loses
  three folds and lowers maker markout. A threshold guard loses 4.7% PnL. A headline
  gain concentrated in a known jump is not a robust successor.
- [Closing-only improved quotes](r3-20261108-014000z-reducing-improvement/README.md):
  retaining closing fills while budgeting weak opening exposure cuts sampled DD
  9624→3494 with PnL 217012→215608. It still fails fold/markout floors; keep it as
  `CLOSE_ONLY_IMPROVE=True`, not the default policy. All three disabled controls
  reproduce C003 exactly. Count pending cancels against closing capacity.

The diagnosed loss was long inventory **before** the jump: a weakly supported
200-lot improved buy flipped -100→+100 about 280 ms beforehand. Distinguish exposure
carried into a move from quotes filled during its cancellation delay. These are
observations on explored train, not a transferable jump trigger or private evidence.


## What happened in Round 2

Delfini finished at 1.875M; the median of ranks 2–20 was 1.02M, and we were 6th at 1.18M.
Their edge was concentrated in a handful of 25-second intervals:

- A single interval (t = 2900–2925 s): Delfini **+148k**, peer median +9k, us +17.7k.
- Their 10 best intervals hold 47% of their whole edge, and the 50 best hold 67%.
- Outside those 50 intervals they were only a slightly better market maker: 1.18M against 1.10M for #2 and 0.99M for us.
- They almost never lost: 4 negative intervals out of 480, against 17 for #2 and 20 for us. Their worst interval was −3.6k, ours −14.2k.
- In jump intervals they moved up to 14× as much as a typical ±100 peer. **[inference]** That points to inventory near the 1,000-lot hard cap during jumps.

We have only their 25 s PnL curve, not their code, fills or inventory. The leaderboard tape is not our local R2 file (correlation ≈ 0), so their specific jumps cannot be inspected.

## Rules every strategy should follow

### 1. Watch for hidden inserts — **the tell is real, but the observable alarm is noisy**

- Market orders inserted ≥20 ticks behind their own side's best are invisible in the 20-tick snapshot. The generator almost only places them when a jump is under way: they are quotes at the new fair value, posted before the stale side is cleared.

  | Data | Hidden inserts followed by a same-direction jump ≥15 ticks | Jumps ≥15 ticks preceded by one |
  | --- | --- | --- |
  | R2 public tape (fully explored) | 29/29 | 10/18 |
  | R3 train only | 30/30 | 8/11 |

- **How a strategy sees them:** market order IDs are strictly consecutive in both rounds. Track the highest market ID seen, counting both visible orders and `Trade.taker_order_id`. A later ID that skips numbers means inserts you could not see.
- **Catch:** market IOCs that neither rest nor trade also skip IDs, and they are far more common.
  - On R3 train there were 32.3 such IOCs per minute against 0.5 hidden inserts per minute.
  - A plain "any gap" alarm is therefore only about 1.5% precise.
  - Requiring ≥3 unexplained IDs within 30 ms raises precision to about 23%, but it then catches only 10 of the 29 hidden inserts.
- **No reliable fix found.** Burst and visible-confirmation filters did not hold up on R3 train ([jump-guard results](r3-20261108-001600z-jump-guard/README.md#3-results-after-running)):
  - ≥3 IDs in 30 ms was 53% precise on the first 22.5 minutes but 7% on the next 37.5.
  - Visible confirmation comes after most of the move.
  - The one clean filter: gaps detected within 5 ms after a market trade never contained a hidden insert (0/50), so ignore those.
- **What to do:** do not pull quotes on every gap, and never size up on a gap. Only adopt a gap-based guard if it shows a measured PnL gain in walk-forward.
- **Measurements:**
  - Trading value, measured on joint6 with R3 train walk-forward ([r3-20261108-001500z-id-gap-jump](r3-20261108-001500z-id-gap-jump/README.md), follow-up [r3-20261108-005100z-gap-pull](r3-20261108-005100z-gap-pull/README.md)):
    - Sizing up on a gap-confirmed jump take loses badly: −286k, of which 155k is penalty.
    - Pulling passive quotes for 100 ms after any gap (d2) gives +2.4k (+1.4%), better in only 2/5 folds; +5.0k (+1.0%) on the explored R2 tape.
    - That gain rests on one +67-tick jump, and a placebo firing the same pulls 2 s late recovers about half of it. It is not shown to come from the alarm.
    - A frozen, submission-shaped joint6 + guard exists ([strategy.py](r3-20261108-005100z-gap-pull/strategy.py)) but is not promoted.
  - Separating real hidden inserts from IOC noise was tried in [r3-20261108-001600z-jump-guard](r3-20261108-001600z-jump-guard/README.md) and archived: no pre-declared observable rule passed.

### 2. Never leave stale quotes through a jump — **observed on the tape**

Before a jump, the generator's makers cancel the stale side, and new orders then arrive at the new price. Any of our quotes left at the old price become the only liquidity there and get filled at the stale price.

Our worst R2 intervals (−8k to −14k) are of this kind. Delfini's −3.6k worst shows the loss is avoidable.

### 3. Treat the ±100 band as all-or-nothing — **verified in source**

The penalty is a flat 10,000 per second whenever |inventory| > 100, however far over you are (`simulator/simulator.py`, `_accrue_breach_penalty`).

- Sitting at 101–150 by accident costs exactly as much as holding 1,000.
- Risk code must never drift slightly over the band.
- If a strategy breaches on purpose, size toward the 1,000 potential-position cap. That check is `abs(inv + same-side resting + new) <= 1000`, so reserve room for pending and resting orders.

Example: 1,000 lots through a +120-tick jump earns about 117k, for roughly 10–20k of penalty. The same jump at ±100 earns about 12k.

## What not to build

- **Jump followers that react to the visible touch.** Once the touch has moved ≥5 ticks, the stale liquidity is gone (0 lots) in 16 of 18 R2 jumps. All of the value goes to whoever was positioned roughly 40–300 ms earlier.
- **Thin-book takers.** On R2, taking the touch when one side within 5 ticks is thin lost 0.5–1.7 ticks per lot on average. Only 1–3% of triggers came before a ≥15-tick move, so sizing this up loses more.
- **"Whale pulled" signals as jump predictors.** After visible cancels of 500 to 10,000+ lots, the mean drift is only 0.2–0.5 ticks, and a ≥10-tick move within 200 ms follows at most 0.2% of the time.

## Open research

- **Taking a large position on the alarm.** On R2's biggest jump, an IOC sent on the hidden-insert alarm, sized to the 1,000-lot cap, captures about 114k of the 117k available.
  - This is only one jump.
  - In most other jumps the stale liquidity was nearly gone by detection time.
  - The alarm does not reveal direction; the "thinner side" rule got it wrong in 4 of the 10 alarmed R2 jumps.
  - Do not size up without a direction rule that is measured to be very accurate.
- **Delfini's actual trigger is unknown.** They may use something better than this alarm.
