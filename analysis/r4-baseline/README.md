# Rozborka jádra strategie · Round 4

Jádro vydělalo 1 061 985,72 na celém R4 TRAIN. Je to stejná strategies/baseline.py s jedinou změnou RIDE=False. Celá baseline s riderem vydělala 1 096 243,72. Tato analýza čte již uložené výsledky a filly; nespouští další replay ani refit. Všechny časové řezy popisují jeden pokračující účet, nikdy nové účty nebo datové splity.

Hlavní nález: jádro umí financovat agresivní směrové vstupy pasivními filly a vydělává následným držením správné expozice. Zisk není soustředěný do jediného crash eventu. Nejjasnější slabinou jsou kotace, které se vyplní během rušení; druhou je plná pozice na opačné straně náhlého skoku.

![PnL pochází z přesných uložených sekundových křivek. Mid je poslední známá callback kotace. Drawdown na této křivce je 11 988; hustší mark-to-mid stopa odhaluje 12 517.](overview.png)

PnL pochází z přesných uložených sekundových křivek. Mid je poslední známá callback kotace. Drawdown na této křivce je 11 988; hustší mark-to-mid stopa odhaluje 12 517.

## 1. Co přesně běželo a čemu říkáme PnL

| Veličina | Jádro | Celá baseline |
| --- | --- | --- |
| PnL | 1 061 985,72 | 1 096 243,72 |
| Objem [lot] | 872 506 | 873 136 |
| Vyplněné order ID | 7 191 | 7 193 |
| Fill segmenty v této analýze | 14 523 | Trace nedochována |
| Finální pozice | +100 | +100 |
| Penalizace | 695,28 | 695,28 |

Soubor má 2 398 520 událostí od 0,005934 do 5999,999361 s, tedy zhruba 100 minut. Jednotkou PnL je tick × lot; nepřevádíme ji na koruny nebo procentní výnos bez kapitálového základu. Fill v metrice simulátoru znamená distinct filled order ID, zatímco jeden takový order může mít mnoho protistran a fill segmentů.

Koeficienty modelů zůstaly původní. Strategie si průběžně aktualizuje order book, historii, volatilitu a kauzální kalibraci prahu pro takes. To je běžná práce stavové strategie; není to nový fit vah na R4. Samotný online kalibrační poměr se v zachráněné stopě nedochoval, proto jeho časový průběh neodhadujeme.

## 2. Účetní rozklad: spread téměř na nule, carry přes milion

| Část | PnL [tick × lot] |
| --- | --- |
| Pasivní/exekuční spread capture | 3 264.50 |
| Inventory carry | 1 059 516.50 |
| Finální likvidační mark proti poslednímu midu | −100,00 |
| Inventory penalty | −695,28 |
| Součet | 1 061 985,72 |

U každého fillu používáme market-only midpoint těsně před matching sweepem. Capture = sign × quantity × (mid − fill price). Přesný zbytek je zisk ze změny této referenční ceny při držené pozici. Identita cash + inventory × mid = capture + carry sedí; po finálním likvidačním marku a penalizaci sedí také přesné PnL. Čistý capture je jen 0,31 % výsledku. To neznamená, že pasivní obchodování není důležité: jeho +230 602,50 prakticky financuje −226 813,50 spread nákladu forecast takes.

Carry při long pozici činil 507 914.50, při short pozici 551 602.00. Obě strany tedy přispívají výrazně. Toto rozdělení je přesné: mezi dvěma filly je pozice konstantní a její příspěvek je inventory_after × změna midpoint reference do dalšího fillu.

## 3. Jak jádro rozhoduje

Základní lineární forecast kombinuje 25 příznaků: imbalance velikostí i počtů objednávek, druhou úroveň knihy, signed aggressive flow přes několik horizontů, recentní pohyby midu, spread, likviditu a dobu od posledního pohybu. K tomu se přičítá R3 residual signal. Zvláštní FV signal sleduje nové viditelné objednávky a jejich cenové offsety za 100 a 500 ms; filtruje velmi velké objednávky a některé párové inserce vzdálené 2 ms. Identifikace nových order ID i tento filtr jsou specifické součásti mechanismu.

