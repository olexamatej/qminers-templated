# Round 1: nový dataset a kvalita splitů

Výsledek: **120/40/40 minut ponechat.** Dělení je technicky správné a train nabízí dvě postupné 40min kontroly. Zatím nemáme důkaz, že rezervy zastupují všechny režimy nebo že poskytují dost nezávislých obchodních cyklů. Rezervy nebyly tímto přehledem ekonomicky otevřeny.

[HTML přehled](overview.html) · [měření](results-v2/summary.json) · [bloky](results-v2/blocks.csv) · [všechny signály](results-v2/signals.csv).

## Původ a rozsah

Public Round 1 dle týmového importu 68ec02f, Matyasův ~/Downloads/round1.csv. Dashboard download nezávisle neověřen. V aktuálním data/ je round1.csv.gz; starý starter ani náhradní sample zde nejsou souběžným relevantním vstupem. Celkem 4 411 336 eventů za 200 minut; ekonomická analýza pouze prvních 2,646,627 eventů, [8661,7200000000) µs. CSV SHA-256 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`. Jiný hash sám neprokazuje nepřekrývání se starší páskou; taková kontrola nebyla provedena.

Jde o spotřebitele společné D02 rekonstrukce, **žádný nový průchod raw ekonomickými daty**. Zdroj D02 `947f1fa`; jeho receipt zastavil čtení na Time tokenu první vyřazené řádky. Gzip může uvnitř bufferovat další bytes, ale ekonomická pole rezervy nejsou parserem zpracována. Původní import ověřil celosouborovou identitu; nyní kontrolujeme hashe odvozených train artefaktů. Podrobný D02 summary, source hashe a absolutní umístění jsou v summary.json. Staré výsledky o trendové sondě neplatí automaticky na tento hash.

## Skutečné kontroly a mikrostruktura

- 2,646,627 eventů: žádný pokles ani shodný timestamp; žádné opakované insert ID či nekladná/chybějící insert cena nebo objem. As-of source timestamps nejsou nikdy v budoucnosti.
- 225,286 market-market matchů souhlasí s nezávislou FIFO referencí; 3,646 kontrol plné a veřejné knihy. Konzervace po každém eventu, reziduál 0. Toto jsou kontroly D02; přehled znovu ověřil hashe, počty, součty a konzervaci odvozených dat.
- 1,352,227 insertů, 1,294,400 cancelů. G limitů 1,294,482, F IOC 57,745. V train nekříží žádný G insert; v simulátoru křížit smí.
- **171,516 cancelů (13.25 %) nemá v okamžiku cancelu živý zbytek.** Engine `_remove` vrací None: no-op. Mohou mířit na již vyplněné/odstraněné či neznámé ID. Bez maker lifecycle klasifikace nerozlišujeme důvod; není to samo o sobě vadná páska.
- 56,866 agresivních insertů má fill, 879 IOC nemá fill. Objem obchodů 8,101,163 lotů; jeden insert může mít více matchů. D02 neexportuje jednotlivé exekuční ceny, proto tento consumer netvrdí jejich rozdělení.
- Bilance: 102,472,958 vložených = 2 × 8,101,163 matched + 85,059,249 cancelovaných + 1,206,890 IOC discarded + 4,493 resting lotů. Faktor 2 je spotřeba obou vložených objednávek.
- Limit size medián 14, p99 931, maximum 93700 lotů; IOC medián 61, maximum 23224. Velké ordery nejsou automaticky identita účastníka ani trvalá likvidita.
- Věk pouze skutečně zrušených živých zbytků: medián 0.3025 s, p99 2.0306 s. Nejde o nepodmíněnou lifetime všech orderů. 79 terminálních orderů je pravostranně cenzorovaných.
- Intenzita 367.59 eventů/s, p99 428, maximum 473. Interarrival medián 1.794 ms, p99 13.748 ms. První sekundový bin je nepatrně kratší.

## Kniha, ceny a režimy uvnitř train

Přesný časově vážený spread **1.0699 ticku**, veřejná hloubka bid/ask 2876.0/2835.6 lotů. Dvoustranná kniha po 7199.039395 s z analyzovaných 7199.991339 s; na 100ms gridu chybí midpoint v 7 z 71,999 bodů. Spread na gridu 1–4 ticků, medián 1. Depth znamená kumulativní objem přes obsazené cenové hladiny v public 20tick okně, nikoli počet objednávek.

Midpoint na 100ms gridu 9997.5–10094.5. SD 1s změny **0.9270 ticku**, log return SD 0.9223 bp. Nulových 1s změn 42.32 %. Realized variation 6184.50 tick². Bez anualizace. Return lag1 ACF 0.0138; malé ACF neprokazuje nezávislost ani chybějící podmíněný signál.

| Train blok 40 min | Eventy | Mid konec − začátek [tick] | Spread 100ms | SD 1s [tick] | Inserty s fillem |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 882,730 | +34.0 | 1.0707 | 0.9625 | 18,843 |
| 2 | 882,318 | +41.0 | 1.0707 | 0.9120 | 18,891 |
| 3 | 881,579 | -24.0 | 1.0693 | 0.9038 | 19,132 |

Mid změny používají první a poslední platný grid bod uvnitř bloku; rozdíl na hranici mezi body není zahrnut a změny bloků se proto přesně nesčítají do celkové změny. SD v blocích vyřazuje 1s změny přes hranici. V `blocks.csv` jsou také všechny 10min podbloky. Intenzita/spread jsou podobné, směr ceny se mění a SD klesá z 0,9625 na 0,9038 (~6 %). Nelze z jedné cesty vyvozovat intraday sezónnost, nezávislé dny nebo úplný seznam režimů.

![Midpoint](mid.svg)
![Spread](spread.svg)
![Hloubka](depth5.svg)

## Explorativní signály, nikoli obchodní výnos

Předem stanovené signály: touch imbalance `(bid_qty−ask_qty)/(bid_qty+ask_qty)` a přesná kumulativní event OFI změna za poslední 1 s. Cíle změny midpointu za 0,1/1/5 s; signál i target as-of. První sekunda každého bloku warmup, target striktně před koncem stejného 40min bloku. OFI okno s vynechaným oboustranným přechodem je vyřazeno i při výpadku mezi body gridu (769 neplatných oken celkem včetně počátečního warmup). Missing se nemění na nulu. Žádný fit, žádná optimalizace, nulový predictor má podepsaný pohyb 0. Vše je train exploration; tři bloky se nestávají třemi unseen holdouty.

Imbalance, horizont 5 s:

| Blok | Aktivní překrývající se body | Průměr sign(I) × Δmid [tick] | Corr(I, Δmid) | Přibl. 95% interval pro rovnoměrný průměr minut |
| --- | ---: | ---: | ---: | --- |
| 1 | 23,927 | 0.1572 | 0.0882 | [0.0937, 0.2207] |
| 2 | 23,930 | 0.1978 | 0.1129 | [0.1548, 0.2411] |
| 3 | 23,930 | 0.1861 | 0.1140 | [0.1357, 0.2365] |

Všech 18 kombinací (2 signály × 3 horizonty × 3 bloky) je v signals.csv. Intervaly: 40 stejně vážených minutových průměrů na blok, SE=SD minut/√40 a normální násobek 1,96. Jde o diagnostiku; nepokrývají vícenásobné zkoušení, cross-minute závislost ani výběr signálu a nejsou potvrzením alpha. Průměr všech 100ms bodů se může mírně lišit od rovnoměrného průměru minut kvůli purge/missingness. Přibližně 24 tisíc překrývajících se 5s labels není 24 tisíc nezávislých sázek; v 40 min je nejvýše 480 nepřekrývajících se 5s oken, pořád potenciálně závislých.

Imbalance má v train opakovaně kladný efekt přibližně 0,16–0,20 ticku za 5s. Proti spreadu ~1,07 to **nedokazuje ziskovost takeru**. Ani rozdíl signed_move−spread není skutečné PnL. Hypotéza pro další práci: využít signál pro skew/filtrování kotací a měřit adverse selection. Konkrétní ziskovost závisí na FIFO fillech, latenci, inventory a výstupu. OFI v této bezfitové sign diagnostice na 5 s slábne napříč bloky; nepovýšit ho bez ablace.

## Hodnocení zamknutých splitů

1. **Technicky v pořádku:** [0,008661;7200) / [7200;9600) / [9600;11999,999026) s, bez překryvu. Doložené počty 2 646 627 / 882 283 / 882 426 vznikly dřívější Time-only kontrolou; rezervy nebyly tímto přehledem načteny. Rozdíly v event counts nevadí, čas je správná osa pro tyto cíle.
2. **Dobrý vývojový kompromis:** train 0–40 → 40–80 min; pak 0–80 → 80–120 min. Fit/scalery jen v minulosti. Bloky se již popisně prohlížely, proto jsou to vývojové walk-forward kontroly, nikoli čistý závěrečný test. Porovnávat stejné account/risk podmínky a reportovat každý blok zvlášť.
3. **Horizonty se vejdou:** purge 0,1/1/5 s je malý vůči 2400 s; u 5s label vyřadit t ≥7195 s a obdobně na vnitřních hranicích. Pokud label zahrnuje obě 5ms exekuční latence či delší holding, purge podle skutečného posledního použití budoucnosti, ne slepě 5 s. Kauzální feature může používat starší tržní prefix; fit a účetní stav se nepřenášejí svévolně.
4. **Síla důkazu omezená:** train nabízí 18 843/18 891/19 132 agresivních insertů s fillem za blok, ale to nejsou naše obchodní cykly. Četnost příležitostí je vysoká; vlastní fill rate, round trips a jejich závislosti zatím tento overview neměří. 40 min má jen 40 minutových bloků; miliony eventů nezachrání vzácnou strategii.
5. **Reprezentativnost rezerv neznámá:** podobný spread a intenzita uvnitř train neprokazují podobné budoucí režimy. Hranice neposouvat podle nynější ceny, PnL nebo volatility. Samotné `uninspected` není team-wide přístupový audit a jiný hash nevylučuje historický překryv.
6. **Chránit zbývající evidenci:** max 12 unikátních validation konfigurací týmově, před otevřením cohort/baseline/risk/pravidlo výběru zmrazit. Po výběru jeden frozen final kandidát přes centrální runner. Tento přehled nepouští validation/final ani submission. Snapshot stavu jiného vlákna není audit celého týmu.

## Priorita pro tým

1. D08/FIFO/pending-cancel inventář ověřit a měřit základního makeru proti no-trade ve všech třech train blocích. Quantity1 a deklarovaný pracovní cap; engine penalty-free ±100 a hard exposure 1000 nejsou vhodný implicitní pracovní budget.
2. Ablace základní maker → inventory skew → imbalance skew/filtr. Stejná quantity, cap, obnova kotací i cost režim. Logovat markout fillů po 0,1/1/5s, fill ratio, cancel-to-fill, dobu v pozici, terminal sweep, drawdown a penalty.
3. Robustnost na velké odvolatelné ordery: porovnat raw touch imbalance s předem omezeným příspěvkem jednotlivých orderů/hladin. Zatím hypotéza; konkrétní clipping práh nepřizpůsobovat validation.
4. OFI testovat jako přídavný filtr pouze v ablačním páru. Naivní taker spuštěný každým znaménkem je nízká priorita: průměrná odezva je pod nákladovým prahem. Silnější podmíněný ocas však tato analýza nevylučuje.
5. Do validation poslat malou zmrazenou různorodou kohortu až po train stabilitě a risk kontrolách. Při málo round trips přiznat neprůkaznost, ne spotřebovat test dalšími pokusy.

## Simulator a hranice obchodovatelnosti

Ověřeno proti `simulator/simulator.py`: `_process_market_event` (G zbytek restuje, F zaniká; Cancel je ID-based no-op při absenci), `_execute_taker` (FIFO, maker cena, agresivní buy má book_side ask), `run_backtest` (pending před market eventem, pak public callback, EOF drain), `_mark_out_value` (terminal sweep protilehlé market likvidity). CLI nastavuje 5 ms send/cancel/modify, public 20 ticků, fees 0 a inventory penalty. 5ms prodleva pokrývá v průměru 1,84 eventu; jde o nepodmíněnou intenzitu, ne skutečné měření aktivace objednávek. 100ms artefakt nestačí k měření efektu 5ms latence; tu musí pokrýt skutečný replay.

Vlastní trading PnL/fill/adverse-selection replay zde **nebyl proveden**. Výsledky jsou deskriptivní fakta a explorativní signály, nikoli doporučení hotové strategie. Private soutěžní skóre, team-wide exposure audit, nezávislý dashboard původ a repository permissions nebyly ověřeny.

## Reprodukce a skutečné ověření

`analyze.py --artifacts <D02 train-v1> --out <nová-cesta>` kontroluje identitu/interval a všechny hashe; raw CSV neotvírá a odmítá existující výstup. `build_overview.py --results <nová-cesta>/summary.json --out <výstup>` sestaví offline HTML a SVG. Prostředí Python 3.13.15, numpy 2.5.4, pandas 3.0.6; plné příkazy a skutečné exit statusy viz `verification.txt`. Zdroj analýzy SHA-256 `0d1c8c1f7f46fb3730e6eddb2067cb13498c53078de6b0141bb88eb4abd575bb`.

Přesné příkazy a obnova D02 artefaktů z uchovaného zdrojového commitu jsou v [REPRODUCE.cs.md](REPRODUCE.cs.md). Pro obnovenou D02 produkci použít její nový summary a nové artefakty společně; gzip container hash se může měnit s časem vytvoření. Výsledný ekonomický obsah a semantický grid digest musí odpovídat, nepřepisovat původní receipt. Vlastní skript nepotřebuje síť ani strategii a nevolá validation/final.

Původní results/ je zachovaný první explorativní výstup; results-v2/ je použitý v tomto reportu a navíc vyřazuje OFI okna s chybějícím přechodem a missing-side imbalance. První pokus v2 selhal na read-only numpy view v pandas3 ještě před výstupem; oprava použila funkční np.where a přidala cílenou kontrolu. Nepřepisujeme minulé výsledky.

Přehled splňuje lokální zobrazení; **Devshare publikace blokována**: `doctor --json` vrací ready_for_static=false, transport „Server returned no bounded RPC response“. Publikovaná URL/expiry/review URL proto neexistují. Nebyly sdíleny týmové soubory externě ani spuštěn soutěžní upload.
