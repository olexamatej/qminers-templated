# Návrh evaluace Qminers — 7. 11. 2026

**Rozhodnutí k review: sample používat jen pro vývoj; skutečně unseen lokální test nyní nemáme.** Pro další dosud neprozkoumaná data rezervovat pozdější časový blok před jejich analýzou, vybírat strategii na postupné validaci a rezervu otevřít jednou po zmrazení. Soukromý backtest pořadatelů je samostatné finální soutěžní hodnocení.

## 1. Co víme a co už není unseen

Navazuje na [probíhající audit](t3-thread://v1/mcp:577c0733-3d37-4ec7-9b9c-8a6ea58330c9), jeho [report](../sample_audit_20261107/REPORT.cs.md), [manifest](../sample_audit_20261107/results/manifest.json) a [souhrn](../sample_audit_20261107/results/00_sample/summary.json). Celou analýzu neopakujeme; nová kontrola čte pouze časování a identitu souboru.

- V `data/` je pouze `.gitkeep` a `sample.csv.gz`: **syntetický starter**, nikoli skutečná playground/round data. [README](../../README.md) výslovně popisuje vložený post-trade trend a odlišnost round dat.
- Celý sample již prošel deskriptivní analýzou, porovnáním signálů a obchodními sondami, včetně poslední čtvrtiny. Znalost pozdějšího trendu a výsledků ovlivňuje další návrhy. Nový řez, jiný seed modelu ani přejmenování `test` tuto znalost neodstraní. Staré výsledky jsou retrospektivní diagnostika; zde netvrdíme původní předregistraci auditu.
- Pouhá kontrola schématu, hashe a časového rozsahu budoucí rezervy nemusí odhalit ekonomický výsledek. Grafy cen, režimy, labely, korelace nebo PnL přes rezervu už její nezávislost ohrožují. Evidovat **co, kdo a kdy viděl**; při pochybnostech použít označení „již prozkoumáno“. Neznalost fitovacího algoritmu nestačí, když výsledky zná člověk vybírající strategii.
- Nová neprozkoumaná část může být lokální test, pokud ji předem oddělíme. Nové round číslo samo nezaručuje nové záznamy: zkontrolovat původ a překryv s dřívějšími datasety. Přejmenovaná kopie není nezávislý test.

## 2. Konkrétní hranice dostupného sample

CSV `Time` jsou sekundy simulace, **nikoli UTC ani čas konání kola**. Engine převádí na `int(round(float(Time)*1e6))`. První event je v `0`, poslední v `3599,000003 s`; celkem **53 758 řádků**. Intervaly jsou `[začátek, konec)`, shodné timestampy patří celé do stejného bloku; pořadí řádků zachovat.

| Blok | Čas CSV v sekundách | Eventy | Použití nyní |
| --- | --- | ---: | --- |
| A | `[0; 900)` | 12 970 | train |
| B | `[900; 1800)` | 13 552 | train |
| C | `[1800; 2700)` | 13 580 | vývojová validace 1 |
| D | `[2700; 3599,000004)` | 13 656 | vývojová validace 2, již prozkoumaná |
| Final unseen | **není** | — | čeká na nová data / private backtest |

Konec `3599,000004` je o mikrosekundu za posledním eventem, nikoli dodatečná obchodní historie. Tabulka čtvrtin původního auditu má v D o jeden řádek méně, protože používá ostrý konec rovný poslednímu timestampu. Náš manifest zahrnuje poslední event. Auditové signály a sondy navíc používají podíly skutečné délky, tedy hranice přibližně `1799,500001` a `2699,250002 s`; jejich PnL se **nesmí přiřadit** našim mírně jiným hranicím.

Doporučení není obecné „50/25/25“. Zachovává půlhodinový rozvojový úsek a dva přehledné patnáctiminutové bloky pro návaznost na audit. Audit v těchto přibližných čtvrtinách našel 144/152/152/156 market obchodů, ale pevná sonda měla později jen **39 dokončených obchodních cyklů na blok**. Ani ty nemusí být nezávislé. Z jedné syntetické hodiny nevyvozovat statisticky spolehlivý soutěžní výkon.

**Walk-forward, tedy postup vpřed v čase:** WF1 fit na A+B → měření C; WF2 nový fit stejným postupem na A+B+C → měření D. Výsledek C už je při druhém kroku minulost. Kandidáti, horizonty a pravidlo refitu musí být před během určené; nové ruční změny podle C se počítají jako další experimenty. D je dnes také vývojová validace. Souhrn obou bloků a nejhorší blok hodnotit společně, nevybírat jen vítěznou část.

Náhodně rozdělené řádky by promíchaly téměř totožné sousední stavy knihy a budoucí režimy do train. Neslouží jako hlavní evaluace. Náhodné minibatch pořadí **uvnitř train** je v pořádku. Oddělovat celé skutečně nezávislé epizody lze, ale více syntetických seedů stále ověřuje jen daný generátor.

## 3. Protokol pro nové playground/round soubory

1. **Před ekonomickou analýzou:** zapsat zdroj, round/instrument/epizodu, hash, schéma, počet řádků a časové meze; také známé překryvy a dosavadní přístupy. Začínat od historie potřebné pro platnou knihu. Máme-li více samostatných sessions, dělit na jejich hranicích; nepovažovat hodinovou pauzu automaticky za reset knihy.
2. **Rezervovat souvislý konec.** Přístup oddělit od analytických skriptů a jejich globálních souhrnů, ideálně s týmovým správcem rezervy. Samotné filtrování ve strategii nebrání analytikovi v prohlížení zbytku. Uložit manifest do Gitu před tuningem; rezervu neprohlížet při hledání „hezčího“ režimu. Zpřesnění délky podle train dělat před otevřením validace, pouze v dosud neprozkoumané části; později hranice zmrazit. Již otevřenou validaci nelze přesunem hranice proměnit v unseen.
3. **Délku odvozovat z úlohy:** určit nejdelší label `H`, okno příznaků `W`, dobu držení a závislosti výsledků měřené jen v train. Pracovní délka závislosti `L` je alespoň maximum horizontu, doby držení a pozorované paměti PnL/signálu. Ani vzdálenost `L` sama nedokazuje nezávislost. Počítat oddělené obchodní cykly nebo časové bloky, nikoli fills či eventy.
4. **Dočasná plánovací brána:** pro krátkou jednoduchou strategii cílit na nejméně 50 oddělených cyklů v každém ze dvou validačních bloků a 100 ve final rezervě, současně alespoň 20 bloků délky `L` v každé hodnocené části. To je provozní minimum pro rozumnou diagnostiku, **nikoli test významnosti nebo univerzální sample size**. Pro přesnost průměrného PnL použít z train hrubě `n ≈ (1,96*s/δ)^2`, kde `s` je směrodatná odchylka samostatných blokových výsledků a `δ` předem zvolená potřebná přesnost. Se závislostí, těžkými chvosty a málo režimy je tento odhad optimistický; řídit se větším požadavkem a uvést nejistotu.
5. Z train odhadnout konzervativní počet použitelných cyklů za hodinu; délka rezervy musí pokrýt požadovaný počet i více než jeden krátký režim. Neposouvat její začátek podle již naměřeného final PnL nebo skutečného počtu výhodných příležitostí. Nedostatek obchodů po otevření znamená neprůkazný test, nikoli důvod vyzkoušet jiný řez.

**Jasně dočasný příklad pro nový soubor s přesně 5 hodinami kontinuální historie:** train `[0; 7200)`, validation 1 `[7200; 10800)`, validation 2 `[10800; 14400)`, final `[14400; 18000)`; poslední interval uzavřít mikrosekundu za skutečným posledním eventem, pokud je přesně v 18000. Dvě hodiny train dávají prostor pro fit a posouzení závislosti, dvě hodinové validace pro změnu režimu, poslední hodina pro jednorázovou kontrolu. Platí pouze pokud train potvrzuje potřebnou četnost, dostatek historie pro zvolený model a krátké `H/W/L` vůči hodině. **Pětihodinové soutěžní kolo neznamená pětihodinový datový soubor.** Tyto časy nejsou pozorované hranice dosud chybějících dat.

Pokud rezerva podle četnosti potřebuje dvě hodiny, rezervovat je a zmenšit prostor hledání/model; pokud potom nezbudou dva smysluplné validační bloky a dostatečný train, přiznat nedostatek dat. U nové jediné hodinové historie bez dostatku samostatných cyklů je lepší veškerou veřejnou hodinu poctivě označit jako vývoj a spoléhat na private hodnocení než tvrdit slabý desetiminutový unseen důkaz. Režimy zkoumat na train/validation; finální období nemusí obsahovat všechny a jeho přesouváním podle cen bychom test vybírali.

Po prvním metadata průchodu novým souborem nahradit příklad manifestem s **konkrétními skutečnými timestampy**, velikostí rezervy a důvodem. Dnešní číselný manifest platí výhradně pro sample; pro chybějící round data nelze poctivě uvést reálné časy.

## 4. Co se smí učit a co nesmí překročit hranici

**ML fit** mění váhy modelu podle příkladů. **Tuning** je i lidská volba prahu, okna, směru obchodování, velikosti pozice, příznaků, exekuce či strategie po přečtení PnL. Ručně psaná strategie tedy může být přeučená bez jediného ML modelu.

Scaler, imputace, clippingové kvantily, výběr příznaků, PCA, normalizační průměry i cílové transformace se fitují **jen na train konkrétního foldu**. Uložit je spolu s pořadím a jednotkami příznaků. Validation i final používají zmrazenou transformaci; nenormalizovat je vlastními celosouborovými průměry. Kauzální průběžný odhad z minulosti je možný jen jako předem stanovená součást strategie, stejná v replay i nasazení.

Pro label `mid(t+H)-mid(t)` smí příklad patřit do fitu pouze tehdy, když **poslední skutečný zdroj cíle je striktně před koncem fitovacího intervalu**. Příklad v `t=1795 s`, `H=10 s` nepatří do train končícího v 1800. Při přesném desetisekundovém cíli platí `t<1790`; `t=1790` už ne. To je purge: odstranění příkladů s cílem přes hranici. Cíle do dalšího bloku nesmí zasahovat ani při měření predikce ve validačním bloku.

Dočasný strop `H=10 s` navazuje na auditové signály 1/5/10 s; `W=60 s` je pouze startovní limit pro nové jednoduché příznaky. Audit měl také delší deskriptivní markouty: při jejich použití jako labelu strop zvýšit. U labelu „do uzavření obchodu“, proměnlivého horizontu nebo prvního dostupného budoucího kotování rozhoduje **skutečný poslední timestamp závislosti**, ne jen nominální `H`. Neúplný cíl u konce souboru zahodit, nedoplňovat budoucností. Překrývající se labely uvnitř bloku nejsou nezávislé vzorky.

Další mezera (embargo) má zde výchozí hodnotu **0 navíc k purge**, protože train leží vždy před validací. Případnou mezeru zdůvodnit délkou konkrétní závislosti z train, předem zapsat a neměnit podle výsledku. Embargo nenahrazuje kauzalitu ani neodstraňuje znalost prozkoumaného testu.

## 5. Kniha, zahřátí a účtování segmentů

**Nestačí vyříznout CSV a spustit jej s prázdnou knihou.** Objednávka vložená před hranicí může stále stát ve frontě; pozdější cancel odkazuje do minulosti. Knihu rekonstruovat od skutečného začátku epizody nebo z ověřeného úplného checkpointu. Hodina historie příznaků a historie potřebná pro knihu jsou různé věci. Pořadí eventů a FIFO zachovat, snapshot na hranici nebrat z budoucnosti.

Pro zde navržené samostatné bloky:

- Před `a` přehrát pouze minulou market historii; strategii dávat stejné veřejné snapshoty a trades jako za běhu, se zakázaným odesíláním vlastních objednávek. Žádné budoucí doplňování chybějící strany knihy. Fitovací parametry zůstanou zmrazené.
- Příznaky zahřát alespoň přes `W` dostupné minulosti (nebo předem určený burn-in EMA). Na skutečném začátku epizody bez historie obchodovat až po zahřátí; tuto ztracenou příležitost zachovat ve výsledku. Celosekundové vzorkování je v sample známá past; používat poslední dostupný minulý stav a chybějící knihu nevyplňovat příští kotací.
- Na začátku skórované části `a` začít s inventory 0, cash 0, bez vlastních resting i pending příkazů, nulovou penalizací. Nová instance strategie; zahřát jen veřejné časové příznaky. Stav navázaný na vlastní fills/objednávky a PnL musí být čistý. Žádné přenesení cash nebo ztrát z tréninku.
- Během `[a,b)` účtovat všechny fills a dobu překročení limitu. Na konci zahrnout zbytkovou inventory terminálním pravidlem enginu, nikoli ji bezplatně smazat. Lokální engine má latenci 5 ms, žádné fees, limit pozice 100, potenciální pozice 1000 a penalizaci 10 000/s nad limitem; používat explicitní CLI konfiguraci, ne předpokládat totožné konstruktorské defaulty.

**Pozor na konec replay:** [engine](../../simulator/simulator.py) po EOF aktivuje všechny pending požadavky, i s časem po posledním market eventu, a teprve pak počítá `cash + markout(inventory) − penalty`. `markout` je hypotetický sweep proti market knize s extrapolací poslední ceny, nikoli fyzický fill. CLI nemá přepínač začátku/konce ani zahřátí; tento návrh takový runner neimplementuje. Budoucí adaptér musí deklarovat, zda zachovává tuto EOF konvenci, a uvést fills/čas/penalizaci z doběhu zvlášť. Nesmí skrytě použít další market eventy za `b`. Pro srovnání s oficiálním runtime zachovat ověřenou konvenci; umělý segmentový doběh je omezení důkazu o souvislém obchodování.

Alternativou pro **souvislý provoz** je jediný běh vybrané strategie bez resetů. Pak přes hranici přenést vše: inventory, cash, resting/pending objednávky, FIFO, příznaky, vlastní fill stav i penalizační čas. Příspěvek segmentu je `E(b−)−E(a−)`, kde `E=cash+markout−kumulovaná_penalizace`; mezilehlý markout je jen ocenění, nesmí fyzicky uzavírat účet. Rozdíly se musí sečíst na celkovou změnu equity. Nekombinovat tuto řadu s nezávislými běhy začínajícími flat a nenazývat součet resetovaných bloků jedním souvislým PnL.

Před použitím obchodního adaptéru ověřit na krátké známé pásce: objednávku přežívající hranici, následný cancel, latenci pending příkazu přes hranici, zákaz obchodů při warm-up, účet na začátku bloku, poslední event a EOF doběh, nezměněný minulý výstup po změně budoucího suffixu, součet rozdílů equity a terminální ztrátu otevřené pozice. **Dnešní kontrola manifestu tyto obchodní vlastnosti neověřuje.**

## 6. Rozpočet pokusů, zmrazení a otevření testu

- Dočasný lokální rozpočet na round: **nejvýše 12 kompletních konfigurací** přes stejné dva validační bloky, včetně baseline a neúspěšných pokusů; žádná velká grid search. To je týmový návrh, nikoli limit pořadatelů. Změna příznaků, horizontu či rozhodování po výsledku je nový pokus. Refit stejného předem určeného kandidáta v dalším foldu není nový kandidát; stále se loguje jako běh.
- Před prvním porovnáním zapsat kandidáty, rozpočet a metriku: nejvyšší součet čistého PnL za shodné validační bloky při stejných limitech; předem vyřadit kandidáty s penalizací nebo překročením deklarovaného drawdown budgetu. Číselný drawdown budget a velikost pozice určit z train před validací. Při shodě preferovat jednodušší strategii, pak nižší drawdown. Zvlášť zveřejnit nejhorší blok, fill count, samostatné cykly, inventory, terminal markout a penalizaci; součet nesmí skrýt jeden kolaps.
- Evidence každého pokusu: ID, čas, datový hash a manifest, code commit, konfigurace/seed, fitovací rozsah a artefakty scaleru/modelu, metrika obou bloků, náklady/latence, důvod změny, výsledek včetně selhání a co bylo otevřeno. Průběžně commitovat do 30 minut; žádný squash/rebase/force-push.
- Po výběru zmrazit kód, parametry, feature contract, reset/účtování, risk i předem zadané baseline. Je dovoleno jednou přefitovat vybraný ML postup na train+validation se stejným purge vůči final; nejde o důkaz kvality tohoto refitu, tu měří až final. Bez ML není co refitovat. Vytvořit hash skutečného finálního souboru.
- Otevřít rezervu **jednou**, spustit předem zmrazené kandidáty/baseline a reportovat i ztrátu nebo málo obchodů. Testové metriky neslouží k přepínání vítěze. Zlepšení po jejich přečtení je nový vývoj; starý test se stává validací. Nové potvrzení vyžaduje jiná neprozkoumaná data. Ani nepoužití testu v gradientu nechrání před opakovaným lidským výběrem.

## 7. Public, private a hranice dnešní evidence

[Aktuální pravidla](https://github.com/olexamatej/my-quant/blob/master/wiki/sources/arena-dashboard-info-2026.md) říkají: dashboard vyhodnocuje odevzdání na **stejných public datech**; po uzávěrce běží zvolená final strategie na **private backtestu**. Public PnL je kontrola běhu a další vývojová informace, nikoli nezávislé potvrzení. Soutěžní score je kombinace standardizovaných private PnL s vahami 0,8/1/1/1,2; nelze jej odhadnout ze samotného lokálního public PnL.

Oficiální limit je **10 submissions na round, vždy jen jedna probíhající evaluace**. Navržený provozní rozpočet: do 2 kontrol kompatibility, do 3 předem odůvodněných oprav/kandidátů, 1 ověření zmrazeného souboru a 4 pokusy jako rezerva na chyby; není cílem limit vyčerpat. Před uzávěrkou zkontrolovat hash, úspěšný stav a explicitně vybranou final submission. Poslední úspěšná je výchozí final, neúspěšná ji nenahrazuje. Zde se nic neuploadovalo; tyto kroky jsou návrh pro tým.

Čtené lokální zdroje: nově přidané [CORE_KNOWLEDGE.md](../../CORE_KNOWLEDGE.md), [wiki index](../../../my-quant/wiki/index.md), [dashboard HIGH PRIORITY](../../../my-quant/wiki/sources/arena-dashboard-info-2026.md), [overfitting](../../../my-quant/wiki/concepts/backtest-overfitting.md), [realistický backtest](../../../my-quant/wiki/concepts/realistic-backtesting.md), [actual edge](../../../my-quant/wiki/analyses/actual-edge.md). Dashboard text je uživatelem dodaný oficiální obsah, nikoli dnešní kontrola přihlášené stránky. Starší wiki označovala některé mechaniky za neznámé; zdejší engine už matching, fees a latenci specifikuje. Identita vzdáleného runtime, soukromí repozitáře ani přístup `antoninkriz` zde nebyly ověřovány.

## 8. Lokální artefakt a ověření

[sample_splits.json](sample_splits.json) je vývojový manifest, **ne konfigurace podporovaná simulator CLI**. [check_splits.py](check_splits.py) pouze čte soubor: kontroluje hash, časové pořadí, přesné pokrytí, počty, chronologii foldů a odmítá označení development manifestu jako unseen final. Nesestavuje LOB, nefití model ani nespouští strategii; neumí certifikovat, kdo data předtím viděl, purge labelů nebo izolaci účtu.

```bash
python3 research/evaluation_protocol_20261107/check_splits.py
python3 -m unittest discover -s research/evaluation_protocol_20261107 -p 'test_*.py' -v
```

Ověření: checker zahrnul všech 53 758 řádků do A/B/C/D; **8/8 cílených testů prošlo** (reálný sample, krajní časy a shody, překlad času, chybný hash/pořadí, mezery/překryvy, foldy a zákaz final). Také **3/3 projektových testů** `python3 -m unittest discover -s tests -v` prošlo s mockovanou sítí, bez uploadu. Ověřeno v Pythonu 3.13.15 z existujícího prostředí auditu, navíc i systémovým 3.12.3; bez instalace závislostí. Jde o příklady a omezené hodnotové vlastnosti podle `feature-verification`/`verify-properties`, nikoli ověření obchodního adaptéru. Raw výpis je mimo repo v `/tmp/qminers-evaluation-protocol-20261107/verification.txt`.

Workspace na začátku: `main@07e6c7f`, cizí změna `AGENTS.md` a rozpracovaný audit. Během práce se sdílený checkout posunul přes `3414b72` na `b070133` (commit auditu); opakovaný preflight potvrdil tentýž root/branch a nezměněný engine i sample. Znovu čtené `AGENTS.md` nově odkazuje na CORE_KNOWLEDGE, který jsme také přečetli. Tento úkol větev nepřepínal ani neaktualizoval; mění jen vlastní adresář.
