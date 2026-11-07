# Certified maximum-PnL interval

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Registered by LufyCZ; model and effort assumed (LufyCZ used Codex for legacy-mm).

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive (certified interval; exact optimum unresolved). Branch: `experiments/r1-20261107-125829z-certified-pnl`.
Created 2026-11-07 UTC. Baseline: frozen `InventoryMarketMaker`, previously
recorded Round 1 PnL 422,391 in `logs/round1-inventory-market-maker-20261107T121011Z/`.
Parent: the prior static bound (`300f467`) and hindsight policy (`bad4224`),
neither of which solved the user's maximum-PnL request.

## 1. Hypothesis

An inventory/penalty-aware accounting certificate will produce a valid interval
for the global simulator optimum, with an actually replayed incumbent at least
as good as the existing maker. Success: exact integer certificate evaluation,
small-case bounds containing actual engine outcomes, and lower <= upper on
Round 1. No claim of exact optimality unless the bounds meet.

The user explicitly accepted a certified interval on this task. This offline
oracle uses the whole tape, already inspected by this conversation's earlier
analyses (`c7aeb3f`, preserved on its research branch). The current split manifest
calls the tail uninspected; that claim conflicts with these earlier full-tape
runs and the existing maker result. This report records the discrepancy without
rewriting the immutable manifest or opening a runner final. No unseen/private
evidence or submission is intended. Full-tape use is specifically authorized by
the user's maximum-PnL request and acceptance of the interval.

## 2. Proposed mechanism

Lower bound: replay the frozen existing strategy with the actual simulator,
5 ms delays, FIFO, mutable liquidity, 100/1000 risk limits, 10,000/second penalty
and terminal sweep/fallback valuation. Include no trading as another feasible
incumbent. Never replace a better incumbent with a weaker hindsight heuristic.

Upper bound: an arbitrary continuous piecewise-linear reference price gives an
accounting decomposition into (a) per-counterparty execution advantage, bounded
by original volume and its insert-to-cancel lifetime, (b) inventory carry minus
the actual band penalty, and (c) terminal markout. Minimize this bound with a
sparse LP, then evaluate the chosen reference using exact integer arithmetic.
LP optimality is not needed for validity. Grouping expands lifetimes outward;
the upper bound relaxes queue competition and latency and is labelled as such.
It still bounds all policies obeying the actual execution rules, whereas only
the replayed lower end is claimed attainable. The difference is the open gap.

The terminal cap requires a proof from the tape tail; unsupported tails must
return no certificate rather than silently assuming midpoint liquidation.

## 3. Actual results

Not run. Code, proof, commands, data/source hashes and immutable results follow
after implementation and focused tests. No strategy tuning or promotion.

### Measured result (final implementation)

**422,391 <= global maximum PnL <= 104,715,702.** Absolute open gap:
**104,293,311** simulator PnL units. `status = bounded_not_solved` and
`exact_maximum = null`. The user accepted a certified interval with an open gap;
this is the result, not a claim that the upper end can be earned.

The actual maker replay reproduced its earlier result exactly: PnL 422,391,
cash -580,509, ending inventory +100, mark price 10,029, penalty 0,
29,650 filled order IDs and 2,624,292 traded lots. The +100 ending inventory is
included by the simulator's sweep valuation; it is not forced flat or marked at
a made-up midpoint. Both reference and native replays gave identical result
objects. The weaker 285,229 hindsight policy is not used as the incumbent.

Round 1: 4,411,336 events, 28,909 aggregated lifetime groups, CSV SHA-256
`362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`.
The final native/gzip calculation took 25.1721 seconds. The LP reached its own
optimum (35,405 variables / 60,381 constraints), which **does not** imply the
simulator optimum was solved. Its chosen reference has these certificate terms:

| Term | PnL upper contribution |
| --- | ---: |
| Counterparty execution advantage | 94,558,541 |
| Inventory carry net of band penalty | 129,000 |
| Terminal sweep/fallback allowance | 10,028,000 |
| Conservative floating-point allowance | 161 |
| **Total upper bound** | **104,715,702** |

Most looseness comes from treating original counterparty volume as potentially
available until cancel, even when other market orders could consume it first.
Latency and FIFO also restrict actual fills further. These relaxations only
raise the upper end; they are never used to report achievable PnL. The terminal
allowance explicitly permits an empty opposite book with a last-trade fallback
as low as 1, rather than assuming the no-user final ask or midpoint survives.

### Validation and evidence

Six focused tests passed, including 49 real-engine counterfactual replays with
IOC and maker orders, cancellation, partial liquidity, latency and penalties;
reused IDs and original-volume conservation; CSV/gzip identity; exact carry and
terminal terms; malformed/unsupported input rejection; and the regression that
rejects a claimed maximum below the 422,391 feasible incumbent. Nonfinite
incumbents and unsupported notional/time ranges fail closed.

