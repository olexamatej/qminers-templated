# r1-20261107-152413z-sweep-fade — Sweep fade: deep resting orders that catch and fade multi-level sweeps

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · low.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T152525555156Z-61e43c8e5464](../runs/20261107T152525555156Z-61e43c8e5464/outcome.json) | r1-20261107-152413z-sweep-fade-D4R2 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 100 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 0.833334 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T152525556010Z-3ea0a71d8d7b](../runs/20261107T152525556010Z-3ea0a71d8d7b/outcome.json) | r1-20261107-152413z-sweep-fade-D3R1 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 490 | 100 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 4.08334 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T152525560301Z-3bc2d4571be2](../runs/20261107T152525560301Z-3bc2d4571be2/outcome.json) | r1-20261107-152413z-sweep-fade-D6R3 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 0 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T152525574878Z-0ffb12695401](../runs/20261107T152525574878Z-0ffb12695401/outcome.json) | r1-20261107-152413z-sweep-fade-D8R4 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 0 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T152604212398Z-bed89dfe7a11](../runs/20261107T152604212398Z-bed89dfe7a11/outcome.json) | r1-20261107-152413z-sweep-fade-D3R1 | Padias · claude-opus-5-5 · low | 362e8208 / validation | Dokončeno | 200 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 5 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-152413z-sweep-fade / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `low` |
| Branch | `experiments/r1-20261107-152413z-sweep-fade` |
| Created / updated | 2026-11-07 15:24 UTC |
| Parent and sources | none — new standalone method, not derived from HB1. User asked for "totally different approaches". |
| Baseline | HB1 hybrid maker, recorded runs: train 336 372, validation 114 846; also no-trade (0). |
| Experimental / promoted code | `strategy.py` on the experiment branch / none |

## 1. Hypothesis

Written before any measurement: **If we rest SIZE-lot limit orders DEPTH ticks behind each touch and, once filled, offer out at entry ± REVERT ticks (IOC fallback after MAX_HOLD), then PnL is positive, because aggressive orders that sweep several levels overshoot the efficient price and partly revert within seconds.**

- Target / horizon: no prediction model; rule-based execution.
- Success criterion: positive train PnL with penalty < 0.5 % of PnL on at least one of ≤4 pre-listed settings, and the best train setting positive on validation. Beating HB1 is not expected; a positive, low-correlated standalone edge is the bar (could later be layered on HB1).
- Data and access: Round 1 hash `362e8208…`, locked train/validation splits; test reserve not opened. Prior full-tape access exists, so validation is not a clean holdout.
- Settings to test: D4R2 (DEPTH 4, REVERT 2), D3R1, D6R3, D8R4; SIZE 50, MAX_HOLD 3 s, re-peg slack 1 tick, quote only when spread <= 2.

## 2. Mechanism

Proposed, not yet verified. Orders sit deep in the book and fill only on sweeps; re-pegged when the touch drifts > SLACK. While holding inventory, entry orders are cancelled, one passive exit rests, kill IOC after MAX_HOLD.

## 3. Results

**Passes the pre-registered bar on paper, but economically negligible: not promoted.**

| Candidate | Train PnL / fills | Validation PnL / fills |
| --- | ---: | ---: |
| D3R1 | +490 / 31 | +200 / 8 |
| D4R2 | +100 / 2 | not run |
| D6R3 | 0 / 0 | not run |
| D8R4 | 0 / 0 | not run |

- Sweeps that reach 3+ ticks behind the touch are rare on this tape (31 in 2 h at depth 3, ~0 at depth 6+). Fills that happen do revert (all positive), but the capacity is ~0.1 % of HB1, and 39 fills total is far too few to call it an edge.
- Possible reuse: depth-2 fade as an add-on to HB1's quote ladder (HB1 already quotes to MAX_DEPTH 2), not as a standalone strategy.