V běžném režimu se férová cena posouvá podle imbalance a forecastu. Pasivní kotace mají při spreadu 1 tick edge 0,2 pro zvyšování absolutní pozice a 0,1 pro její snižování. Při forecastu proti straně přes 0,6 strategie tuto kotaci stáhne. Takes potřebují signál nad 0,85 upravený online kalibrací, spread přesně 1, alespoň 30 lotů na opačném touchi, 100 ms od poslední změny midu a 200 ms cooldown. Nakupují či prodávají směrem k limitu ±100, nejvýše 200 lotů najednou.

Volatilní režim se aktivuje z trailing 5s realizované volatility nad 1,5 ticku/√s. Stáhne pasivní kotace; VG_CAP=0 a VG_PULL_ALL=True. Pozice se tím automaticky nezavře. Forecast takes dál pracují s nižším prahem 0,5, cooldownem 50 ms, bez čekání od poslední změny a bez normální tail kalibrace. Zde se k take signálu přičítá FV signal. Momentum target VM_MODE=0 je vypnutý. V datech tomu odpovídá: všech 232 236 lotů vyplněných v režimu 1 patří do _take.

TAKE_OVERSUB=True při take ruší stejnostranné pasivní kotace a uvolní jejich kapacitu před potvrzením cancelu. FILL_GUARD po fillech ruší nadbytečné kotace; _unwind zavírá skutečný přesah nad ±100. Send i cancel trvají 5 ms, takže dočasné překročení pásma je reálnou součástí této exekuce.

## 4. Exekuce a markouty: kde je vidět edge

| Send site | Objem | Capture / lot | 5 ms | 100 ms | 1 s | 5 s | 30 s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| _side | 422 820 | 0.545 | 0.428 | 0.314 | 0.043 | 0.425 | 1.021 |
| _take | 449 163 | -0.505 | -0.415 | -0.112 | 1.165 | 1.940 | 1.581 |
| _unwind | 523 | -1.003 | -0.753 | -0.934 | -1.171 | 0.832 | -10.812 |

Tabulka ukazuje volume-weighted markout od skutečné fill ceny, takže zahrnuje zaplacený či získaný spread. Takes jsou po 5 ms na −0,415 ticku/lot, po 100 ms na −0,112 a po 1 s na +1,165. Cena se po takových fillech dostatečně často pohne jejich směrem. Pasivní filly začínají na +0,545 capture/lot, ale po 1 s zbyde jen +0,043: velkou část spreadu odnesou následné nepříznivé pohyby. Pasivní a agresivní větev se doplňují; z těchto skupin samotných nelze určit PnL po vypnutí kterékoli z nich.

| Send site | Odeslané ordery | Alespoň jeden fill | Podíl fillovaných orderů | Vyplněno z požadovaného objemu |
| --- | --- | --- | --- | --- |
| _side | 26 848 | 3 979 | 14.8 % | 11.5 % |
| _take | 3 236 | 3 199 | 98.9 % | 84.3 % |
| _unwind | 13 | 13 | 100.0 % | 100.0 % |

Pasivní větev odešle 26 848 orderů, ale alespoň jeden fill získá jen 14,8 %. Takes získají fill v 98,9 % a vyplní 84,3 % požadovaných lotů. _side má i 149 taker lotů: LIMIT objednávka může být po 5ms transit marketable. Maker/taker tedy není totéž jako send site. Medián stáří fill segmentu je 5 ms, p99 1 631,85 ms; medián táhnou IOC filly.

![Markout = sign × (budoucí pozorovaný mid − fill price), vážený loty; nejde o realizované PnL. Horizonty za koncem stopy jsou vyloučeny. Panely používají dvě různé skupiny fillů; unwind má jen 523 lotů.](execution.png)

Markout = sign × (budoucí pozorovaný mid − fill price), vážený loty; nejde o realizované PnL. Horizonty za koncem stopy jsou vyloučeny. Panely používají dvě různé skupiny fillů; unwind má jen 523 lotů.

## 5. Signál, režim a nejtoxičtější fill skupina

| Stav při fillu | Objem | 1s markout / lot | 5s markout / lot |
| --- | --- | --- | --- |
| Běžný režim | 640 270 | +0,214 | +0,542 |
| Volatilní režim | 232 236 | +1,738 | +3,036 |
| Bez čekajícího cancelu | 866 555 | +0,664 | +1,268 |
| Během 5ms cancel transit | 5 951 | −5,815 | −7,989 |

