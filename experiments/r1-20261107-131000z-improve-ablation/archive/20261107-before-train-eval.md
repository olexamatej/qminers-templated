# r1-20261107-131000z-improve-ablation — Přínos zlepšení ceny o tick u InventoryMarketMaker

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T131437534663Z-c8ec63bff493](../runs/20261107T131437534663Z-c8ec63bff493/outcome.json) | r1-20261107-131000z-improve-ablation-I0 | — | 362e8208 / train | Dokončeno | 243941 | 899 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-131000z-improve-ablation / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-131000z-modify-shrink-pull` (sdílený kód a baseline běh B0) |
| Vytvorené | 2026-11-07 13:10 UTC |
| Parent | [inventory-mm-audit](../r1-20261107-123100z-inventory-mm-audit/README.md); požadavek z [vyhodnocení experimentů](../../research/experiment_evaluation_20261107/REPORT.md) na ablaci `improve` |
| Baseline | B0 z [modify-shrink-pull](../r1-20261107-131000z-modify-shrink-pull/README.md) (C001 chování, stejný engine) |

## 1. Hypotéza

**Pokud InventoryMarketMaker nebude zlepšovat cenu o tick (`improve=0`), jeho train PnL se změní méně než o 1 %, protože spread ≥ 3 ticky nastává jen v 0.07 % času; zisk tedy pochází z kotování na nejlepší ceně ve frontě.**

- Kandidát I0: `improve=0`, jinak C001.
- Kritérium: |PnL(I0) − PnL(B0)| / PnL(B0) < 1 % na celém train → podpořeno; jinak vyvráceno a zlepšení ceny je podstatná část zisku.

## 2. Čo funguje a ako to funguje

Kód: [modify-shrink-pull/strategy.py](../r1-20261107-131000z-modify-shrink-pull/strategy.py) s `improve=0` (ostatní flagy vypnuté = C001). Stejný engine a prostředí jako B0.

## 3. Výsledky po spustení

| Kandidát | Run | Train PnL | Δ vs B0 | Fills / objem | Bloky 20 min | Penalty |
| --- | --- | ---: | ---: | --- | --- | ---: |
| B0 improve=1 | [`…e0604f396d7f`](../runs/20261107T131437542271Z-e0604f396d7f/outcome.json) | 245 851 | — | 17 800 / 1 571 277 | 39 934 · 36 907 · 42 619 · 40 783 · 40 757 · 44 851 | 0 |
| I0 improve=0 | [`…c8ec63bff493`](../runs/20261107T131437534663Z-c8ec63bff493/outcome.json) | 243 941 | −1 910 (−0,78 %) | 17 746 / 1 567 380 | 39 891 · 36 700 · 41 865 · 40 830 · 40 384 · 44 271 | 0 |

[compare-train.md](compare-train.md). Podpořeno: rozdíl 0,78 % < 1 %. Zisk C001 pochází převážně z kotování na nejlepší ceně ve frontě; zlepšení o tick přidává necelé 1 % a je lepší v 5 z 6 bloků, proto ho ponechat. Rozhodnutí: `archive` (otázka zodpovězena, C001 beze změny).
