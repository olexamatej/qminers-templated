# Round 2 full-tape IOC hindsight optimizer

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member / model / effort: LufyCZ / gpt-6.1-sol / high. Created 2026-11-07 21:08 UTC.
Branch: `experiments/r2-20261107-210700z-oracle-ioc`.

## Hypothesis

The user explicitly requested full knowledge of the entire Round 2 tape, optimal directional trades, no market making, with at least 500000 PnL as target. This supersedes the default train-only causal research protocol for this oracle diagnostic. Full public tape SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, 2193064 events, [67,5999996014] us. No holdout claim and no submission.

Reuse [max_gain.py](../../max_gain.py) and the [R1 oracle report](../r1-20261107-140335z-oracle-max-gain/README.md), filtering out EVERY maker operation. Optimize directional IOC inventory paths with full future knowledge; verify achieved cash, inventory, penalties and PnL in the unchanged native simulator. Baseline is no trading (0). First ±100 DP, then penalty-aware enlarged bands as warranted. Keep latency 5 ms, public depth 20, penalty-free ±100, hard potential limit ±1000, penalty 10000/s. Do not confuse an optimum of the simplified planning model with an optimum of the shared-book simulator.

## Mechanism

Backward inventory dynamic programming over reachable taker opportunities and full reference depth. Closed-loop replay uses actual private fills and pending trades. All orders IOC. Export the actual chosen callback-indexed trades into a single standalone strategy and independently replay it. Future tape access is intentional and confined to offline construction; exported file embeds the schedule.

## Results

Not run. Success: simulator-verified PnL >=500000 and exact exported-file replay. Keep all attempts and report the optimality gap/limits honestly.

## Progress

| UTC | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 21:08 | LufyCZ / gpt-6.1-sol / high | Explicit full-tape hindsight protocol; existing IOC planner | not run |