Cancel race tvoří 99 segmentů / 95 různých orderů / 5 951 lotů, jen 0,682 % objemu. Většinou jsou to maker filly, ale 149 lotů v této skupině bylo taker. Mají vysoký vstupní capture +0,598, přesto velmi špatný budoucí markout. Součet 1s markoutů této skupiny je přibližně −34,6 tisíce, jde však o překrývající se hypotetické držení jednotlivých lotů, nikoli o přesně vymazatelnou PnL ztrátu. Vypnutí všech takových fillů by změnilo pozici a další rozhodování.

Fill skupiny podle signed send signálu také dávají smysl: signál pod −0,5 má 1s markout −1,229; signál 1 až 2 má +1,119 a nad 2 má +3,732. Nejde o čistou kalibrační křivku: skupiny míchají pasivní a agresivní ordery a zahrnují jen vyplněné případy. Pro běžný take bereme pred bez FV, pro volatilní take a pasivní kotace pred+FV, podle skutečné logiky strategie. Číselné detaily všech skupin jsou v summary.json.

Markout používá poslední známý callback mid v požadovaném budoucím čase. Stopa zachycuje každou pozorovanou změnu midu a přibližně 100ms heartbeat; nejde o přesné kotace uvnitř matching sweepu. Například u 1s horizontu je medián stáří použité kotace 45 ms a p99 102 ms. Vyřazujeme horizonty za koncem stopy. Neuvádíme p-hodnoty ani nezaměňujeme 14 523 závislých fill segmentů za nezávislé pokusy.

## 6. Pozice, drawdown a penalizace

| Veličina | Výsledek |
| --- | --- |
| Čas long | 2 970,820 s (49,51 %) |
| Čas short | 3 024,857 s (50,41 %) |
| Čas flat | 4,316 s (0,072 %) |
| Čas přesně na |100| | 4 662,987 s (77,72 %) |
| Průměrná signed pozice | −0,898 lotu |
| Průměrná absolutní pozice | 88,698 lotu |
| Maximum |pozice| | 300 lotů |
| Čas mimo ±100 | 69,528 ms |
| Penalizace při 10 000/s | 695,28 |

Jádro tedy nese riziko téměř nepřetržitě a většinu času sedí u limitu. Není to strategie s malou průměrnou expozicí jen proto, že průměr signed inventory je blízko nule. Long a short se v čase vyruší, ale během špatného skoku může být plně na opačné straně. Celkem 13 unwind orderů uzavřelo 523 lotů přesahu; vypočtený čas v breach přesně reprodukuje penalizaci.

Největší drawdown na přesné sekundové PnL křivce je 11 988 od 2935,006 do 2944,006 s; recovery v 2978,006 s. Hustší callback mark-to-mid equity ukazuje 12 517 mezi 2940,631 a 2943,967 s, recovery 2978,973 s. Jsou to dvě různá rozlišení a dvě různé oceňovací reference, proto je nelze zaměňovat. Baseline s riderem má na sekundové křivce drawdown 12 279: vyšší konečné PnL samo o sobě nezaručilo menší maximální propad.

## 7. Zisk v čase: není to jeden jackpot

97 ze 100 minut je kladných. Medián minuty je +6 835; nejlepší pevná minuta +49 103 (4,62 % konečného zisku), nejlepších pět 16,28 %, deset 29,31 %. Kladné minuty dohromady +1 073 366,72, záporné −11 381. Minutová hranice začíná prvním eventem v 0,005934 s, poslední minuta končí přesným koncem souboru; celý součet se přesně rovná výsledku účtu.

| Horizont | Nejlepší souvislé okno [s] | PnL | Nejhorší souvislé okno [s] | PnL |
| --- | --- | --- | --- | --- |
| 1 s | 170.006–171.006 | 14 024 | 1394.006–1395.006 | -10 630 |
| 5 s | 167.006–172.006 | 14 476 | 2939.006–2944.006 | -11 717 |
| 30 s | 5218.006–5248.006 | 32 168 | 2914.006–2944.006 | -10 696 |
| 60 s | 5200.006–5260.006 | 51 623 | 2884.006–2944.006 | -9 947 |
| 300 s | 1769.006–2069.006 | 123 634 | 2644.006–2944.006 | 4 650 |

