# r3-20261108-015600z-large-ioc-follow — react to large executed IOCs on C003

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r3-20261108-015600z-large-ioc-follow / 3 |
| Team member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` (runner attribution line) |
| Branch | none: main checkout, as in the two preceding experiments. Other sessions are active there; only this experiment's paths are committed. |
| Created | 2026-11-08T01:56Z, before any walk-forward measurement of this code. A 2-minute smoke run checked integration only. |
| Parent | C003 [`strategies/hybrid_mm_r3_regime_fv.py`](../../strategies/hybrid_mm_r3_regime_fv.py), SHA-256 `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec` |
| Baseline | C003 run [`20261108T010012657393Z-b7a8413552ad`](../runs/20261108T010012657393Z-b7a8413552ad/outcome.json): 217012, penalty 350, sampled drawdown 9624. Rerun here as `-baseline`. |
| Code | [strategy.py](strategy.py): C003 plus `FOL_*` (follow-take) and `PUL_*` (pull) constructor arguments; both off is C003. |

## Prior observation (why)

From [research/r3_bait_orders_20261108](../../research/r3_bait_orders_20261108/README.md): R3 train only, offline
plus standalone probes, all exploratory.

- **Large IOCs are the only taker class with a per-trade edge.** It is +0.94 ticks/lot at 1 s, gone by 60 s. The
  hour-end +3.2 is trend carry. Executed lots per `taker_order_id` are visible in `trades`.
- **Following 5 ms later at the opposite touch** (`results/ioc_anatomy_300.txt`):
  - executed ≥ 300: −0.5 at 50–100 ms, break-even at 250 ms, +0.96 at 2 s, +0.09 at 10 s;
  - stronger for sweeps of 3+ levels (+2.1 to +3.0 at 1 s), for ≥ 600 lots (+1.0 to +1.4), and after a ≥ 2-tick
    move the same way (+2.4);
  - the same shape in both train halves.
- **Standalone follow probes** (round trip with IOC exit; `results/probe_follow_windows.txt`):
  - ≥ 600 lots, 100-lot size, 2 s hold: +35.8k;
  - ≥ 300-lot sweeps of 3+ levels, 1 s hold: +29.1k, positive in all six windows; the top-5 seconds contribute 4.4k.
- **C003 at ≥ 600 events** (`results/c003_vs_trigger.txt`):
  - fully against the IOC (−100) in 31% of them; the mid then drifts +2.5 ticks its way over 2 s;
  - already with it in 56%;
  - for sweeps, already with it in 71%.
- **C003's passive fills against the flow** within 1 s after ≥ 600 IOCs: +0.01 / −0.67 / −1.60 ticks/lot at
  1 / 5 / 30 s (`results/c003_overlap.txt`).

## 1. Hypothesis

**If C003 reacts to large executed market IOCs — following them with an IOC that may flip its position up to the band,
and/or pulling for 1 s the passive side that trades against them — then net PnL on R3 train expanding walk-forward
rises versus C003, and the same reactions fired 5 s late do not.**

| Candidate | Params | Role |
| --- | --- | --- |
| `-baseline` | `baseline.py` (C003 bytes) | matched baseline |
| `-off` | `{}` | parity |
| `-f600` | `FOL_ON=1, FOL_X=600` | follow-take on ≥ 600 executed lots |
| `-fsw` | `FOL_ON=1, FOL_X=300, FOL_LV=2` | follow-take on ≥ 300-lot sweeps of 3+ levels |
| `-p600` | `PUL_ON=1, PUL_X=600, PUL_HOLD_US=1000000` | pull the against-flow passive side for 1 s |
| `-f600p` | `-f600` + `-p600` | both |
| `-f600late` | `-f600` + `FOL_DELAY_US=5000000` | follow placebo |
| `-p600late` | `-p600` + `PUL_DELAY_US=5000000` | pull placebo |

- Follow size: `_take` sized to band room, capped at 200 lots. It is skipped below 20 lots of room, has a 200 ms
  cooldown, and is sent as an IOC at the current market-only touch.
- Pass: ≥ +2% (≥ 221352), ≥ 3/5 paired fold wins, penalty ≤ 350, sampled drawdown ≤ 9624, and more than the matching
  placebo.
- Concrete enough for [FUTURE_STRATEGIES](../FUTURE_STRATEGIES.md): additionally, the three largest paired seconds
  explain < 50% of the gain.
- **Caveat fixed now:** the thresholds come from offline analysis of these same train hours, so this is in-sample
  development evidence. Validation and test stay closed. Seven variants, no further search.

## 2. Mechanism — proposed, not yet verified

- `_ioc_sig` runs at the start of each callback. It sums executed lots and the price range per market
  `taker_order_id` over `trades`; `book_side == 'ask'` means an aggressive buy.
- **Follow:** schedules `(now + FOL_DELAY_US, sign)`. Due follows run right after C003's own take block through
  `_take`, which cancels same-side passive quotes and sizes to the band. It sets `last_take_us`, so C003's forecast
  takes pause for their 200 ms cooldown. Exit is left to C003's normal logic.
- **Pull:** opens `[now + PUL_DELAY_US, + PUL_HOLD_US)` on the side against the flow (after a big buy: no asks). The
  target is dropped there and the unchanged `_side` cancels resting orders.
- Expected failure modes:
  - C003 is often already with the IOC at the band (nothing to add);
  - a follow that flips C003 may be flipped back by its forecast within the 2 s edge window;
  - the position is held past 10 s, where the edge turns negative;
  - pulls also give up good fills.

## 3. Results after running

Not run.

### Progress

| UTC / run / commit | Member / model / effort | What was tried | Result / lesson |
| --- | --- | --- | --- |
| 2026-11-08T02:00Z | LufyCZ / claude-opus-5-5 / xhigh | registered, seven variants fixed | not run |