An independent [verifier](verify_certificate.py) recomputes the certificate with
`Fraction` and direct range scans, without the LP or segment-tree evaluator.
It verifies the actual tape identity, time grid, numerical allowance, exact
numerator and interval ordering. Environment doctor passed for Round 1.
The immutable per-attempt JSON, commands, source commits and exact baseline
strategy are in [runs/](runs/). Earlier reference and native calculations before
the numerical allowance are retained as superseded mathematical-rule bounds.
The final result includes that allowance.

Reuse, with an active native build:

```bash
.venv/bin/python maximum_pnl.py data/round1.csv.gz --output /tmp/new-pnl-interval.json
.venv/bin/python experiments/r1-20261107-125829z-certified-pnl/verify_certificate.py \
  data/round1.csv.gz /tmp/new-pnl-interval.json
```

`--strategy` selects another feasible incumbent. It is actually replayed with
fixed competition settings. `--bucket-seconds` changes upper-bound coarsening;
`--solver-seconds` limits LP effort. Neither setting disables execution/risk
rules in the feasible replay. The LP can time out; any returned/reference curve
is still checked with exact arithmetic. Existing output files are not replaced.

### Proof of the upper certificate

Let `r(t)` be the saved continuous piecewise-linear reference curve, constant
outside its knot interval. Start with inventory/cash zero. With signed fills
`dI` at execution prices `x`, terminal value `V(I_T)` and penalty `B`, integration
by parts gives

```text
PnL = sum_fills (r(t) - x) * dI + integral I(t) dr(t)
      - B + V(I_T) - I_T * r(T).
```

1. **Counterparty advantage.** When we buy against a market ask with limit `p`,
   we pay at least `p`; when selling against a market bid, we receive at most its
   limit. This holds as both maker and taker. Original counterparty volume can
   trade us only once. A G order cannot trade us before its insert or after its
   cancel; an F order trades only on insertion. Summing original volume times
   `max(0, sup(r)-ask_limit)` or `max(0, bid_limit-inf(r))` therefore bounds the
   first term. Expanding lifetimes to the outer grid knots can only increase it.
   For reused IDs all preceding G instances are closed at the cancel: at most
   one can still be live in any valid engine path; all others have already ended.
   The constant extension of `r` covers pending-user fills beyond EOF.

2. **Inventory and time penalty.** The simulator's acceptance invariant implies
   `|I| <= 1000` for all fills. For reference slope `v` on an interval of length
   `dt`, maximize `I*v - 10000*1[|I|>100]` pointwise over integer inventory. Its
   integral is at most `max(100*abs(dr), 1000*abs(dr)-10000*dt)`. This bounds
   carry minus the actual penalty, including the larger penalized band. Extra
   time after the last knot has zero reference slope and nonpositive net carry.

3. **Terminal valuation.** All market prices are positive integers. The input
   guard requires the final market insertion to be an uncancelled G buy. If it
   survives it supplies market bid depth; if it fills, its trade price is at
   most the maximum market limit `Pmax`. Subsequent user takers can only trade
   market-owned liquidity, also at market prices; there are no later market
   inserts. Thus a long inventory's sweep/fallback unit mark is at most `Pmax`.
   A short inventory's unit mark is always at least 1. Consequently the final
   term is at most `1000*max(0, Pmax-r(T), r(T)-1)`. Unsupported tails are refused;
   they are not assigned a fabricated mark or an unsupported infinity claim.

4. **Rounding.** Saved reference prices are integer milliticks; all the terms
   above are evaluated in integer billionths of a PnL unit, then rounded upward.
   `R = sum_market_bids volume*limit` bounds sale proceeds before floating-point
   effects. A rounded receipt can increase cash by at most twice its integer
   value. Any eventually profitable path therefore keeps cash between
   `-(2R+1000*Pmax)` and `2R`; otherwise even all remaining proceeds and the
   maximum terminal credit cannot recover. The guard `2R+1000*Pmax < 2^52`
   makes the relevant integer cash operations exactly representable in doubles.
   Nonprofitable paths cannot improve the zero-trading incumbent. Penalty has at
   most one positive time advance per microsecond through `last_us+5000`.
   With double unit roundoff `u=2^-53`, the code bounds its summation error using
   `gamma_n=n*u/(1-n*u)` and two arithmetic operations per increment, plus one
   PnL unit for final-score rounding. This adds a conservative 161 here. Time
   ranges outside this argument also fail closed.

The sparse LP merely chooses `r`: two segment trees express maxima of `r` and
`-r` on lifetime intervals, nonnegative variables bound execution/carry/terminal
terms, and the objective minimizes their sum. The proof holds for **any** finite
saved curve, independent of solver feasibility tolerances or optimality status.
The independent integer/rational evaluation is the upper certificate.

### Decision

Completed / archive as a reusable bounding tool. No strategy promotion or
submission. The accepted interval is valid under the documented engine/range
preconditions; the exact maximum remains unknown. Closing the large gap requires
stronger counterfactual matching/availability constraints, not relabelling an
LP optimum or a hindsight policy result as the simulator maximum.