I nejhorší celé 300s okno zůstalo kladné (+4 650). To je popis této jedné trajektorie, nikoli statistická garance. Žebříček používá přesně dlouhá okna na sekundové křivce; nepravidelný poslední vzorek se do žebříčku nezařazuje. Vybraná okna uvnitř stejného žebříčku se nepřekrývají, ale různě dlouhé žebříčky porovnávat součtem nelze.

## 8. Skoky: dobré trefy i rány do plné pozice

Skok zde znamená jedinou změnu veřejně pozorovaného market midu alespoň o 5 ticků. Takových kroků je 110, při prahu 10 ticků 49 a při 20 ticků 30. Kroky vzdálené nejvýše 250 ms slučujeme do 64 shluků. V 52 z 64 byla pozice před prvním krokem ve směru čistého posunu shluku. Shluk není automaticky organizátorem označená změna skryté fair value; tu tato analýza nezná.

Aproximace carry na samotných velkých callback krocích dává +99 225 u příznivě orientovaných shluků a −39 523,50 u ostatních, čistě +59 701,50. Celá aproximace ze všech callback změn dává +1 101 440; z toho pohyby menší než 5 ticků +1 041 738,50 (94,58 %). Přesný účetní carry je +1 059 516,50, tedy o 41 923,50 nižší. Callback aproximace nezachytí správně všechny intra-sweep změny a pořadí fillů ve stejném timestampu. Závěr je proto strukturální: velké viditelné skoky nejsou jediným ani dominantním zdrojem tohoto milionu. Přesnou část PnL bez skoků tato tabulka neměří.

![Vlevo je aproximace pozice před timestampem × změna callback midu, nikoli přesný účetní rozklad. Celkem 1 101 440 versus přesný carry 1 059 516,50; rozdíl vzniká zejména intra-sweep a same-timestamp pořadím. Vpravo zelená znamená souhlas směru pozice a čistého posunu.](jumps-carry.png)

Vlevo je aproximace pozice před timestampem × změna callback midu, nikoli přesný účetní rozklad. Celkem 1 101 440 versus přesný carry 1 059 516,50; rozdíl vzniká zejména intra-sweep a same-timestamp pořadím. Vpravo zelená znamená souhlas směru pozice a čistého posunu.

| Čas [s] | Posun shluku | Pozice před | Přibl. carry velkých kroků | Δ equity ±1s |
| --- | --- | --- | --- | --- |
| 170.418 | -136.5 | -100 | 13 650 | 14 046 |
| 1740.487 | +129.5 | +100 | 12 950 | 13 700 |
| 1394.151 | +107.5 | -100 | -10 750 | -10 730 |
| 2942.734 | -90.5 | +97 | -8 778 | -10 867 |
| 3387.615 | -63.5 | +100 | -6 350 | -6 702 |
| 4714.364 | -62.5 | +52 | -3 250 | -2 926 |
| 5245.987 | +100.0 | +100 | 10 000 | 11 674 |

170,418 s: pozice −100 před poklesem midu z 9 933,5 o 136,5 ticku. Velké kroky přibližně +13 650, equity v ±1s +14 046. První blízký buy take přichází až +123,590 ms po začátku skoku. Podstatnou část pohybu účet zachytí už drženou short pozicí.

1740,487 s: +100 před růstem o 129,5 ticku. Přibližně +12 950 z velkých kroků a +13 700 v ±1s. V intervalu ±150 ms nebyl žádný fill. Tohle je čistý příklad zásadního momentu, kde výsledek určuje předchozí inventory, nikoli extrémně rychlé nové obchodování.

1394,151 s: jádro je −100 před růstem o 107,5 ticku, přibližná rána −10 750. Až +55,548 ms po začátku nakoupí 200 lotů a dostane se na +100; raw forecast při odeslání 2,881 a FV 1,266. Reaguje tedy směrově správně až po skoku, ale úvodní ztrátu tím nevrátí. Tento moment je zároveň největší přínos rideru v celé baseline.

2942,734 s: jádro je +97 před poklesem o 90,5 ticku. Přibližně −8 778,50 jen z velkých kroků, equity v ±1s −10 867. Po 100 ms je stále +97. Tato situace leží uvnitř největšího drawdownu a ukazuje, že stažení pasivních kotací není totéž jako rychlé zavření držené expozice.

