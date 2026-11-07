# Round 2 full-tape IOC hindsight optimizer

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

## Completed results — 2026-11-07 21:14 UTC

**Selected standalone [strategies/round2_hindsight_ioc.py](../../strategies/round2_hindsight_ioc.py): 1,137,360.42 net PnL**, cash 1,579,067, inventory 0, penalty 441,706.58, 434,992 lots, 4,941 filled order IDs from 7,723 sent IOC orders. SHA-256 `5d6ca9774ea768843db82698347e19673877fb49db7f45959210ae1c06c32f01`. File size 189017 bytes. The file is byte-identical to the independently replayed winner. All 10 candidates passed exact equality of every SimulationResult field between the live optimizer and exported-file replay.

| Inventory cap | Opportunities | Planning penalty multiplier | Net simulator PnL | Actual penalty |
| ---: | ---: | ---: | ---: | ---: |
| 1000 | 42320 | 2 | 1137360.42 | 441706.58 |
| 1000 | 42320 | 1.5 | 1135890.26 | 622143.74 |
| 1000 | 42320 | 3 | 1129562.12 | 201200.88 |
| 1000 | 42320 | 2.5 | 1129280.58 | 314070.42 |
| 1000 | 42320 | 4 | 1103141.90 | 119323.10 |
| 1000 | 42320 | 1 | 1089199.65 | 868864.35 |
| 1000 | 27006 | 1 | 1062736.53 | 1072497.47 |
| 500 | 27006 | 1 | 917113.97 | 236694.03 |
| 500 | 42320 | 1 | 868214.15 | 310333.85 |
| 100 | 27006 | 1 | 755204.00 | 0.00 |

All reported PnL uses the unchanged actual penalty 10,000/s. The planning multiplier is a deliberately conservative surrogate for missed exits and market impact, not a change to simulator rules. A 2x planning penalty selected better real trades than 1x or 4x. Dense windows were chosen from the 202 measured outside-band holding intervals in the first 1000-lot replay, padded by 100 ms on each side. Added opportunities are at least 5 ms apart unless reference touch prices change. This is intentional full-tape optimization, not independent validation.

The zero-penalty ±100 alternative already achieves **755,204** and also ends flat. No passive LIMIT orders, no queue-position mechanism, and no market-making strategy are used in any measured candidate. The market replay helper still computes old maker opportunities, but every such opportunity is excluded before DP and the recording strategy asserts every request is IOC.

### Reproduction and evidence

Run `python experiments/r2-20261107-210700z-oracle-ioc/optimize.py --data <canonical-round2-snapshot.csv> --bands 100 500 1000` for initial results; output paths are exclusive, so use a fresh worktree. For dense results add `--dense-windows experiments/r2-20261107-210700z-oracle-ioc/dense-windows.json --label=-dense`. For the winner use `--bands 1000 --label=-dense-p2 --penalty-multiplier 2` with the same dense-window argument. Cache files are derived market-only data under `/tmp/r2-oracle-*v1.pkl`; remove them to reconstruct from scratch. Current cached data were built under the exact verified tape hash.

[selection.json](selection.json) contains every result, exact standalone source hash, config and path. Each band directory contains the full independently runnable strategy and result JSON; retained `r2-oracle-*.log` files contain commands' stdout and outcomes. [provenance.json](provenance.json) records source/engine hashes, Python, member/model/effort and source commits. Initial reference-opportunity code was committed at 576fae2c; the denser timing refinement is retained in the following commit. The first attempt referenced a missing `data/round2.csv`; its traceback is retained in r2-oracle.log. It performed no replay; all subsequent runs use the canonical immutable snapshot.

Checks: native build restored and native module asserted; full data SHA-256 checked before each optimization; penalty-aware small DP equals independent brute force; all 10 generated sources exactly reproduce simulator results; the 4 max_gain tests pass, including a new dense-timing reachability/market-replay regression; static final file checks verify one strategy class, no LIMIT attribute, no file/eval/exec access, and size <1 MiB.

### What optimal means here

This is an achieved **lower bound** on the true full-simulator maximum. The DP optimizes a restricted taker-opportunity model of a reference market book, while our trades change later liquidity and cause execution shortfalls. Its higher planning values are neither achieved PnL nor certified upper bounds. No global optimality proof is available. The selected score exceeds the user's 500,000 target by 637,360.42, but a better hindsight schedule may exist.

The final file knows this exact tape via its callback-index schedule. It is not a predictive model for another tape. Organizer submission, private evaluation and live performance were not tested or authorized. The previously built causal maker remains unchanged; it is not used by this oracle.

Decision: retain/publish locally as an explicitly labeled oracle reference, preserving all attempts and the zero-penalty alternative. No organizer submission.

## Progress after registration

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 21:08–21:10 | LufyCZ / gpt-6.1-sol / high | Initial ±100/500/1000 IOC DP and standalone replay | 755204 / 917113.97 / 1062736.53 |
| 21:10–21:12 | LufyCZ / gpt-6.1-sol / high | 202 risk intervals; denser 500/1000 opportunities; 2x/4x planning penalties | best 1137360.42 |
| 21:12–21:14 | LufyCZ / gpt-6.1-sol / high | Planning multipliers 1.5/2.5/3, all independently replayed | 1135890.26 / 1129280.58 / 1129562.12; 2x remains selected |

## Superseded active file — 2026-11-07T21:56:47.062320+00:00

The [1.5m follow-up](../r2-20261107-212100z-oracle-impact/README.md) replaces the active `strategies/round2_hindsight_ioc.py` with a verified 1502597.57 schedule. This report's original 1137360.42 source and hash remain immutable in [band-1000-dense-p2/strategy.py](band-1000-dense-p2/strategy.py). All historical results above retain their original meaning.
