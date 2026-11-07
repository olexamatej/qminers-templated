# r1-20261107-152413z-wall-penny — Wall pennying: quote in front of large visible resting orders

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · low.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T152427753107Z-6fba5ae695b7](../runs/20261107T152427753107Z-6fba5ae695b7/outcome.json) | r1-20261107-152413z-wall-penny-W150 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | -20683 | 20692 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | -172.359 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T152427753213Z-5873cb3927bc](../runs/20261107T152427753213Z-5873cb3927bc/outcome.json) | r1-20261107-152413z-wall-penny-W300 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | -19930 | 19939 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | -166.084 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T152427756662Z-77149a380d34](../runs/20261107T152427756662Z-77149a380d34/outcome.json) | r1-20261107-152413z-wall-penny-W150T2 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | -26923 | 26923 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | -224.359 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T152427768238Z-cd6a006d1c39](../runs/20261107T152427768238Z-cd6a006d1c39/outcome.json) | r1-20261107-152413z-wall-penny-W80 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | -20711 | 20720 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | -172.592 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-152413z-wall-penny / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `low` |
| Branch | `experiments/r1-20261107-152413z-wall-penny` |
| Created / updated | 2026-11-07 15:24 UTC |
| Parent and sources | none — new standalone method, not derived from HB1. User asked for "totally different approaches". |
| Baseline | HB1 hybrid maker, recorded runs: train 336 372, validation 114 846; also no-trade (0). |
| Experimental / promoted code | `strategy.py` on the experiment branch / none |

## 1. Hypothesis

Written before any measurement: **If we quote one tick in front of a single large market order (a wall, >= WALL_MIN lots, within MAX_LEVEL ticks of the touch) and exit at +TP ticks, or by IOC as soon as the wall shrinks below half / vanishes / MAX_HOLD passes, then fills earn positive average markout, because walls act as short-term support: price rarely trades through them while they stand and our loss is capped at about one tick when we exit on their cancellation.**

- Target / horizon: no prediction model; rule-based execution.
- Success criterion: positive train PnL with penalty < 0.5 % of PnL on at least one of ≤4 pre-listed settings, and the best train setting positive on validation. Beating HB1 is not expected; a positive, low-correlated standalone edge is the bar (could later be layered on HB1).
- Data and access: Round 1 hash `362e8208…`, locked train/validation splits; test reserve not opened. Prior full-tape access exists, so validation is not a clean holdout.
- Settings to test: W150 (WALL_MIN 150, TP 1), W300 (300, TP 1), W150T2 (150, TP 2), W80 (80, TP 1); SIZE 20, MAX_HOLD 5 s.

## 2. Mechanism

Proposed, not yet verified. Snapshots expose individual orders; we track the wall by order ID. One entry order at a time; position <= 20 lots; exit order resting at avg+TP; kill-switch IOC at the touch on wall shrink/cancel or timeout.

## 3. Results

**Rejected.** All four settings lose on train; validation not run.

| Candidate | Train PnL | Fills (distinct order IDs, incl. exits) |
| --- | ---: | ---: |
| W150 | −20 683 | 7 672 |
| W300 | −19 930 | 7 419 |
| W150T2 | −26 923 | 7 318 |
| W80 | −20 711 | 7 684 |

- Results barely depend on the wall-size threshold (80→300), so the walls picked are mostly very large, and size does not separate good walls from bad ones.
- Losses look like adverse selection: our order ahead of the wall fills when aggressive flow pushes toward it, then the wall gets pulled or the timeout fires, and the IOC exit pays the spread. A wider take-profit (TP 2) is worse, because more trades end on the kill-switch.
- Not diagnosed further: per-exit-reason breakdown (TP vs wall-pull vs timeout) would show whether a wall-pull filter could salvage it.
