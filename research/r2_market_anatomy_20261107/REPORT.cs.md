# Anatomie trhu R2: kde máme informaci a kde mizí zisk

Analýza: Dominik Huml · `gpt-6.1-sol` · medium · 7. 11. 2026. Pouze R2 train, první hodina. Všechna čísla níže jsou naměřená, pokud nejsou označena jako hypotéza nebo návrh.

**Doporučení: zachovat forecast a selektivní takes, další experiment zaměřit na kvalitu pasivního vstupu při rozporu počtu a objemu objednávek.** Dosavadní problém nevypadá jako prostý nedostatek obchodů nebo trvale špatně zvolený směr. Ve dvou ztrátových oknech prodělávají uzavřené longy i shorty. Krátká informace existuje, ale běžně nestačí zaplatit agresivní vstup a výstup. Přímé odstranění forecastu už v dřívější řádné ablaci prohrálo ve všech pěti oknech.

Tento report nepovyšuje novou strategii. Odděluje nově změřený trh a predikční diagnostiku od dřívějších obchodních běhů, jejichž receipts a účty byly znovu ověřeny.

## 1. Rozsah a důvěryhodnost dat

- CSV SHA-256: `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.
- Ekonomická data pouze `[67, 3600000000)` µs: **1 313 720 událostí**. Validation a test se pro tuto práci neotevřely. Celosouborový hash ověřil identitu bez cenové analýzy suffixu.
- Native simulator, 20 ticků zveřejněné hloubky na stranu, 5 ms latence, penalty-free pozice ±100, potenciální pozice 1000, pokuta 10 000/s. Observer neposlal žádnou objednávku; výsledné vlastní PnL a objem jsou nula.
- **Druhý, nezávislý FIFO replay** z heapů a OrderedDict prošel všech 1 313 720 událostí. Na každé ověřil bid/ask a obchodovaný objem proti native výstupu, každých 1000 událostí také touch množství a veřejnou hloubku. Shoduje se všech 115 352 matchů. Objemová bilance má přesně nulový zbytek.
- Instrument je anonymní. Z těchto dat nezjistíme market cap, ticker, měnu ani skutečné identity účastníků. Order ID není participant ID. Cenové jednotky jsou ticky a velikosti loty.

[Souhrn](results/summary.json), [nezávislý audit](results/independent-fifo.json), [testy](results/tests.txt).

## 2. Je to likvidní, rychle obnovovaný trh s úzkým spreadem

| Veličina | Naměřeno na R2 train |
| --- | ---: |
| Události za sekundu | 364,9 |
| Obchodovaný objem | 4 128 560 lotů, přibližně 1146,8/s |
| Agresivní buy / sell objem | 2 043 803 / 2 084 757 lotů |
| Časově vážený spread | 1,169 ticku |
| Čas s jednostickovým spreadem, pokud má kniha obě strany | 87,76 % |
| Medián množství na touch bid / ask | 749 / 775 lotů |
| Průměr počtu objednávek na touch bid / ask | 15,02 / 15,39 |
| Průměr součtu hloubky do 5 ticků od touch na obou stranách | 5434 lotů |
| Podíl této hloubky na zveřejněné hloubce do 20 ticků | 98,43 % |
| Cenové rozpětí midpointu | 9842 až 10007,5 |
| Čas bez platné oboustranné knihy | přibližně 2,123 s |

Průměry a mediány knihy v tabulce jsou časově vážené, nikoliv průměry přes události. Hloubka do 5 ticků znamená nejlepší cenu a další čtyři cenové ticky; nejde o pět neprázdných hladin. Součet dvou stran není objem, který lze okamžitě provést jedním směrem.

**Důsledek:** při připojení na nejlepší cenu zpravidla stojíme za frontou několikanásobně větší než náš penalty-free inventář. Výhoda může vznikat z jejího rozpadu a udržení priority. Zvětšení objemu nebo přidání vzdálených hladin samo o sobě neřeší kvalitu fillu. Vzdálenější veřejná hloubka obsahuje málo dodatečného objemu; tím ale není dokázáno, že nemá predikční informaci.

### Objednávky mizí hlavně rušením

| Tok | Naměřeno |
| --- | ---: |
| LIMIT inserty | 641 475 |
| IOC inserty | 30 843 |
| Cancel zprávy | 641 402 |
| Cancel skutečně živé objednávky / již odstraněné objednávky | 553 601 / 87 801 |
| Plně vyplněné resting objednávky | 87 815 |
| LIMIT vložený objem | 46 692 051 lotů |
| Zrušený zbývající objem | 42 554 461 lotů |
| Medián skutečné životnosti do cancelu / plného fillu | 292,8 / 314,0 ms |
| Lotově vážený medián stáří maker objednávky při matchi | 329,9 ms |
| Podíl vyplněných lotů na maker objednávkách mladších 5 ms | 0,765 % |

Žádný LIMIT insert na této části pásky okamžitě nekřížil knihu; celý změřený agresivní objem pochází z IOC. To je pozorování konkrétního feedu, nikoliv obecné pravidlo simulátoru. IOC požadovalo 4 946 537 lotů; 817 977 nevyplněných lotů se zahodilo.

Cancel zprávu po již vyplněné objednávce nelze počítat jako nové stažení likvidity. Nezávislá rekonstrukce tento rozdíl skutečně sleduje. U přirozených LIMITů bylo zrušeno asi 91,1 % vloženého objemu. Terminálně zůstalo 59 objednávek s 9030 loty; jejich životnost je zprava cenzorovaná.

**Důsledek:** další rozumný směr je informace o struktuře a rozpadu fronty, nikoliv odhad identity „velkého hráče“ z Order ID. Přirozené stáří tržních maker objednávek není odhad pravděpodobnosti fillu našich hypotetických objednávek.

## 3. Pět milisekund: málo pohybů midpointu, ale přibližně dvě změny knihy

Na pravidelné 20ms mřížce, od 60. sekundy:

- V následujících 5 ms proběhne v průměru **1,82 události**, medián 2, p99 6.
- Midpoint se změní v **1,80 %** platných vzorků; bid v 0,94 %, ask v 0,94 %.
- Poslední tržní zpráva je v okamžiku mřížky průměrně 3,04 ms stará, medián 1,97 ms, p99 15,94 ms.

To **nedokazuje zanedbatelnost latence**. Fronta se mění i při stejné ceně a škodlivé pohyby se mohou soustředit právě do situací, ve kterých dostaneme fill. Je to nepodmíněná statistika trhu, nikoliv statistika našich vybraných vstupů. Mřížka také není callback strategie: rozhodovací informace je poslední dostupná zpráva k danému času.

Níže uvedené hlavní predikční cíle začínají až na posledním pozorovaném midpointu k `t + 5 ms`. Pohyb do tohoto okamžiku nepočítáme jako dostupný budoucí výnos.

## 4. Které jednoduché informace přežijí forward kontrolu

Definice:

- **QI:** `(bid lots − ask lots) / (bid lots + ask lots)` na touch.
- **NI:** stejná nerovnováha z **počtu objednávek**, bez vah podle velikosti.
- **Flow100:** znaménko čistého agresivního objemu za posledních 100 ms; buy je kladný.
- U každého aktivního signálu měříme `sign(signal) × změna midpointu` od +5 ms do +1005 ms. Nulové signály se vynechávají. Toto číslo není obchodní PnL.

| Signál: průměrný směrový pohyb za 1 s po latenci, ticky | F1 | F2 | F3 | F4 | F5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| QI: množství na touch | +0,155 | +0,042 | +0,129 | +0,197 | +0,076 |
| NI: počet objednávek na touch | +0,215 | +0,249 | +0,193 | +0,211 | +0,172 |
| Flow100 | +0,258 | +0,572 | +0,305 | +0,192 | +0,218 |
| Momentum za poslední 1 s | +0,140 | +0,079 | +0,175 | −0,107 | +0,054 |

NI má na 1s cíli korelace **0,083–0,091** ve všech pěti oknech. Objemová QI je slabší a proměnlivější. Flow100 má korelace 0,109–0,177; jeho znaménko ale aktivuje jen přibližně 12–13 tisíc vzorků z asi 22,5 tisíce na fold. Nelze tedy srovnávat samotný průměr Flow100 a NI jako stejně široce dostupnou příležitost.

### Nejužitečnější rozlišení: počet a objem si protiřečí

Následující tabulka stále obchoduje pouze hypotetické **znaménko QI**, bez vstupních nákladů:

| Stav na touch: směrový pohyb QI za 1 s, ticky | F1 | F2 | F3 | F4 | F5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Počet a množství ukazují stejným směrem | +0,225 | +0,200 | +0,211 | +0,248 | +0,163 |
| Počet a množství ukazují opačně | **−0,169** | **−0,447** | **−0,107** | **−0,054** | **−0,206** |

Rozpor nastává asi ve 4,1–4,2 tisíce vzorků na fold, přibližně v pětině vzorků s nenulovou QI. V této podmnožině je znamení podle **počtu** automaticky opačné než podle objemu; právě směr podle objemu má záporný průměr ve všech pěti oknech.

**Pozorování:** rozdíl je konzistentní napříč okny. **Hypotéza mechanismu:** několik velkých objednávek zkresluje objemovou nerovnováhu proti širšímu množství malých objednávek. Nemáme participant identity ani důkaz manipulace nebo spoofingu.

Nejde o pět nezávislých potvrzení na nových trzích. Minutové clustery dávají na fold jen osm skupin; orientační intervaly pro rozpor ve F3 a F4 zahrnují nulu. Měřili jsme více signálů a horizontů bez korekce na násobné zkoušení. Výsledkem je **kandidát na samostatně registrovanou ablaci**, nikoliv hotová trading brána.

[Úplné signály](results/signals.json), [podmíněné tabulky](results/conditional.json).

## 5. Více vstupů nezaručuje lepší predikci a predikce neplatí spread

Změřil jsem tři předem pevné lineární diagnostiky:

1. `book`: QI, NI, nerovnováha množství do 5 ticků.
2. `flow_momentum`: flow100/flow1s a poslední cenové změny za 100 ms, 1 s a 10 s.
3. `combined`: předchozí vstupy, pozorovaná variace za 1/10 s, spread a logaritmy touch množství; celkem 13 vstupů.

Každý fit používá pouze expanding prefix; středování a škálování se učí z tohoto prefixu. Cíle končí striktně před scored oknem. Počáteční podíl je 0,375 a následuje pět oken po přibližně 450 s. Při 100ms cíli má `book` kladné zlepšení MSE proti nulové predikci ve všech pěti oknech, přibližně 1,3–3,3 %. Na 1s cíli je zlepšení malé, 0,3–1,1 %.

| Zlepšení MSE vůči nulové predikci, 1s horizont | F1 | F2 | F3 | F4 | F5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `book` | +0,3 % | +1,1 % | +1,1 % | +0,5 % | +0,5 % |
| `combined` | **−24,4 %** | přibližně 0,0 % | +1,0 % | −0,3 % | +0,4 % |

Výrazné selhání kombinace ve F1 zůstává v headline výsledcích; neodstraňoval jsem outliery a nehledal nový feature subset. Na 5s horizontu jsou výsledky nestabilnější. Tyto modely nejsou HB25 a jejich metriky nejsou přímým testem přesnosti nebo PnL HB5.

### Překážka pro plošný taker

Pro každý vzorek jsem navíc ocenil hypotetický jednolotový vstup na touch v +5 ms a výstup na opačném touch v cílovém čase. Odečítá se tedy půlka spreadu na vstupu **i** výstupu. Bez hlubšího slippage, bez garance dostupného množství, bez skutečných objednávek a bez dodatečné výstupní latence.

**Všech 60 kombinací model × horizont × fold má záporný průměr tohoto touch-to-touch proxy.** Nejlepší je přibližně −0,196 ticku. Jednoduchý `book` na 1s horizontu předpoví znaménkem v průměru jen 0,135–0,340 ticku pohybu, zatímco samotný běžný vstup potřebuje asi půl ticku a obousměrné křížení zhruba tick.

To vyvrací přínos **plošného** vstupu těmito diagnostikami za uvedených podmínek. Nevyvrací selektivní taker: HB5 aktivuje jiné podmínky, využívá inventory, ceny a konkrétní exekuci. Skutečné selektivní fills níže mají odlišný výsledek.

[Predikční metriky](results/models.json), [koeficienty, scaling a časové hranice](results/coefficients.json).

## 6. Trh mění režim hlavně cenově, ne počtem zpráv

| Fold | Čas, minuty | Změna midpointu | Průměrný spread | Průměr trailing 10s absolutní variace | Historické HB5 fixed PnL |
| --- | --- | ---: | ---: | ---: | ---: |
| F1 | 22,5–30 | +53 | 1,173 | 30,74 | +16 207 |
| F2 | 30–37,5 | +28 | **1,320** | **42,05** | **−27 092** |
| F3 | 37,5–45 | +28 | 1,205 | 32,78 | **−10 118** |
| F4 | 45–52,5 | −18 | 1,112 | 17,99 | +13 082 |
| F5 | 52,5–60 | −5 | 1,109 | 18,50 | +22 420 |

Prvních pět sloupců je nový market-only replay. Poslední je samostatná dřívější kohorta s pevnými historickými vahami; tyto sloupce proto neurčují přesnou kauzální atribuci PnL. Celková aktivita je v 5min blocích téměř konstantní, 360,8–366,9 zpráv/s. Ztrátové prostředí tedy nerozpoznáme jen podle frekvence callbacků.

**Pozorování:** F2 má nejširší spread a největší krátkou variaci; F3 je také náročné. **Co z toho neplyne:** že univerzální vypnutí při vysoké volatilitě vydělá. Existující samostatný pokus s volatility tercily nepřenesl svůj závěr shodně do F4 a F5. Jeho dvě okna navíc používala refit kohortu, proto jeho čísla nemícháme do účtů fixed HB5.

### Extrémy midpointu zásadně mění měřítko variance

Ze změn midpointu mezi po sobě jdoucími platnými oboustrannými stavy:

- **27 pohybů velikosti alespoň 10 ticků tvoří 67,40 % součtu čtverců eventových změn.**
- 39 pohybů alespoň 5 ticků tvoří 70,08 %.
- Z oněch 27 událostí proběhl match v deseti. Průměrný spread po události je 24 ticků, medián 9.
- Spread alespoň 5 ticků trvá celkem jen **8,399 s**, 0,233 % času s oběma stranami.

Jde o **eventovou kvadratickou variaci**, nikoliv o tvrzení, že 67 % zisku nebo 67 % sekundové volatility způsobilo 27 obchodů. Midpoint se může silně pohnout vyprázdněním jedné blízké strany bez proveditelného obchodu za tuto midpoint cenu. Ani tyto stavy ale automaticky neoznačujeme za chybu dat. Nezávislý replay je reprodukuje.

**Důsledek:** při další práci reportovat vedle MSE i kalibraci, fill-conditioned markout a trading ablace. Robustnější target nebo zacházení s řídkou knihou je samostatná hypotéza; odstranění nejhorších historických cenových stavů by vytvořilo zavádějící obrázek.

[Bloky](results/blocks.csv), [foldy](results/folds.csv), [tail diagnostika](results/tails.json).

## 7. Co říkají skutečné účty HB5

Ověřil jsem dřívější runner receipts pro **fixed historical weights**, stejné locked train a pět expanding oken. Shodují se dataset, evaluation plan, prostředí, očekávaný i skutečný native backend, execution config a všechny zachycené non-strategy zdroje.

| Stejná fixed kohorta | PnL součet pěti resetovaných účtů | Pokuta | Obchodované loty |
| --- | ---: | ---: | ---: |
| HB5 | **+14 498,87** | 545,13 | 464 402 |
| Nulový forecast | −27 842,10 | 840,10 | 544 434 |
| Bez pasivního forecast skew | −21 242,16 | 2068,16 | 561 213 |

HB5 poráží obě varianty v **5/5** oknech. Vůči nule má +42 340,97, vůči odstranění pasivního skew +35 741,03. Oba rozdíly jsou podmíněné danou politikou a **nesčítají se**. Nulový forecast vypíná také další chování závislé na signálu; nejde o izolovanou feature ablaci.

**Nesmí se směšovat** s původním refit benchmarkem HB5 +9994,64 / G +10086,13 / V +6522,64. Oba benchmarky mají shodné train splity, ale jiný způsob dostupnosti a fitu vah. Nejde o dvě měření téže strategie za totožných podmínek.

### Pro ztrátu nepotřebujeme špatný směr ani dlouhé uvíznutí v inventory

Z plných fixed HB5 ledgerů F1–F3 jsem znovu spočítal FIFO a přesně zrekoncilioval cash, finální inventory, loty i distinct filled order IDs vůči každému `result.json`. Instrumentovaný výsledek se rovná neinstrumentovanému výsledku.

| FIFO účet | F1 | F2 | F3 |
| --- | ---: | ---: | ---: |
| Uzavřený long: ticků na lot | +0,517 | **−0,442** | **−0,211** |
| Uzavřený short: ticků na lot | +0,189 | **−0,532** | **−0,209** |
| Průměrné držení longu | 0,719 s | 0,602 s | 0,763 s |
| Průměrné držení shortu | 0,782 s | 0,675 s | 0,703 s |
| Časově vážená absolutní inventory | 77,44 | 78,71 | 77,57 |
| Čas přesně na +100 nebo −100 | 55,06 % | 58,37 % | 52,98 % |

V F2 prodělávají obě strany, přestože se uzavírají průměrně **rychleji** než v F1. V F3 je ztráta rovněž oboustranná. Samotné „rychleji otáčet inventory“ proto není doložené řešení. Stejně tak podobná absolutní inventory nerozlišuje dobrý a špatný režim.

FIFO je účetní rozklad uzavřených lotů. Neobsahuje pokuty ani terminální likvidační ocenění otevřených lotů; jeho součet se nesmí zaměnit za simulator PnL.

### Pasivní fill může sebrat více než celý spread

Přepočtený 1s markout od skutečné fill ceny, lotově vážený:

| Skutečné fills | F1 | F2 | F3 |
| --- | ---: | ---: | ---: |
| Maker | +0,186 | **−0,408** | **−0,187** |
| Taker | +0,433 | **+0,994** | **+0,518** |

Reference je poslední zaznamenaný strategy-observed market midpoint k danému horizontu, bez našich objednávek. Cíle bez následného pozorování uvnitř foldu se **vynechávají**, nikoliv přicvaknou na konec. Přesné jmenovatele jsou ve výsledcích. Strategie může při jednostranné knize dočasně ponechat poslední quote; referenci proto nepovažujeme za garantovaný okamžitý midpoint celé knihy.

Markout takeru už zahrnuje jeho skutečnou vstupní cenu. Nezahrnuje pozdější výstupní náklady. Není důkazem, že přesunutí dalších obchodů z maker do taker role zlepší PnL. Přesto dobře vysvětluje, proč není správné plošně rušit už existující selektivní takes jen proto, že jednoduchý plošný taker proxy selhává.

Pro F4/F5 zde nejsou úplné fixed HB5 ledgery. Nedoplňoval jsem je jinou kohortou ani novým replayem. [Rekonciliace, hashované zdroje a účetní metriky](results/execution.json).

## 8. Co bych teď skutečně zkoušel

**První priorita: samostatná ablace rozporu NI a QI při pasivním navyšování inventory.**

Hypotéza: snížit agresivitu pasivního vstupu v situaci, kdy počet a objem na touch ukazují opačně a zamýšlená strana souhlasí s objemem proti počtu. Zachovat redukční kotace, existující takes a lifecycle. Rozumná první konkrétní varianta je posun takové vstupní kotace o jeden tick, nikoliv úplné vypnutí obchodování. Je to návrh na nový pokus; tento report zatím jeho filly ani PnL nezměřil.

Před během zaregistrovat přesnou variantu a kritérium. Porovnat s jedním přesně identifikovaným HB5 baseline na identických pěti expanding foldech přes `experiment.py run`. Posuzovat párové PnL, nejhorší fold, pokuty, objem a markout vstupních maker fillů; samotné zmenšení objemu nebo vyšší R² nestačí. Udělat kontrolu bez zásahu do takes, aby bylo jasné, co změnu způsobilo. Nový výzkum po tomto rozboru už používá viděný train, nikoliv nezávislý holdout.

**Druhá priorita: zacházení s nestabilní midpoint referencí a kalibrací.** Oddělit skutečné obchodovatelné změny ceny od změn midpointu při řídké knize. Zvažovat robustní fitting jen jako samostatně registrovanou variantu proti existující receptuře; nevytvářet dodatečné „vyčištěné“ výsledky s vynechanými špatnými okamžiky.

**Třetí priorita: instrumentace fronty.** Měřit množství před námi, jeho úbytek cancel/trade a kvalitu fillu podle stáří. Zde je rychlá obnova fronty naměřená, ale konkrétní predikční přínos queue-age zatím změřený není.

Z těchto dat zatím neplyne důvod přidávat další velikost, agresivně urychlovat každé zavření inventory, plošně vypínat forecast nebo nasadit univerzální volatility cutoff. Není autorizovaná submission ani otevření validation/test.

## 9. Reprodukce, opravený pokus a omezení

Zdrojový kód a přesné příkazy jsou v [REPRODUCE.md](REPRODUCE.md). [DECISIONS.md](DECISIONS.md) zachovává i vadnou první metodiku: požadavek 60 sekund bez jediné jednostranné zprávy vyřadil většinu reprezentativních vzorků. První pokus je zachován jako odmítnutý, jeho čísla nejsou headline evidence.

Opravený vzorek uchovává **99,942 %** 20ms mřížky. Pro historické cenové features používá při chybějící straně poslední známý oboustranný midpoint; výskyt této fallback reference na sledovaných lacích je asi 0,058 %. Po obnovení knihy se započte celý pozorovaný skok. Aktuální a cílové label endpointy vyžadují reálné platné oboustranné quotes. Žádný label se nedoplňuje terminální cenou. Každý scored fold má přibližně 22,5 tisíce platných vzorků.

Ověření: sedm cílených testů, z toho 100 generovaných případů as-of indexování s duplicitami a posunem času; známé latency labely, cenzorování tailu, OFI příklady, syntetická FIFO parita, 5000 skutečných train řádků proti jednodušší referenci a guard s neparsovatelnými ekonomickými poli přesně na hranici reserve. Nad celým skutečným train prošla navíc nezávislá heap/FIFO rekonstrukce a objemová bilance. U předchozích strategií jde o ověření existujících receipts a skutečných ledgerů, nikoliv o nové backtesty.

Statistiky jsou průzkumné. Překrývající se horizonty vytvářejí závislá pozorování. Osm minutových clusterů na fold nestačí k silným asymptotickým závěrům; zobrazené 1,96×SE intervaly jsou orientační. Mnoho podmíněných rozborů zvyšuje riziko náhodného nálezu. Nové lineární diagnostiky nejsou novou submission strategií ani runner trading výsledkem. Všechna uvedená trading PnL pocházejí z identifikovaných starších runner účtů. Dokončená analýza tak opravňuje k užšímu dalšímu experimentu, nikoliv k tvrzení o vyšším private skóre.
