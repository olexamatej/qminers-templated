# Backlog příštího CSV

Všech 32 položek je plánovaných, výsledky **not run**. Datový hash, round ani skutečné experiment/run ID zatím nejsou přidělené. [Pravidla, rozpočet a aktivace](PLAN.cs.md).

## Diagnostika a správnost

| ID / priorita | Otázka / hypotéza | Závislosti | Evidence / způsob měření |
| --- | --- | --- | --- |
| D01 / P0 — Původ a identita | Ověřit zdroj, round, CSV hash, překryv a dosavadní přístupy. | — | Jedna registrace kanonického CSV; skutečné hranice train/validation/test nebo check; nejasný původ výslovně uveden. **Podpora:** registrace + ruční kontrola. |
| D02 / P0 — Kniha a objemová bilance | Rekonstrukce a nezávislá reference vysvětlují stejné matche a FIFO. | D01 | Nula nevysvětlených rozdílů v matchích a konzervaci; checkpointy knihy evidované. **Podpora:** samostatná analýza. |
| D03 / P0 — Časování eventů | Intenzita a mezery určují skutečné zpoždění příkazů. | D02 | Kvantily interarrival, bursty, mezery a skutečná aktivace vůči požadované latenci. **Podpora:** samostatná analýza. |
| D04 / P1 — Insert cancel IOC | Rozdělení typů, velikostí a životností popíše zdroje likvidity. | D02 | Počty a objemy podle typu/strany, residual IOC, životnost včetně pravého cenzorování. **Podpora:** samostatná analýza. |
| D05 / P0 — Spread depth fronta | Náklady crossing a množství před kotací omezují obchodovatelnost. | D02 | Časově vážený spread/depth, public versus plná kniha, agregace podle ceny, oddělené vlastní orders. **Podpora:** samostatná analýza. |
| D06 / P1 — Volatilita a režimy | Dynamika může být jiná než na předchozí pásce. | D02 | Kauzální grid, missingness, returns/ACF, předem dané bloky; režimy definované z train. **Podpora:** samostatná analýza. |
| D07 / P1 — Odezva na událost | Agresivní tok či ústup likvidity předchází následnému pohybu. | D02, D06 | Event-weighted markouty s počty a nejistotou; jeden agresor není více nezávislých impulsů. **Podpora:** samostatná analýza. |
| D08 / P0 — Správce příkazů | Callbacky, pending cancel, partial fill a EOF neporušují účetní stav. | D01 | Řízené scénáře: cash/inventory přesně z fills, pending kapacita, warm-up, EOF; všechny povinné příklady projdou. **Podpora:** projektové kontroly. |

## Signály

| ID / priorita | Otázka / hypotéza | Závislosti | Evidence / způsob měření |
| --- | --- | --- | --- |
| S09 / P0 — Imbalance touch | Nerovnováha nejlepší fronty předpovídá následující cenu. | D05, D06 | Podepsaný pohyb a korelace proti nulové predikci na train časových blocích, s intervaly a počty. **Podpora:** samostatná analýza. |
| S10 / P1 — Imbalance více cen | Hlubší kniha přidává informaci oproti nejlepší ceně. | S09 | Zlepšení proti S09 na shodných příkladech, bez ladění na validation. **Podpora:** samostatná analýza. |
| S11 / P0 — Event OFI | Změna poptávky/nabídky nese více informace než její stav. | D04, D05, D06 | Přesně definovaný event OFI, kauzální agregace; srovnání se S09 na stejném targetu. **Podpora:** samostatná analýza. |
| S12 / P1 — Agresivní objem | Podepsaný tok obchodů předpovídá pokračování nebo návrat. | D07 | Pevné znaménko a okno z train; všechny časové bloky a horizonty reportované. **Podpora:** samostatná analýza. |
| S13 / P1 — Momentum | Nedávný růst či pokles pokračuje i na nové pásce. | D06 | Podepsaný následný pohyb, závislost na spreadu, bez tvrzení o PnL. **Podpora:** samostatná analýza. |
| S14 / P1 — Návrat ceny | Odchylka od minulého lokálního středu má tendenci mizet. | D06 | Průměr/normalizace jen z minulosti; stejné targety jako S13 a všechny bloky. **Podpora:** samostatná analýza. |
| S15 / P1 — Ústup likvidity | Cancel versus replenishment u nejlepší ceny varuje před pohybem. | D04, D05 | Minulé eventy bez budoucí znalosti životnosti; přírůstek proti S09. **Podpora:** samostatná analýza. |
| S16 / P2 — Podmínění režimem | Spread/volatilita mění sílu nebo znaménko jednoduchého signálu. | S09, S11, S13, S14 | Nejvýše předem dané train skupiny; počty i neúspěšné skupiny zveřejněny. **Podpora:** samostatná analýza. |

