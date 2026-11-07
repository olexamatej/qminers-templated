# Round 2: předání po uzavření starých sessions

Snapshot 7. 11. 2026. Toto je přehled pro další práci, nikoli nový tržní experiment. Autor zachycení: Dominik Huml / `gpt-6.1-sol` / medium. Původní autorství výzkumu zůstává v jeho reportech a vláknech.

## Která vlákna mají ještě smysl

| Vlákno | Úloha |
| --- | --- |
| [Round 2 · aktuální stav a další postup](t3-thread://v1/f68e7255-c578-40fc-b50a-a7ac12029afa) | Hlavní předání a pokračování na nových datech. |
| [Prepare for Round Two](t3-thread://v1/47251118-ca08-412e-af2f-797ad82860b1) | Dokončuje fyzickou archivaci modelů, odstranění regenerovatelných cache a související testy. Nezastavovat uprostřed necommitnutých změn. |
| [Fetch Main for New Dataset](t3-thread://v1/1d13d42e-fde7-4374-aad3-ebe9bea0e37a) | Aktuální R2 kontext. R2 walk-forward je uzamčený i v CLI a pushnutý jako `a14abfc`. Na aktuálním main prošlo 15 testů. Žádný nový tržní backtest tam neběžel. |

Všech 25 starých hlavních/fork sessions dostalo archivní stav, historie a odkazy zůstávají dostupné. [Podrobný soupis 23 dalších vláken](THREADS.cs.md) zaznamenává jejich výstupy před uzavřením. Zbývající dvě historické hlavní sessions byly kontrolované zvlášť: PnL kampaň a její monitor.

## Co přenášíme na nový trh

- HB5 jako dosud odeslanou referenci. Jeho zhruba 701k private výsledek je údaj uživatele z Round 1, nikoli měření Round 2. HB6 na private nebyl ověřen.
- G, V, HB1 a queue-mm jako kontroly. Ablace G → V → HB5 oddělí základní take-replace, pojistky a ENTRY. Kalibrace v HB5 omezuje takes; samotný pasivní forecast netlumí.
- Společný evaluator: expanding walk-forward, kauzální fitting a stejné časové plány pro kandidáta i baseline. Prefix/FIFO rekonstrukce, pending příkazy, účetnictví a frozen zdroje zůstávají podstatné.
- Záznam neúspěšných směrů: blanket withdrawal filtry, přímé mnohoparametrové ladění PnL, blokování kapacity hlubokými vrstvami a lepší R² bez obchodního zlepšení. Další pokus potřebuje nový mechanismus.
- Výkon a předpověď hodnotit zvlášť. Na novém cenovém procesu může forecast-driven placement snížit objem tak, že lepší PnL/lot celkovou ztrátu nevynahradí.

Žádné staré R1 pořadí ani fitted váhy nejsou R2 důkaz. Historická full-tape, resetovaná CV a nová train-only skóre se nemíchají do jednoho žebříčku.

## Zachráněné nedokončené poznatky

Před zavíráním byly byte-for-byte zachyceny původně necommitnuté soubory z jiných worktrees. [Provenance](provenance.json) obsahuje původní cesty a hashe. Hashe zde dokládají identitu kopie, nikoli správnost modelu.

| Artefakt | Co je doložené a jak ho používat |
| --- | --- |
| [HB8](preserved/push-1m/candidates/hb8.py), [původní receipt](preserved/push-1m/ledger/h6_hb8.jsonl) | Novější kombinace Z nad HB5. Legacy native běhy zapsaly a/b/c 153425 / 145979 / 143855, validation 144072,90 a full 724382,96. Poslední dávka doběhla během kontroly sessions. Nejde o nový společný evaluator, nezávislý holdout ani automatickou promotion. Před přenosem ověřit na R2 train. |
| [Z](preserved/push-1m/tracks/Z/SUMMARY.md) | Kombinace kauzálního výběru forecast expertů a bohatšího forecastu. Zachovaný standalone zdroj a ledger. Fit prefixy a historická expozice omezují tvrzení o přenosu. |
| [AC](preserved/push-1m/tracks/AC/SUMMARY.md) | Syntetická citlivost na režim. Změny rychlostí/velikostí nemusely být problém, ale při nezávislé latentní ceně forecast maker ztrácel proti queue-mm ve všech sedmi popsaných seedech. To je výzkumná hypotéza pro R2, nikoli jeho výsledek. |
| [Původní cv.py](preserved/legacy-cv/cv.py) | Unikátní necommitnutý legacy nástroj zachován. Pro novou práci používat společný evaluator, ne zavádět znovu druhý runner. |

AA2 a BB byly nově spuštěné další R1/oracle/synthetic směry. Vlastnící vlákno je ukončilo přes `task_cancel`. Obě podúlohy mají ověřený stav `interrupted`, žádný aktivní run a byly archivované. Následná host kontrola nenašla procesy staré R1 kampaně. Zachované dílčí soubory nejsou dokončené výsledky. Záznam uzavření je v [closure.json](closure.json).

Další relevantní omezení z vláken: Top10 audit měl hotové záznamy 22 konfigurací / 50 native běhů navzdory statusu `cancelled`. HB5 stress `pred×1.6` v Pareto vlákně neproběhl. Status session proto sám neříká, zda její výsledky existují.

## Co skutečně běželo

První host kontrola našla R1 HB8 harness se třemi Python workery i při UI stavu hlavního vlákna `completed`. Dávka poté sama doběhla; nebyla násilně ukončena. Byly zkontrolované i skryté delegated sessions, protože jejich běh nezávisí na tom, zda je rodičovské vlákno zavřené.

Pětiminutová automatická kontrola staré PnL kampaně je pozastavená (`scheduled-task:fbd2236f-8385-428e-a06c-ad01790f24a5`, `enabled=false`, bez dalšího času spuštění). Podpůrné MCP služby nejsou backtesty a nebyly ukončovány. Průzkum procesů se vztahuje k tomuto devboxu, nikoli ke strojům dalších členů týmu.

## Aktuální Round 2

Nový dataset je už v novější uložené historii `origin/main`. Při prvním snapshotu tohoto předání byl lokální main `8352f27`, cached origin/main `572e708` a v checkoutu probíhal rozsáhlý necommitnutý úklid. Nekopírovat staré R1 příkazy a nepřepisovat či nestashovat tuto práci kvůli rychlému pullu. Fyzický úklid už je uložený v lokálním commitu `8b8cab6`; v checkoutu ještě zůstávají cizí změny a vůči novému `origin/main` se historie rozchází. Sladění patří vlastníkovi úklidu. Tento audit žádnou synchronizaci nedělá.

Autoritativní [R2 pravidla a splity](https://github.com/olexamatej/qminers-templated/blob/572e708/experiments/ROUND2_SPLITS.cs.md) a [training guide](https://github.com/olexamatej/qminers-templated/blob/572e708/experiments/TRAINING.cs.md) jsou připnuté k přečtenému commitu. Manifest datasetu má CSV SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, 2 193 064 eventů a 100 minut.

| Část | Sekundy CSV | Úloha |
| --- | --- | --- |
| train | `[0.000067,3600)` | Výzkum, fit a výchozí walk-forward |
| validation | `[3600,4800)` | Potvrzení předem zmrazených kandidátů |
| test | `[4800,5999.996014)` | Rezerva pro finální výběr |

Výchozí R2 plán je již ověřený plánovačem, algoritmus kvůli kratší pásce měnit netřeba:

| Fold | Fit na minutách přibližně | Hodnocení v minutách |
| --- | --- | --- |
| 1 | 0–22,5 | 22,5–30 |
| 2 | 0–30 | 30–37,5 |
| 3 | 0–37,5 | 37,5–45 |
| 4 | 0–45 | 45–52,5 |
| 5 | 0–52,5 | 52,5–60 |

První ekonomický krok bude nová společná baseline HB5/V/G/HB1/queue-mm na R2 train, po kontrole nativního backendu a registraci nových kandidátů. Teprve z tohoto výsledku vybrat konkrétní problém pro další experiment. V tomto předání se nový R2 tržní běh, tuning ani submission nespouští.

## Rozsah kontroly

Přečteny konce všech 25 předchozích hlavních/fork vláken dostupných při zahájení, plus nově vzniklá R2 session a aktivní R1 podúlohy. Není to nové kompletní přečtení všech historických tool výstupů. Kontrolovány aktuální T3 stavy, fronty zavíraných sessions, plánované úlohy, cached Git historie a projektové procesy na hostu. Výsledky byly převzaty z původních receiptů, nikoli nově přeměřeny.

Nově vzniklé [Explain Scope and Parallelization](t3-thread://v1/8d3beaae-1233-482b-9b86-5d57450a938f) vysvětluje rozsah plánované kampaně V1–V6. Výpočet nespustilo a zůstává dostupné pro aktuální rozhodnutí o R2. Není součástí 25 historických archivovaných sessions.
