# Certified maximum-PnL interval

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Registered by LufyCZ; model and effort assumed (LufyCZ used Codex for legacy-mm).

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: planned / pending. Branch: `experiments/r1-20261107-125829z-certified-pnl`.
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