3387,615 s: +100 před poklesem o 63,5 ticku. Těsně před skokem se navíc vyplní 4 a 30 buy lotů během čekajícího cancelu (−7,456 a −4,186 ms). Až +97,544 ms přijde sell take 200 lotů; raw forecast −1,125 a FV −2,617. V ±1s equity −6 702. Zde je konkrétně vidět kombinace opožděného zrušení a pozdějšího obrácení pozice.

4714,364 s: +52 před poklesem o 62,5 ticku. Po +15,418 ms přijde sell take 98 lotů: raw forecast je ještě +0,166, ale FV −2,706, takže kombinace už správně ukazuje dolů. Po +67,484 ms dalších 4 loty; inventory za 100 ms −50. Je to názorný případ, kde FV mění znaménko rozhodnutí proti samotnému raw forecastu. Equity v ±1s přesto −2 926 kvůli původní long expozici.

5245,987 s: +100 před růstem o 100 ticků. Velké kroky přibližně +10 000, equity v ±1s +11 674; v ±150 ms bez fillu. Spolu s okolním růstem jde o jádro nejlepšího 30s i 60s okna celého souboru. Detailní panely ukazují i pozdější otočky, ne pouze samotnou úspěšnou hranu skoku.

![Detail událostí 1: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.](events-1.png)

Detail událostí 1: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.

![Detail událostí 2: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.](events-2.png)

Detail událostí 2: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.

![Detail událostí 3: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.](events-3.png)

Detail událostí 3: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.

![Detail událostí 4: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.](events-4.png)

Detail událostí 4: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.

## 9. Co přidává rider a dvě již dokončená vypnutí komponent

Rider v celé baseline přidává +34 258, tj. +3,226 % proti jádru, za +630 lotů a +2 filled order ID. Z PnL křivek vycházejí hlavní 30s přírůstky +21 636 v 1365–1395 s, +7 104 v 2142–2172 s a +5 446 v 4982–5012 s. Dohromady +34 186, tedy 99,79 % finálního přírůstku. Tato tři okna se nepřekrývají. Neznamená to, že rider má přesně tři filly; každá změna jeho rozhodnutí může ovlivnit i pozdější expozici.

Mechanismus rideru: za posledních 100 ms požaduje dřívější spread alespoň 3, tichý tape nejvýše 20 callbacků a jednostranné zavření spreadu na 1 tick pohybem alespoň 2 ticků. Ruší kotace, pošle IOC směrem k ±100 s povoleným slipem 2 a krátce převezme řízení. Potvrzení je pohyb o dalších 6 ticků, timeout 150 ms, cooldown 300 ms. RIDE_HOLD_US=0: po předání řízení běžnému jádru neprovádí automatické zavření standardní pozice ±100. Zvlášť narovnává pouze přesah nad limit. Detailní rider fill log není uložený, proto zde porovnáváme pouze přesné výsledné křivky.

![Srovnání přesných uložených sekundových PnL křivek. Okna 1365–1395, 2142–2172 a 4982–5012 s vysvětlují 34 186 z 34 258 přírůstku. Průběh fillů rideru není k dispozici; detail panelu má sekundové rozlišení.](rider.png)

Srovnání přesných uložených sekundových PnL křivek. Okna 1365–1395, 2142–2172 a 4982–5012 s vysvětlují 34 186 z 34 258 přírůstku. Průběh fillů rideru není k dispozici; detail panelu má sekundové rozlišení.

| Uložená varianta | PnL | Rozdíl proti jádru | Objem |
| --- | --- | --- | --- |
| Jádro | 1 061 985,72 | 0 | 872 506 |
| Bez FV | 939 625,88 | −122 359,84 | 998 496 |
| Bez R3 residual | 1 021 104,66 | −40 881,06 | 858 086 |
| Celá baseline s riderem | 1 096 243,72 | +34 258,00 | 873 136 |

Obě varianty bez komponent již doběhly před zastavením dalších replayů a mají uložené receipts; zde se pouze čtou. Bez FV se zobchodovalo o 125 990 lotů více a vydělalo o 122 359,84 méně. To je přímý protipříklad představě, že více vlastního volume automaticky vysvětluje vyšší PnL. Bez residualu se objem i PnL snížily. Tyto efekty jsou marginální změny celé trajektorie, ne účetně oddělitelné zisky komponent; nelze je sečíst. Další vypínání komponent se nedokončilo a žádná jeho čísla neuvádíme.

