# Round 1: dokončený zmrazený výběr

Vybrán **týmový InventoryMarketMaker C004 od LufyCZ** (původní commit `d8f7e02`). Koordinátor jej znovu změřil a ověřil; nejde o nový návrh tohoto DAGu. Výběr je dokončen podle protokolu zmrazeného před otevřením validation. Test zůstává zavřený.

## Skutečná validation kohorta

| Kandidát | Run | PnL | sampled DD | Penalty | Filled IDs | Lots | Koncová I | Runtime s | Frozen kritéria |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| C004 | [20261107T132546744911Z-d11c187f0077](../../experiments/runs/20261107T132546744911Z-d11c187f0077/outcome.json) | 30448 | 109 | 0 | 7825 | 134058 | -20 | 15.914 | prošel |
| T20 | [20261107T132546744718Z-3c04f438e125](../../experiments/runs/20261107T132546744718Z-3c04f438e125/outcome.json) | 865 | 48 | 0 | 5527 | 5527 | -1 | 19.113 | prošel |
| no-trade | [20261107T132627241843Z-b9dea84bf065](../../experiments/runs/20261107T132627241843Z-b9dea84bf065/outcome.json) | 0 | 0 | 0 | 0 | 0 | 0 | 13.332 | prošel |

Validation `[7200000000,9600000000)` µs, 882 283 eventů; stejný Python 3.13.15, použité zdroje enginu, účet, 5 ms, FIFO, fees 0 a public20. Každý účet začal flat po kauzální rekonstrukci market historie. Tři unikátní ekonomické konfigurace z globálního limitu 12, žádné další ladění podle validation. Technický neúspěch před spuštěním workeru je zachován, nikoli přepsán.

## Rozhodnutí a riziko

C004 i T20 splnily kladné PnL, sampled DD ≤250, penalty 0, runtime ≤900 s a skutečné filled+pending riziko ≤20. Nulová kontrola má nulový účet a žádné filly. Vyšší PnL vybírá C004; rozhodnutí se již nemění podle testu.

C004 TRAIN: PnL **87 906**, sampled DD **107**, tři příspěvky jednoho souvislého účtu **28 756 / 29 634 / 29 516**. Nejde o součet resetovaných replayů. První dva blokové endpointy používají sekundové as-of vzorky. TRAIN audit všech 40 114 odeslání: directional bounds −20 až +20, žádné porušení. Validation audit všech 13 528 odeslání: stejné meze, žádné porušení. T20 validation: 8 327 kontrol, meze −9 až +8. Pending cancel neuvolňuje rezervaci; cancel_failed ji také neuvolňuje. Potvrzené množství cancelů, own fills, koncový účet a remaining book souhlasí.

PnL obsahuje skutečné EOF sweep ocenění: C004 validation cash 230 528 + terminal markout −200 080 − penalty 0 = 30 448, inventory −20. T20 10 869 −10 004 =865, inventory −1. Sampled DD nevyjadřuje nejhorší intrasekundový propad. Nejde o private soutěžní skóre ani důkaz na nedotčeném testu.

## Přesný kandidát a původ

- Candidate: `r1-20261107-123100z-inventory-mm-audit-C004`.
- Zvolený validation run: `20261107T132546744911Z-d11c187f0077`.
- Params: `lot_size=20, max_position=20, max_orders=3, skew=0.0, edge=0.5, improve=1`.
- [Neměnný config](../../experiments/configs/r1-20261107-123100z-inventory-mm-audit-C004.json).
- [Měřený standalone source](../../experiments/runs/20261107T132546744911Z-d11c187f0077/source/experiments/r1-20261107-123100z-inventory-mm-audit/strategy.py).
- Strategy SHA-256 `1b1fbfda3ed7c1e5c6f224258e82425960d818a0d76893c7c7f6f7c87d27fe6e`.

**Parametry configu jsou součást kandidáta.** Samotný parametrizovaný soubor má jiné konstruktorové defaulty; nesmí být zaměněn za ověřený lot20/cap20 běh. Žádná upravená standalone submission verze ani upload nevznikly.

## Co experimenty rozhodly

T18 PnL 2 836 / DD 532. Inventory skew T20 snížil TRAIN PnL na1 590 i DD na68. Touch imbalance T21 dosáhl1 077 /644, OFI T22 jen227 /892: tyto filtry nepodpořily povýšení obchodní strategie. R27 quantity2 zvýšil PnL na4 101, ale výnos na lot klesl proti T18. R31 má pouze dva provedené seedy (−325, +722); třetí je odložený, nelze tvrdit dokončení tříseedové kontroly. Tyto běhy nejsou párovou ablací přídavku imbalance nad T20.

T18 continuous bloky +295/+1 241/+1 300. R29 hypotetické poplatky jsou postprocessing, nikoli nové engine běhy. R30M všech36 fill markout point estimates kladných na0.1/1/5s; podmíněné na vlastním impacted replay path, nikoli samostatný důkaz alpha. S09/S11 na společné masce upřednostnily imbalance ve všech devíti buňkách, ale signálová predikce sama nezaručila lepší execution. [Všechny TRAIN runy](TRAIN_RESULTS.cs.md).

## Provozní uzavření a reprodukce

- [Původní frozen protokol](validation.frozen.json), [předem zapsaná technická routing oprava](validation.routing.json), [strojové rozhodnutí](validation.decision.json).
- Routing použil skutečné C001 TRAIN rodiče T20/no-trade: tracker nepřipouští nový C002 rovnou na validation. Byte identity strategií, params a použitých engine sources byla ověřena; žádný nový TRAIN replay.
- První pokus C004 skončil před workerem, protože v souběžně používaném prostředí přibyl Cython. Izolované `/tmp/qminers-round1-frozen-31315` obnovilo přesnou zaznamenanou sadu balíků bez změny společné `.venv`.
- C004 source mapa navíc obsahuje nepoužitý `simulator/native.py`. Strict compare C004 proti T20/T18 proto netvrdíme jako prošlý. Použité engine hashes souhlasí; [strict compare T20/no-trade](validation.compare-t20-control.json) prošel.
- Pro kontrolu malých evidencí: `python research/round1_execution_20261107/verify_validation.py`. Konkrétní lifecycle audit je `decision-gate/pending_risk.py`; vyžaduje ignorované skutečné logy, není náhradní simulátor.
- Vlastní čtyři dočasné pracovní engine pins byly po doběhu obnoveny do Git HEAD. Snapshoty změřených běhů zůstávají neměnné. Nový native backend nebyl přepsán.
- Ostatní neprovedené fáze jsou explicitně skipped/deferred podle změny priority uživatele. R25 alternativní latence nemá ověřenou podporu; R33/T34 zůstávají nepublikované odložené drafty. Žádné falešné PnL ani tvrzení o dokončení všech130 fází.
- Zbývající replaye k tomuto rozhodnutí: **0**. Žádný další vývoj nebo validation tuning v této kampani. Test/final/submission/push neprovedeny.
