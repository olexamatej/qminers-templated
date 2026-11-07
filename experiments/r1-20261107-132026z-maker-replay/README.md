# Standard-protocol replay of the 422k market maker

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T132255545668Z-9f94665fc5e1](../runs/20261107T132255545668Z-9f94665fc5e1/outcome.json) | r1-20261107-132026z-maker-replay-zero | — | 362e8208 / train | Dokončeno | 0 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132307761848Z-5d55461aa6db](../runs/20261107T132307761848Z-5d55461aa6db/outcome.json) | r1-20261107-132026z-maker-replay-maker | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2048.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive (reproduction, no strategy changes). Branch: `experiments/r1-20261107-132026z-maker-replay`.
Created 2026-11-07 UTC. Parent: [market-maker audit](../r1-20261107-123100z-inventory-mm-audit/README.md).

## 1. Hypothesis

The unchanged `strategies/inventory_market_maker.py` (SHA-256
`ff12c8d5a0188d48035c58639262e3065fe068b555269a49efc997820dc3507f`)
will reproduce **245,851 PnL**, zero penalty and ending inventory 49 on the
regular Round 1 train window, versus zero for no trading. This is a requested
reproduction of known evidence, not a new signal or a tuning attempt.

The 422,391 mentioned in chat was a full-file run: cash -580,509 plus ending
inventory 100 marked at 10,029, without penalty. It must not be compared directly
with shorter, cold-start split runs. The docs prescribe ordinary work on train;
validation and reserved test are not part of this reproduction.

## 2. Mechanism and protocol

Freeze the existing maker and template no-trading strategy as new runner
candidates under one hypothesis, seed 0, no parameter changes. Use the locked
Round 1 dataset `362e8208...`, train `[8661,7200000000)` microseconds, actual
native engine, depth 20, 5 ms latency, penalty-free limit 100, potential limit
1000, penalty 10,000/second. Start with a fresh account and preserve EOF drain
and sweep/fallback valuation. Capture native binaries and their build inputs as
explicit local artifacts so the frozen worker uses the verified native backend.
Use the ordinary runner and its comparison/notes, without rewriting any prior
run. Existing code and prior training outcomes have already been inspected.

Success requires exact reproduction of the maker result and a zero baseline,
zero penalties, equal data/engine/settings/environment and consistent fill
ledgers. No new tests, strategy promotion or competition submission are planned.

## 3. Actual results

Not run. Immutable runner IDs and comparison will be recorded here.


### Completed experiment

Both runner attempts completed on exactly **2,646,627 train events**. The frozen
workers were independently imported and asserted to select
`simulator._engine_native`; their native build inputs/binaries are retained as
explicit artifacts. Source/parameters were frozen before either run. The normal
runner verified input hashes and reconciled fill ledgers, cash and inventory.

| Policy | PnL | Penalty | End inventory | Filled IDs | Traded lots | Sampled drawdown | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No trading | 0 | 0 | 0 | 0 | 0 | 0 | 9.563 s |
| Existing market maker | **245,851** | **0** | **49** | 17,800 | 1,571,277 | 899 | 16.804 s |

Maker cash is -246,697; terminal markout is 492,548 (=49*10,052), giving
245,851 PnL. The 422,391 value came from the full 12,000-second tape, with a
continuous account and different terminal inventory/price. It is not the score
on this 7,200-second train experiment and cannot be substituted for it.

- [Maker request](../runs/20261107T132307761848Z-5d55461aa6db/request.json),
  [result](../runs/20261107T132307761848Z-5d55461aa6db/result.json),
  [outcome](../runs/20261107T132307761848Z-5d55461aa6db/outcome.json).
- [No-trading request](../runs/20261107T132255545668Z-9f94665fc5e1/request.json),
  [outcome](../runs/20261107T132255545668Z-9f94665fc5e1/outcome.json).
- [Runner comparison](compare-train.md); this command verified identical dataset,
  split, engine source, account mode, environment and execution settings.
- [Environment/data doctor](doctor.json) passed. Native source and binary hashes
  are frozen in each candidate/request; no backtest-engine code was changed.

Commands from the main checkout:

```bash
.venv/bin/python experiment.py run --config experiments/configs/r1-20261107-132026z-maker-replay-zero.json --split train
.venv/bin/python experiment.py run --config experiments/configs/r1-20261107-132026z-maker-replay-maker.json --split train
.venv/bin/python experiment.py compare 20261107T132307761848Z-5d55461aa6db --baseline 20261107T132255545668Z-9f94665fc5e1
```

Decision: **archive** this reproduction; its success criterion passed exactly.
Existing strategy/promotion status is unchanged. Validation, reserved test and
submission were not opened or run in this reproduction. Prior full-tape access
is separately recorded by the [PnL-interval report](../r1-20261107-125829z-certified-pnl/README.md);
these training scores are development evidence, not an unseen-test result.