## 10. Je to dobrá strategie, nebo jen dobrý trh?

Na této tape jsou konkrétní známky využitelného rozhodování: kladný 1s markout takes po spreadu, významný carry na long i short straně, téměř neutrální časová signed expozice a široce rozložený zisk. Dříve uložená kontrola držet −100 celý soubor má jen +44 241 a držet +100 −44 700; hlavní výsledek tedy není prosté svezení na celkovém poklesu trhu.

Trh ale příležitosti poskytuje: minutové PnL koreluje s absolutním 1s pohybem midu 0,906, počtem market trades 0,741 a market volume 0,701. S vlastním obchodovaným objemem naopak −0,647. To jsou Pearson korelace 100 minut této jediné tape, nikoli kauzální důkaz. Pro tento účet je spíš důležitá velikost a směr chytaných pohybů než samotný turnover. Market grid pokrývá 1–5999 s a 7 705 309 lotů; neobsahuje přesný závěrečný zlomek sekundy, takže z něj neděláme přesné full-file participation ratio.

Výsledek / vlastní objem je 1,217 ticku na lot. Při čistě mechanickém přidání poplatku 1 tick za každý již provedený lot by ze stejné neměnné trajektorie zbylo 189 479,72; účetní break-even takového konstantního poplatku je 1,217 ticku/lot. Simulátor poplatky nemá. Toto není nový fee backtest ani odhad dopadu většího sizingu: tape na naše objednávky nereaguje a kapacita při větším objemu změřená není.

Nejpřesnější závěr: tady vydělává funkční kombinace výběru směru, exekuce a příznivého cenového pohybu. Tato analýza neoddělí přenositelnost do jiného generátoru trhu nebo skutečného trhu; všechny R4 řádky jsou TRAIN. Není důvod zpochybňovat známou baseline, ale není ani podklad nazývat tento jediný výsledek garancí univerzálního edge.

## 11. Co bych zkoumal dál podle tohoto rozboru

První kandidát je životní cyklus cancel/replace: přesně změřit, zda lze méně doplňovat právě rušené pasivní kotace před nepříznivým pohybem a zachovat jejich běžný spread capture. Druhý je chování držené inventory při přechodu do volatility: oddělit užitečné držení trendu od dlouhého setrvání proti náhlému skoku, zejména kolem 2942,734 s. Třetí je filtr nepříznivě orientovaných pasivních fillů; signed send signal pod −0,5 je na tomto záznamu toxický. To jsou hypotézy pro příští změny, nikoli úpravy strategie provedené touto analýzou.

Naopak bych nezačínal plošným zvyšováním volume ani vypnutím všech pasivních kotací: první nemá podporu ve zdejších datech, druhé by odstranilo větev financující agresivní vstupy. Ani zisk po vypnutí pasivní větve nebo takes neznáme; žádnou takovou nedokončenou variantu jsme do výsledků nedopočítali.

## 12. Evidence, reprodukce a meze zachráněných dat

Pro nástroj rozboru platí: žádný import simulátoru, žádný subprocess, žádný capture režim, žádné nové přehrávání. Základní výpočty jsou v tools/r4_autopsy.py, tento report a grafy vytváří tools/r4_report.py. Výstupy summary.json, curve.csv, minutes.csv, jumps.csv a position-episodes.csv uchovávají podklady k tabulkám; no-fv.json a no-residual.json kopírují již uložené receipts. Pro každou figuru jsou SVG, PDF a PNG.

Surové pozorovací tabulky zůstávají lokálně v git-ignored logs/autopsy. Zdroj renderu je součástí větve; jeho spuštění vyžaduje tato uložená pozorování a matplotlib 3.11.2. Samotné publikované odvozené CSV, tabulky a grafy lze prohlížet bez Pythonu. Surové simulátorové logy se necommitují.

