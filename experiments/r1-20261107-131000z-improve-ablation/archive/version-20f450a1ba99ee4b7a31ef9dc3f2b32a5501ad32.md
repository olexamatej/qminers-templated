# r1-20261107-131000z-improve-ablation — Přínos zlepšení ceny o tick u InventoryMarketMaker

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-131000z-improve-ablation / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-131000z-modify-shrink-pull` (sdílený kód a baseline běh B0) |
| Stav / rozhodnutie | `planned` / `pending` |
| Vytvorené | 2026-11-07 13:10 UTC |
| Parent | [inventory-mm-audit](../r1-20261107-123100z-inventory-mm-audit/README.md); požadavek z [vyhodnocení experimentů](../../research/experiment_evaluation_20261107/REPORT.md) na ablaci `improve` |
| Baseline | B0 z [modify-shrink-pull](../r1-20261107-131000z-modify-shrink-pull/README.md) (C001 chování, stejný engine) |

## 1. Hypotéza

**Pokud InventoryMarketMaker nebude zlepšovat cenu o tick (`improve=0`), jeho train PnL se změní méně než o 1 %, protože spread ≥ 3 ticky nastává jen v 0.07 % času; zisk tedy pochází z kotování na nejlepší ceně ve frontě.**

- Kandidát I0: `improve=0`, jinak C001.
- Kritérium: |PnL(I0) − PnL(B0)| / PnL(B0) < 1 % na celém train → podpořeno; jinak vyvráceno a zlepšení ceny je podstatná část zisku.

## 2. Čo funguje a ako to funguje

planned; not run.

## 3. Výsledky po spustení

not run
