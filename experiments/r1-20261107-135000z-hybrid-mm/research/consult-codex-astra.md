**The strongest +10% candidates are learning from HB1’s actual traded book and valuing the complete touch-versus-step-back decision.** I found bookkeeping inefficiencies, but none plausibly explains the whole gap.

At unchanged volume, +10% requires only **another 0.025 tick per traded lot**. The ranges below are subjective research estimates, not measured results; they overlap and can be negative. Ranked by expected value versus implementation effort:

1. **Refit the forecast on the book HB1 actually creates.**  
   Filtering `owner='user'` does **not** recover the no-trade book. Our fills spare market orders behind us; those orders remain executable, and some lack a future cancellation. Yet the fitting pipeline uses a [no-trade observer](/home/lufy/.herdr/worktrees/qminers-templated/experimne/experiments/r1-20261107-135000z-hybrid-mm/research/observe.py:22). This can materially distort the strongest feature, order-count imbalance.

   **Sketch:** collect `self.x` and subsequent market-only mids while running frozen HB1; refit the same linear model, then evaluate the resulting policy afresh. Sweep coefficient blending with HB1 at 25/50/100%. Keep actual book prices for execution. **Potential:** 3–12%, medium effort. **Risk:** policy-dependent feedback; do not simply delete suspected “ghost” orders from executable liquidity.

2. **Restore the missing forecast of movement during the 5 ms latency.**  
   The label is `mid(t+5ms+1s) − mid(t+5ms)`, but quoting adds it to **mid(t)**. Predictable movement before arrival is omitted. The static imbalance tilt may compensate partially, but it is not an explicit correction.

   **Sketch:** fit a separate `g5 = E[mid((t+5ms)−) − mid(t) | x]`; add `λ*g5` before [quote rounding](/home/lufy/.herdr/worktrees/qminers-templated/experimne/experiments/r1-20261107-135000z-hybrid-mm/strategy.py:320), sweeping `λ=0,0.5,1`. Respect activation-before-market-row ordering at equal timestamps; the current fitting code uses `searchsorted(..., side='right')`. **Potential:** 0–5%, low effort. **Risk:** double-counting the existing tilt. This supplements the successful 1 s forecast rather than replacing it with the already-failed short horizon.

3. **Replace raw order-count information with age-conditioned survival information.**  
   Sixteen fresh orders and sixteen persistent orders have identical `ni`, but different likely cancellation paths. FIFO plus heavy cancellation makes the lifetime of orders ahead economically important. This differs from the failed “large quantity ahead → step back” rule.

   **Sketch:** in [snapshot processing](/home/lufy/.herdr/worktrees/qminers-templated/experimne/experiments/r1-20261107-135000z-hybrid-mm/strategy.py:227), maintain bounded first-seen times for market IDs. Add count imbalances by age, and non-trade removal rates, at the touch and next tick. Try age boundaries 50/200/500/2,000 ms; refit the linear model. Restrict removal inference to continuously visible prices. **Potential:** 3–10%, medium effort. **Risk:** first-seen age is sometimes censored, and old displaced orders remain real liquidity. Generic OFI has already been tried; the new information is survival conditional on age.

4. **Train the actual quote decision using paired simulator continuations.**  
   The failed fill-markout model values a fill, but misses the payoff from joining tomorrow’s touch early. The relevant target is the difference in *whole-policy PnL* between quoting at the touch and one tick behind, including no-fill outcomes.

   **Sketch:** at selected HB1 repricing decisions, branch identical engine/strategy states into the two actions, then continue HB1 against the same market rows. Label the PnL difference over 0.5/1/3 s, including inventory valuation and penalties. Fit a small model using forecast, inventory, incumbent queue position and next-level queue state; replace only [price selection](/home/lufy/.herdr/worktrees/qminers-templated/experimne/experiments/r1-20261107-135000z-hybrid-mm/strategy.py:320). **Potential:** 5–15%+, highest implementation effort. **Risk:** short terminal horizons misvalue queue continuation; each branch must evolve its own displaced liquidity.

5. **Investigate selective inventory excursions during genuinely two-sided bursts.**  
   The penalty is a fixed time charge, so a sufficiently large, quickly reversed fill can justify crossing ±100. A blanket larger band is unlikely to work: the average opposing-trade wait is far too expensive.

   **Sketch:** first estimate whether observable states predict fast opposing fills. Only then introduce a separate burst quote cap, perhaps 200/400/800, while keeping the actual penalty boundary at 100 and enforcing the 1,000 acceptance limit. Gate admission by  
   `expected extra profit > 10,000 × expected time outside band + exit cost`.  
   Extra profit of 200 buys only **20 ms** outside the band. **Potential:** zero if the diagnostic fails; potentially >10% if a substantial burst subset exists. **Risk:** severe losses from sparse liquidity, adverse sweeps and delayed unwind processing. Lowest priority.

Three concrete bookkeeping findings:

6. **`TAKE_CANCEL` immediately refills the capacity it tries to free.**  
   [_take](/home/lufy/.herdr/worktrees/qminers-templated/experimne/experiments/r1-20261107-135000z-hybrid-mm/strategy.py:385) cancels the same-side maker, then `_side` ignores that canceling exposure under `OVERSUB` and sends another maker. I reproduced cancellation of 100 followed by replacement of 100, with no IOC. Reserve that side for the intended take until it is sent or the signal expires. **HB1 is unaffected because this flag is off**, but experiments enabling it did not cleanly test the intended mechanism.

7. **The unwind can cover only the first breach in a multi-fill sequence.**  
   [_unwind](/home/lufy/.herdr/worktrees/qminers-templated/experimne/experiments/r1-20261107-135000z-hybrid-mm/strategy.py:468) refuses additional orders while `unwind_id` exists. Reproduced: inventory 90 receives two 50-lot fills; it sends only 40, leaving inventory 150 after that IOC and requiring another latency cycle. Track outstanding unwind quantity and submit only the uncovered excess. Expected baseline gain is small given the reported penalties; this becomes essential for idea 5.

8. **The fill guard discards an entire useful queue position for a small excess.**  
   [_guard](/home/lufy/.herdr/worktrees/qminers-templated/experimne/experiments/r1-20261107-135000z-hybrid-mm/strategy.py:443) cancels a 100-lot order when inventory 10 permits retaining 90. Shrink the marginal order instead, preserving FIFO priority. This is capacity repair, distinct from the already-tested forecast-triggered shrink/pull. Add explicit `MODIFIED` handling and retain exposure until confirmation. Likely **below 1%**, but inexpensive.

Two engine limits constrain the more exotic ideas. Pending quantities do not provide unlimited capacity: acceptance checks occur sequentially, and my synthetic pair of 600-lot bids accepted the first and rejected the second. Also, [pending activation takes one batch](/home/lufy/.herdr/worktrees/qminers-templated/experimne/simulator/simulator.py:967); actions created by its private callbacks await another drain, including at EOF. A reactive unwind therefore is not an unconditional 5 ms guarantee. Terminal valuation sweeps market liquidity and excludes our orders, offering no obvious large scoring shortcut.

Checked source and five in-memory cases; no files changed, delegation, credentials, data CSV access or backtests. PnL ranges remain hypotheses, and private-tape transfer is unverified.
exit=0