Pozorovací core replay před přerušením exportu již dokončil celou tape a prošel shodou s uloženým výsledkem. Přežily kompletní fill a order tabulky a přesná 6001bodová PnL křivka, byte-value shodná s původní core křivkou. Z nedokončeného ZIP exportu se zachránily pouze celé vektory t, mid, bid, ask, inv, cash a penalty, každý 89 957 bodů přes celý průběh. Signálové a režimové časové vektory se nedochovaly. Poslední callback bod je 50,619 ms před finálním market eventem; přesné konečné PnL proto bereme z dokončeného výsledku, ne extrapolací stopy.

Kontroly tohoto offline průchodu: cash z fillů 107 281, signed objem +100, celkový objem 872 506, 7 191 unique filled order ID; návaznost inventory každého fillu; minimální send→fill 5 ms; čas mimo pásmo × 10 000/s přesně 695,28; účetní rozklad přesně 1 061 985,72; součet minut přesně totéž. Šest cílených unit testů navíc pokrývá účetní identitu na známém příkladu i 5 000 deterministicky generovaných operacích, chybějící referenci, as-of prefix a same-time hranice, drawdown a vyřazení nepravidelného konce z fixed-duration žebříčku. Tyto testy ověřují analytické výpočty, nikoli znovu strategii.

Skoková ±okna se mohou překrývat a nesčítají se. Position episodes jsou úseky stejného znaménka pozice se změnou mark-to-mid equity, nikoli FIFO roundtrip trades; hranice vycházejí z callback stopy. Fill-conditioned signálová analýza neříká nic o nevyplněných market případech. Žádný uložený pnl_se nepoužíváme jako počet nezávislých opakování nebo důkaz významnosti.

Strategie SHA256: 9a02addf106f326a2a93847ad778714fa33e34aece0450bbef4ce80b76a0233f. CSV SHA256: 61c0b6d149e5e50806f1b09ba17fa69ac3e5d8d2cf884d6f11ce17b833af8a56. Branch clean/round4, výchozí HEAD 7bfef07f40fd0f5c66de31e735441cbd7ed52c57. Analýza: Dominik Huml / gpt-6.1-sol / high; 2026-11-08. Hash prokazuje identitu vstupu, nikoli sám správnost jeho významu.

