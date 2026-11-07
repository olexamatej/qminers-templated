# Syntetické repro životního cyklu objednávek

Attribution: **Dominik Huml / gpt-6.1-sol / low**. Datum: 2026-11-07 UTC.
Šest deterministických historií (pět otázek, dvě pořadí IOC/cancel), pouze vlastní CSV o 5–6 řádcích. Žádná R2 páska nebyla otevřena. Lead checkout byl pouze čten; předchozí adresář `t3-aefa90fd/research/r2_lifecycle_probe_20261107/` neexistoval.

## Očekávání a výsledky

[expectations.json](expectations.json) byl zapsán příkazem `prepare.py` **před prvním během**. Nebyl po běhu upraven. Společný [probe_strategy.py](probe_strategy.py) vybírá historii podle názvu fixture. Nejde o kandidátní obchodní strategii ani o odhad PnL na soutěžních datech.

| Otázka | Očekávání před během | Native | Python reference | Výsledek |
| --- | --- | --- | --- | --- |
| 1. Latence send/cancel/modify; akce před market row | Send v 0 → accepted 5000 µs; v 4999 chybí. Cancel/modify v 6000 → účinné 11000; v 10999 původní množství. Sell v 11000 už zasáhne druhý bid po modify, první je zrušen. | Přesně tyto časy; fill druhého bidu 1 lot, zbývá 1. | Shodné | PASS |
| 2. Fill během pending cancel | Buy 2 loty; cancel odeslán 6000, due 11000. Sell 8000 vyplní jednou 2 loty; cancel v 11000 rejected. | Jeden fill event, inventory +2, volume 2; žádný canceled event. | Shodné | PASS |
| 3. Modify a FIFO | Market ahead 1 → user 4 → market behind 5. Modify user na 2 v 7000, due 12000. Sell 3 v 12000 vezme ahead 1 a user 2. | Ve 11999 user stále 4; modified 12000; fill ahead→user; behind zůstává 5. | Shodné | PASS |
| 4a. IOC take→cancel ve stejném callbacku | Vlastní bid99/ask101 jsou aktivní; IOC buy102 ×3 přeskočí vlastní ask a vezme market ask102; obě kotace zrušeny. | Jeden market match 3 loty, cash −306, inventory +3, volume 3; žádné vlastní kotace ani self-match. | Shodné | PASS |
| 4b. Cancel→IOC take ve stejném callbacku | Stejný konečný účetní stav jako 4a. | Stejný účetní stav; pořadí private eventů odpovídá pořadí akcí. | Shodné | PASS |
| 5. Private fill vs public snapshot stejného eventu | Poslední public 6000 má mid 100,5. Sell v 8000 vyplní user100 a market99; private fill před public8000, který má mid 99,5. | Private fill v 8000 vidí uložený mid 100,5; až následný public callback hlásí 99,5. | Shodné | PASS |

Porovnání zahrnuje **celé callback traces i celý SimulationResult**, nikoli jen PASS příznaky. Výstup: `PASS: 6 histories per backend; full traces and SimulationResult identical.` Úspěšný návratový kód 0.

## Interpretace same-event jump

Při private fillu lze použít poslední dříve doručený public callback jako `mid_pre`. První public callback po fillu už obsahuje dopad celé market row, v tomto repro i následné spotřebování market bid99. Jeho midpoint proto není předobchodní midpoint. V repro je změna −1 tick (100,5 → 99,5). Snapshoty zde zahrnují vlastní objednávky; pokud rozklad používá pouze market midpoint, musí jej počítat zvlášť. Repro nedokazuje ekonomickou kauzalitu rozkladu PnL.

Private callback běží uvnitř matching smyčky. Public callback přijde po dokončení market row; více fillů může sdílet tentýž poslední public snapshot. Pending user akce se mohou aktivovat mezi market řádky, aniž by každá vyvolala public callback.

## Zdrojová evidence

Autoritativní čtený zdroj: `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/`. HEAD a SHA-256 zdrojů, native binárek i fixture jsou v [results.json](results.json). Číslované výřezy přímo z tohoto checkoutu jsou v [source_evidence.txt](source_evidence.txt).

- `simulator/simulator.py:853–935`: send, cancel i modify počítají `ready_at_us = current_ts_us + _accept_delay_us`; `:359` nastavuje výchozích 5 ms.
- `simulator/simulator.py:804–817,967–984`: due akce před market row, pak public snapshot; akce se časově seřadí a aktivují v ready čase. Equal-ready akce zachovávají pořadí vložení přes stabilní sort.
- `simulator/simulator.py:1049–1074`: cancel hledá právě resting order; po úplném fillu je cancel rejected.
- `simulator/simulator.py:1113–1163`: modify pouze zmenší množství existující objednávky, bez vyjmutí a opětovného vložení do FIFO.
- `simulator/simulator.py:247–267,1165–1257`: user taker přeskočí vlastní makery; aktualizace inventory/cash a private fill jsou součástí matchingu před návratem k public callbacku.
- `simulator/_engine_native_helpers.pxi:33–58`: native výběr protistrany zachovává kontrolu owner a FIFO.

## Opakování

Ze svého worktree spusť:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 research/r2_lifecycle_probe_20261107/run_probe.py
```

Runner používá `L/.venv/bin/python`, `PYTHONPATH=L`, `PYTHONDONTWRITEBYTECODE=1`, kde `L` je výše uvedený lead checkout. Reference navíc nastaví `QMINERS_PYTHON=1`; native ho odstraní. Každý backend běží v samostatném procesu a assertuje skutečný modul `ExchangeSimulator`: `simulator._engine_native` versus `simulator.simulator`. Nastavení: latency 5 ms, public depth 20, position 100, potential position 1000, penalty 10000/s; log paths None.

`prepare.py` reprodukuje fixtures a očekávání; při běžném opakování jej není třeba spouštět. `run_probe.py` přepíše lokální `results.json`. Pro změněný lead zdroj nejprve zkontroluj jeho identitu; stávající výsledky popisují pouze zachycené hashované vstupy.

## Rozsah ověření

Metoda feature-verification: omezené deterministické lifecycle historie s nezávislými očekáváními, hraničními časy due−1/due, stale cancelem a oběma pořadími IOC/cancel. Riziko: zdvojený fill/expozice, ztráta priority a chybné časování midpointu. Pozorovaný výsledek: všech šest historií na obou enginech prošlo; plná parita.

Jde o lokální probe mimo automatické CI, bez změny simulátoru, bez generovaných náhodných historií a bez tvrzení o úplnosti všech možných interleavingů. „Právě jednou“ zde znamená jednou za konkrétní match; jedna objednávka může správně obdržet více partial fill eventů. Ochrana proti self-match sama nezabrání legitimnímu fillu pasivní kotace jiným market eventem během pending cancel. Zachycené příklady nedokazují bezpečnost libovolné strategie ani souběžného runtime.