## Obchodní varianty

| ID / priorita | Otázka / hypotéza | Závislosti | Evidence / způsob měření |
| --- | --- | --- | --- |
| T17 / P0 — No trade | Prázdná strategie dává nulový účet. | D08 | PnL=cash=inventory=penalty=own_fill_events=0 na příslušném splitu. **Podpora:** strategy runner; strategie zatím chybí. |
| T18 / P0 — Základní maker | Jednolotové kotování touch s omezením pozice může zachytit spread. | D02, D05, D08, T17 | Účet sedí; PnL proti T17, fill markout a koncová pozice; žádná penalizace. **Podpora:** strategy runner; strategie zatím chybí. |
| T19 / P1 — Širší kotace | Ústup o tick zlepší cenu fillů dost na vyvážení nižší četnosti. | T18 | Delta PnL proti T18 při stejném risku plus fills a markouty. **Podpora:** strategy runner; strategie zatím chybí. |
| T20 / P1 — Inventory skew | Silnější cenové řízení pozice sníží ztráty či propady. | T18 | Delta proti T18 při stejném cap; posoudit PnL i drawdown, nevybírat jen lepší metriku. **Podpora:** strategy runner; strategie zatím chybí. |
| T21 / P0 — Maker imbalance filtr | Omezení kotace proti signálu odstraní nepříznivé filly. | T18, S09 | Delta PnL proti T18, stejné limity; srovnat také R31, markouty a podíl času s kotací. **Podpora:** strategy runner; strategie zatím chybí. |
| T22 / P1 — Maker OFI filtr | OFI filtr přidá více než samotná nerovnováha. | T18, S11 | Srovnání T18 a T21 při shodném risku a účetním režimu. **Podpora:** strategy runner; strategie zatím chybí. |
| T23 / P1 — Taker momentum | Silné pokračování překoná spread a latenci. | D08, S12, S13 | Předem pevný vstup/výstup/čas držení; delta proti T17 a veškeré fill náklady. **Podpora:** strategy runner; strategie zatím chybí. |
| T24 / P1 — Taker návrat | Silný návrat překoná spread a latenci. | D08, S14 | Stejný risk a srovnatelné držení jako T23; všechny cykly včetně koncové pozice. **Podpora:** strategy runner; strategie zatím chybí. |

## Odolnost a kontrolní srovnání

| ID / priorita | Otázka / hypotéza | Závislosti | Evidence / způsob měření |
| --- | --- | --- | --- |
| R25 / P1 — Latence | Výsledek přežije 10/20 ms oproti základním 5 ms. | T18, T21 | Stejný kandidát a interval; změna enginu explicitně zachycena a ověřena; žádný --latency v dnešním runneru. **Podpora:** nutné rozšíření runneru. |
| R26 / P1 — Obnovování fronty | Menší churn ušetří místo ve frontě a zlepší fill kvalitu. | T18 | Předem dané 2 refresh politiky; PnL, fill markout, počet cancelů, čas na trhu. **Podpora:** strategy runner; strategie zatím chybí. |
| R27 / P2 — Velikost | Zisk roste s velikostí bez neúměrných výstupních nákladů. | T18 | Velikost a cap odděleně deklarované; PnL/lot, inventory, terminal markout. **Podpora:** strategy runner; strategie zatím chybí. |
| R28 / P1 — Limit rizika | Výsledek nezávisí jen na velké směrové expozici. | T18, T20 | Předem dané 2 cap hodnoty uvnitř penalty-free pásma, delta PnL/propad/pozice. **Podpora:** strategy runner; strategie zatím chybí. |
| R29 / P1 — Nákladová rezerva | Pevný fill ledger snese dodatečný hypotetický náklad. | T18 | Fee stress 0/0.1/0.5 na vyplněný lot z ledgeru; engine fee=0, žádné dvojí odečtení spreadu. **Podpora:** výpočet z uloženého běhu. |
| R30 / P0 — Stabilita v čase | Výsledek netvoří jen krátké příznivé období. | D06, T18 | Příspěvky equity po blocích, nejhorší blok, expozice a počty; nepředstírat nezávislost. **Podpora:** výpočet z uloženého běhu. |
| R31 / P0 — Náhodný filtr | Informace ze signálu pomůže více než prosté omezení obchodování. | T18, T21 | Kauzální náhodný filtr s předem danými seedy 11/23/47 a přibližně stejnou aktivitou z train; všechny výsledky. **Podpora:** strategy runner; strategie zatím chybí. |
| R32 / P1 — Odebrání složek | Zlepšení lze připsat konkrétní složce strategie. | T21, T22 | Ablace signálu/risku/refresh po jedné; stejné baseline a účetní nastavení, celý seznam variant. **Podpora:** strategy runner; strategie zatím chybí. |
