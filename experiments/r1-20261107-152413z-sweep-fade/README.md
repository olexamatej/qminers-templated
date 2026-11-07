# r1-20261107-152413z-sweep-fade — Sweep fade: deep resting orders that catch and fade multi-level sweeps

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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