- [Forecast příznaky](https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/strategies/baseline.py#L491)
- [Rozhodovací pipeline a režim](https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/strategies/baseline.py#L579)
- [Kalibrace take threshold](https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/strategies/baseline.py#L1021)
- [Take a pasivní exekuce](https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/strategies/baseline.py#L1061)
- [Rider](https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/strategies/baseline.py#L1176)
- [Fill guard a unwind](https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/strategies/baseline.py#L1251)
- [Pravidla ocenění a penalty](https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/README.md#competition-at-a-glance)
- [Původní celá baseline receipt](https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/results/baseline-round4.json)

## Všechny nalezené jump shluky

Celý seznam 64 shluků je i v jumps.csv. Δ equity v ±1s zahrnuje obchodování v okolí události a není izolovaným ziskem samotného skoku. Čas se počítá od počátku souboru; žádný reset účtu.

| t [s] | Posun | Pozice před | Velké kroky | Přibl. carry | Δ equity ±1s |
| --- | --- | --- | --- | --- | --- |
| 72.883949 | +9.5 | +100 | 1 | 950 | 2 550 |
| 170.418188 | -136.5 | -100 | 2 | 13 650 | 14 046 |
| 294.578065 | -9.0 | -100 | 1 | 900 | 2 950 |
| 316.330518 | +5.0 | +100 | 1 | 500 | 1 948 |
| 464.992970 | -19.0 | +43 | 2 | -817 | -386 |
| 664.363034 | -92.0 | -90 | 2 | 8 280 | 8 960 |
| 664.657966 | +11.0 | +100 | 5 | 850 | 10 001 |
| 814.595863 | -44.5 | -77 | 2 | 3 426 | 3 390 |
| 1010.116959 | +41.0 | -100 | 2 | -4 100 | -4 300 |
| 1044.378695 | -6.0 | -100 | 1 | 600 | 900 |
| 1276.748683 | -14.0 | -100 | 2 | 1 400 | 2 850 |
| 1288.698018 | +11.0 | +100 | 2 | 1 150 | 3 000 |
| 1318.423417 | -10.0 | -100 | 2 | 1 000 | 2 800 |
| 1326.180058 | +5.5 | +100 | 1 | 550 | 3 400 |
| 1394.150502 | +107.5 | -100 | 2 | -10 750 | -10 730 |
| 1460.185236 | +5.0 | +100 | 1 | 500 | 1 350 |
| 1543.846222 | -42.5 | -100 | 1 | 4 250 | 5 651 |
| 1576.512062 | +5.0 | +100 | 1 | 500 | 1 800 |
| 1740.487478 | +129.5 | +100 | 2 | 12 950 | 13 700 |
| 1782.203560 | -8.0 | -100 | 1 | 800 | 2 550 |
| 1830.532000 | -8.0 | -100 | 1 | 800 | 2 700 |
| 1867.046421 | +8.0 | +100 | 1 | 800 | 1 600 |
| 1919.019537 | -10.0 | -100 | 2 | 1 000 | 1 747 |
| 2170.921314 | +74.0 | +4 | 2 | 296 | 650 |
| 2211.606079 | +7.0 | +100 | 1 | 700 | 2 050 |
| 2358.187486 | -13.5 | +100 | 2 | -1 400 | -843 |
| 2358.707917 | +2.0 | +44 | 4 | 66 | -904 |
| 2540.821942 | +30.0 | +100 | 2 | 3 000 | 3 864 |
| 2689.456243 | +21.0 | +100 | 2 | 2 100 | 2 300 |
| 2942.734361 | -90.5 | +97 | 2 | -8 778 | -10 867 |
| 2944.113806 | -5.5 | +100 | 5 | -600 | -508 |
| 2986.998620 | +6.0 | +100 | 1 | 600 | 2 450 |
| 3146.119163 | +22.0 | +16 | 10 | 318 | 163 |
| 3206.214927 | -6.5 | -100 | 1 | 650 | 550 |
| 3217.583582 | +5.0 | +100 | 1 | 500 | 1 850 |
| 3387.615361 | -63.5 | +100 | 1 | -6 350 | -6 702 |
| 3440.545830 | +8.5 | +100 | 1 | 850 | 2 200 |
| 3568.453460 | -29.5 | -100 | 1 | 2 950 | 4 700 |
| 3579.629546 | +15.5 | +100 | 2 | 1 550 | 4 300 |
| 3677.017886 | +7.0 | +100 | 1 | 700 | 1 650 |
| 3727.795857 | -8.5 | -100 | 1 | 850 | 2 350 |
| 3836.205625 | +16.5 | +100 | 2 | 1 650 | 2 992 |
| 3905.304848 | +10.0 | -29 | 1 | -290 | -543 |
| 4079.857029 | +7.0 | +100 | 1 | 700 | 3 342 |
| 4100.641202 | -5.0 | -100 | 1 | 500 | 2 900 |
| 4262.692090 | -17.0 | -52 | 2 | 884 | 1 334 |
| 4337.653268 | -7.0 | -100 | 1 | 700 | 1 450 |
| 4470.641627 | +15.5 | +100 | 2 | 1 550 | 1 956 |
| 4471.213468 | -0.5 | -9 | 2 | 4 | 1 989 |
| 4714.363897 | -62.5 | +52 | 1 | -3 250 | -2 926 |
| 5011.237234 | +36.0 | -58 | 2 | -2 088 | -2 027 |
| 5060.618688 | +5.0 | +100 | 1 | 500 | 4 300 |
| 5070.696937 | +13.0 | +100 | 1 | 1 300 | 2 300 |
| 5243.768863 | +5.0 | +100 | 1 | 500 | 1 100 |
| 5245.986728 | +100.0 | +100 | 2 | 10 000 | 11 674 |
| 5440.695224 | +7.0 | +100 | 1 | 700 | 2 436 |
| 5594.007928 | -9.0 | -100 | 1 | 900 | 1 650 |
| 5632.943294 | +57.0 | +100 | 2 | 5 700 | 6 350 |
| 5633.209731 | -1.0 | -100 | 2 | 100 | 6 300 |
| 5801.825192 | +18.5 | +100 | 1 | 1 850 | 2 071 |
| 5956.425482 | +7.0 | -100 | 1 | -700 | -1 276 |
| 5957.496865 | +8.0 | +100 | 1 | 800 | 650 |
| 5989.928484 | +9.0 | +100 | 1 | 900 | 1 415 |
| 5993.846865 | +7.0 | -100 | 2 | -400 | 200 |
