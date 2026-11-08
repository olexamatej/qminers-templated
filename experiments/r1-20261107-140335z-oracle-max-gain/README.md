# Maximum Round 1 gain: perfect-foresight oracle executed by the real simulator

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh. Zpětně doplněno v [attribution.json](../attribution.json): Detected from the Claude Code session by experiment_tools.attribution.claude_code.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | `r1-20261107-140335z-oracle-max-gain` / Round 1 |
| Team member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / xhigh (detected from the Claude Code session) |
| Branch | none; tool and record committed directly on `main` |
| Created | 2026-11-07 UTC |
| Parent | [certified interval](../r1-20261107-125829z-certified-pnl/README.md) (422,391 ≤ max ≤ 104,715,702) and the [1 s hindsight IOC](https://github.com/olexamatej/qminers-templated/blob/c7aeb3f/experiments/r1-20261107-122133z-executable-hindsight/README.md) (285,229) |
| Baselines | no trading 0; `InventoryMarketMaker` 422,391 (full tape, same settings) |
| Code | [`max_gain.py`](../../max_gain.py), tests [`tests/test_max_gain.py`](../../tests/test_max_gain.py) |

**Answer: a perfect-foresight strategy earns 2,043,722.81 on the full Round 1 tape. The actual simulator ran
it with the competition settings, so this PnL is achievable.** The exact global maximum is
not computable. Known remaining headroom is a few percent (see limitations). The old 104.7M
upper end is not a meaningful ceiling.

## 1. Hypothesis

The user asked for the maximum gain on Round 1. The parent interval was 250× wide. Its lower
end was a normal market maker, not an oracle. Its upper end came from a loose dual certificate:
94.6M credited every market order's full volume at its limit price over a 10 s-bucketed
lifetime, with no price or FIFO priority. Another 10.0M came from marking the final inventory
against an empty book at price 1.

Hypothesis: an oracle that knows the whole tape, and models our queue position explicitly, earns
several times the market maker. Success criterion: run the oracle through the unmodified
simulator with the competition settings (5 ms latency, depth 20, ±100 penalty-free band, ±1000
potential limit, 10,000/s penalty, sweep markout), and get a reproducible PnL that the Python
reference engine confirms.

Data access: the whole Round 1 tape, including the validation and test windows, at the user's
explicit request. The reserve was already disclosed as inspected (see `CORE_KNOWLEDGE.md`). This
is an offline oracle that reads the future, not a strategy candidate or a submission.

## 2. Mechanism

1. **Opportunities from a market-only replay.** The replay uses the engine's matching rules. A
   test checks that its top of book equals the simulator snapshot after every event.
   * Taker slots: full depth at each activation window `(T[i-1], T[i]]`. The window must be
     reachable as callback + 5 ms, and is taken wherever the touch prices change.
   * Maker fills, per market taker (94,697 takers, 71,576 with a usable price). We place an order
     just behind the level's **FIFO frontier**: the youngest order any earlier taker touched at
     that level, plus the first callback that clears it. This guarantees no earlier taker reaches
     the order. Its capacity R is the volume this taker consumed from orders younger than ours,
     plus deeper levels, plus any unfilled remainder.
   * The prices we can rest at are each consumed level, the taker's own limit for a remainder,
     and one tick inside the spread. Resting shallower starves deeper orders, so the DP uses
     exactly one of these prices per taker. This is exact for that constraint set.
2. **DP.** Backward DP over inventory −100..100 in exact integer ticks. The terminal value is the
   sweep of the final book. A buy of up to q at p is a sliding-window max of V − pI. A test
   checks it against brute force.
3. **Closed-loop oracle inside `ExchangeSimulator`.**
   * Every decision maximises the stored value function at the *actual* inventory. The forecast
     uses actual inventory, in-flight orders, and planned-but-unsent operations.
   * Maker orders are sent as late as their planned fill allows, then trimmed with `modify` 5 ms
     before the taker. `modify` keeps queue priority. Leftovers are cancelled.
   * A guard IOC pulls any overshoot back to ±100.
4. **Displacement iteration.** Our fills leave market queue volume in place, so some planned
   fills come up short. Each iteration caps those opportunities at what actually filled, then
   re-plans and reruns. The script reports the best simulator PnL.

## 3. Results

Command: `uv run python max_gain.py data/round1.csv.gz --iterations 8 --output <new file>`.
Round 1 CSV SHA-256 `362e8208…1735940`, 4,411,336 events, native engine, 3–5 minutes. Two native runs gave identical numbers.

| Iteration | Planning-model value | Simulator PnL | Penalty | Maker shortfall (lots) |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 2,445,555 | 1,960,277 | 15,655 | 335,014 |
| 1 | 2,204,968 | 2,019,757 | 12,007 | 115,004 |
| 2 | 2,130,503 | 2,032,979 | 10,610 | 47,941 |
| 3 | 2,103,809 | 2,039,287 | 9,735 | 22,253 |
| 4 | 2,092,784 | 2,042,085 | 9,502 | 10,963 |
| 5 | 2,088,212 | 2,042,699 | 9,348 | 6,837 |
| 6 | 2,085,322 | 2,043,177 | 9,245 | 4,054 |
| 7 | 2,083,886 | **2,043,723** | 9,195 | 2,452 |

Best run (iteration 7):
* Money and positions: PnL **2,043,722.81**; cash 2,052,918; final inventory 0; penalty
  9,195.19.
* Volume: 39,255 filled orders, 2,595,436 lots.
* Inventory: sits at the ±100 band edge most of the time (q50 of |inventory| = 100).
* Cumulative PnL by split: 1,226,513 by 7200 s, 1,638,098 by 9600 s. So roughly 1.23M
  train, 0.41M validation, 0.41M test.
* Model fit: after iteration 7 the planning model and the simulator differ by 2%.

For context:

| Policy (full Round 1 tape, same settings) | PnL |
| --- | ---: |
| No trading | 0 |
| 1 s hindsight IOC (parent) | 285,229 |
| Perfect-foresight taker-only DP (planning model, ±100, not simulated) | 349,084 |
| `InventoryMarketMaker` | 422,391 |
| **This oracle (simulator)** | **2,043,723** |

Evidence:
* [native run](runs/01-round1-native/result.json) with [stdout](runs/01-round1-native/stdout.txt).
* [Reference-engine run](runs/02-reference-engine-iteration0/result.json), `QMINERS_PYTHON=1`,
  one iteration. Its iteration-0 record equals the native one field for field: PnL 1,960,276.90,
  2,602,438 lots, 41,571 fills.
* Three unit tests pass:
  * replay top of book and final depth equal the simulator on a 3,000-event random tape;
  * the DP equals brute force on a small operation set;
  * a hand-solved tape (spread 99/101, a 10-lot buyer, then a drop to 90/91) reaches its
    optimum of exactly 810 in both the DP and the simulator.

### Limitations: what "maximum" means here

* The PnL is **achieved, so it is a lower bound on the true maximum.** No tight upper bound was
  proven. The parent's 104.7M certificate is the only rigorous one, and it is useless.
* Model-only reference points, not proofs:
  * the uncapped planning model reaches 2,445,555;
  * giving every price alternative of a taker the largest reachable volume of that taker
    reaches 2,592,690;
  * allowing the penalised ±1000 band adds about 2.3% to the planning model (2,501,693 vs
    2,445,555). The oracle does not use that band.
* Not modelled:
  * taker trades between touch-price changes;
  * resting at two levels for the same taker;
  * deliberately exploiting the liquidity our own fills leave behind;
  * pre-positioning one order to absorb several consecutive takers.
* A planning-model value is not a simulator result. Only the simulator column is claimed.

### Decision

Completed. Archive as the reference for "how much is on the table": the market maker earns
about 21% of the demonstrated oracle. This is no strategy candidate and no submission. The
script is reusable on any tape (`--iterations`, `--band`); it refuses to overwrite output.
