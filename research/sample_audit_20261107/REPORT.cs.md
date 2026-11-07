# Audit dostupných dat — 7. listopadu 2026

[Interaktivní HTML přehled](overview.html) · jednodušší shrnutí, grafy a přepínače latence/nákladů.

**V projektu je pouze syntetický starter. Jeho záměrný post-trade trend lze využít i v pozdějších časových blocích, ale nic zde nedokládá přenos na playground, round nebo soukromá skórovací data.** Největší praktický přínos auditu je ověřená interpretace eventů a odhalení časového zkreslení při rekonstrukci knihy.

## Doporučení pro tým, v pořadí priority

1. **Před výběrem soutěžní strategie získat příslušná oficiální data povoleným týmovým postupem.** Tento audit nic nestahoval. Zopakovat inventuru, porovnání s enginem a chronologické vyhodnocení; původ nového souboru výslovně zapsat. Výsledky sample nepoužívat jako odhad soutěžního PnL ani jako důvod pro větší pozici.
2. **Opravit případnou analýzu, která předpokládá úplný LOB po každém řádku, nebo vzorkuje přesně v celých sekundách.** Rozlišovat eventové a časové váhy; chybějící stranu označit jako neznámou. Nevyplňovat ji budoucí kotací. V trading callbacku ověřovat dostupnost potřebné strany a počítat se změnou během latence.
3. **Použít směr posledních obchodů a krátké momentum jako malé kauzální baseline.** V nových datech nejprve udělat event study a ekonomickou kontrolu při skutečné latenci a oboustranné exekuci. Zde nejsilnější je explicitně vložený trend po obchodu; není důvod trénovat velký model.
4. **Queue imbalance zatím neupřednostňovat; „partial OFI“ nepovažovat za plné OFI.** V tomto souboru partial OFI zachycuje pouze 604 přechodů s oběma stranami před i po eventu, tedy právě agresivní obchody. U lepšího skóre jde o jiný, řídce aktivní výběr pozorování, nikoli o důkaz lepšího obecného OFI modelu.
5. **Před nasazením ověřit fill ledger, rušení, kapacitu pending objednávek a terminální riziko.** Zdejší obchodní sonda má nejvýše jeden lot, IOC a nulovou konečnou pozici. Neověřuje pasivní fill rate, hloubku skutečného trhu ani konkurenci ve frontě. Zachovat výsledky neúspěšných pokusů a hlídat 30minutovou commit cadence.

## Původ a rozsah evidence

Read-only preflight: skutečný root `/home/dev/projects/personal/qminers-templated`, větev `main`, HEAD `07e6c7f458671379d1f88833db00646ae8cfa598`. Na začátku byla změněna pouze `AGENTS.md`; tato cizí změna zůstala zachována. Lokální `origin/main` ukazoval o tři commity dál, tato úloha neprovedla fetch, checkout ani přepis historie. Během auditu jiná souběžná úloha posunula sdílený checkout přes nové upstream commity na `2a384dd9262ebb0f6d724320756a4adbfdfc090e`, upravila README/AGENTS a přidala `CORE_KNOWLEDGE.md`. Opakovaný preflight a diff potvrdily nezměněné `simulator.py`, modely, strategy API, CLI i dataset. Nové instrukce a [CORE_KNOWLEDGE.md](../../CORE_KNOWLEDGE.md) byly přečteny; manifest a reprodukce obnoveny. Nový cizí adresář `research/evaluation_protocol_20261107/` zůstal mimo tento commit. Původní změnu AGENTS mezitím commitovala druhá úloha, nikoli tento audit. Audit platí pro zdejší zdrojové soubory, jejichž hashe jsou v [manifestu](results/manifest.json), nikoli pro neověřenou vzdálenou verzi.

Rekurzivní inventura **skutečného `data/`, včetně Git-ignored souborů**, našla:

| Soubor | Bajtů | Původ |
| --- | ---: | --- |
| `data/.gitkeep` | 0 | placeholder |
| `data/sample.csv.gz` | 388 653 | syntetický starter, verzovaný od `d13139d` |

SHA-256 komprimovaného sample: `c5f3538ca9c02362c5d1c4f4724230514df7f9850c3b6b6aaa661aef89e9b5f6`.
SHA-256 rozbaleného CSV: `33dd6764c54000244f1a2e0691e6efbac226684554843147f622e0431b35e8dc`.
Skript porovnal obsah gzip také s `git show d13139d:data/sample.csv.gz`: shoda bajt po bajtu. [README](../../README.md) výslovně popisuje syntetickou hodinu, jednu objednávku na každé straně a záměrný trend po agresivním obchodu; upozorňuje, že round data vypadají jinak. Generátor sample zde není dostupný, jeho seed a parametry proto nezjišťujeme. Nejde o stažená playground ani round data. Žádná další taková data nejsou ve zkoumaném `data/`; ostatní týmové checkouty nebyly použity jako datový zdroj.

Knowledge base byla čtena lokálně od [indexu](../../../my-quant/wiki/index.md) a [overview](../../../my-quant/wiki/overview.md), dále [aktuální HIGH PRIORITY](../../../my-quant/wiki/sources/arena-dashboard-info-2026.md), [actual-edge](../../../my-quant/wiki/analyses/actual-edge.md), [technické podmínky](../../../my-quant/wiki/analyses/arena-technical-rules.md), [výběr dat](../../../my-quant/wiki/analyses/data-and-simulator-selection.md), [realistický backtest](../../../my-quant/wiki/concepts/realistic-backtesting.md), [OFI](../../../my-quant/wiki/concepts/order-flow-imbalance.md) a [queue imbalance](../../../my-quant/wiki/concepts/queue-imbalance.md). Nejde o GitHub Wiki službu. Dashboard source je uživatelem dodaný oficiální text, nikoli nové ověření přihlášené stránky.

**Rozdíl vůči starším částem wiki:** některé historické odstavce označují matching, fees a API za neznámé. Zdejší starter již tyto věci specifikuje a níže jsou ověřeny proti kódu. To nepotvrzuje identitu vzdáleného soutěžního runtime. Soukromí týmového repozitáře a Read přístup `antoninkriz` nebyly tímto lokálním auditem ověřeny.

## Co skutečně znamená event

Autoritou jsou [parser, matching a replay loop](../../simulator/simulator.py), [modely](../../simulator/models.py) a [CLI konfigurace](../../simulator/main.py).

| Oblast | Ověřená lokální sémantika |
| --- | --- |
| Čas | `Time` v sekundách → `int(round(float(Time) * 1e6))`; zachované pořadí řádků, žádné třídění ani slučování |
| Insert | `Side=B` buy, `A` sell, kladná celočíselná cena v tickách a objem v lotech |
| Lifespan | `G` limit; nejprve může křížit, zbytek odpočívá. `F` IOC; zbytek se zahodí. `Insert` není automaticky přidání likvidity |
| Cancel | odstraní aktuální zbytek podle `OrderId`; další pole nejsou potřeba. Neexistující ID engine tiše ignoruje |
| Matching | nejlepší cena, potom FIFO; každá exekuce za cenu maker objednávky. User objednávky neobchodují samy mezi sebou |
| Feed | snapshot po každém řádku, trades od předchozího callbacku; `book_side=ask` znamená buy agresora, `bid` sell agresora |
| Viditelnost | `public_depth=20` znamená cenové ticky od nejlepší ceny, včetně mezer; nikoli 20 objednávek ani 20 obsazených úrovní |
| Latence | submit/cancel/modify standardně +5 ms. Před dalším market eventem se aktivují splatné požadavky; při shodném čase před market eventem |
| Čas aktivace | engine nastaví simulační čas na `ready_at_us`, i když další market event přijde později. Mezi řádky nejsou skryté změny knihy |
| Náklady | žádné explicitní fees; spread a změny kotací jsou obsaženy v cenách exekucí |
| CLI riziko | max position 100; max potential position 1 000; penalizace 10 000 za sekundu s `abs(inventory)>100` |
| Ocenění | cash + simulovaný sweep proti zbývajícím market objednávkám − penalizace; nad dostupný objem poslední sweep cena, při prázdné straně poslední trade cena |

Samotný `SimulationConfig()` má limity `None` a penalizaci nula. Analýza proto explicitně přebírá **hodnoty CLI**, nikoli pouze konstrukční defaulty. Pevný replay tape nereaguje na naši strategii; naše exekuce přesto mění dostupné množství ve společné knize.

Audit záměrně přísně odmítá neznámý lifespan/schema. Engine má volnější parser: jakýkoli lifespan kromě `F` interpretuje jako limit, a bez sloupce Lifespan také použije limit. Zde všechny řádky odpovídají deklarovanému schématu, takže tato odlišnost výsledky neovlivňuje.

## Kvalita, objemy a časování

Rozsah je `0.000000–3599.000003` s, **53 758 řádků**, jeden instrument dle starter API, bez symbolu a bez data dne či časové zóny. Nelze z toho rekonstruovat burzovní intraday sezónnost.

| Typ řádku | Počet |
| --- | ---: |
| Limit buy `G` | 13 289 |
| Limit sell `G` | 13 289 |
| IOC buy `F` | 307 |
| IOC sell `F` | 297 |
| Cancel | 26 576 |

Žádný pokles ani duplicita mikrosekundového timestampu, žádné opakované insert ID, žádný cancel na neznámé ID, žádný payload navíc u cancelu. Kladnost a parsovatelnost insert cen/objemů ověřena na všech řádcích. Rekonstruovaná dvoustranná kniha není nikdy locked ani crossed. Limit inserty zde nikdy nekříží; všech 604 IOC se alespoň částečně provede a ve skutečnosti nezůstane žádný IOC residual.

Přesná bilance v lotech:

```text
672 078 inserted
= 2 × 7 706 matched + 656 609 cancelled remaining + 0 IOC discarded + 57 terminal resting
```

Faktor dva je nutný: každá exekuce odečte množství z obou původně vložených objednávek. Nejde o dvojnásobný reportovaný traded volume. Dvě konečné limit objednávky jsou při výpočtu doby života pravostranně cenzorované; statistika cancelled lifetimes je nezahrnuje.

Limit objem má rozsah 10–40 lotů a průměry 24,982 buy / 25,013 sell. IOC objem má rozsah 3–28 buy a 3–27 sell, průměry 12,599 / 12,923. Medián doby od vložení do zrušení limitu je 0,189844 s, průměr 0,270844 s a maximum 0,999998 s. Zrušení odstraňuje zbytek, nikoli původní objem.

Event intensity v 3 600 sekundových binech: průměr 14,933, medián 12, p99 48, maximum 76 eventů/s. Poslední bin je jen částečný. Medián interarrival je **1 μs**, průměr 66,949 ms, p99 a maximum 999,997 ms. Fano faktor počtu eventů je 7,153; popisuje shlukování cancel/insert balíčků, nikoli samostatný důkaz Hawkesova procesu nebo skutečného HFT provozu.

![Cenová cesta, intenzita eventů a obchody. Modré body jsou buy agresor, oranžové sell; čárkované čáry přibližují hranice 50/25/25 %.](results/00_sample/overview.png)

## LOB a zásadní časová past

**39 865 / 53 758 = 74,16 % post-event stavů má neúplnou knihu.** Trvají však dohromady **0,039865 s**, tedy jen **0,001108 %** celého intervalu. Jde o mezistavy rušení a nového vložení kotací po mikrosekundách. V průběhu 99,998892 % času je dostupná dvoustranná kniha.

Podmíněně na platnou dvoustrannou knihu:

- spread je vždy přesně **2 ticky**;
- je přesně jedna odpočívající objednávka a jedna cenová úroveň na každé straně; hlubší ani skrytá likvidita zde není doložena;
- časově vážený celkový bid depth je **24,720 lotu**, ask **24,771 lotu**;
- L1 depth, celkový depth a veřejně viditelný depth se zde rovnají, takže nelze zkoumat samostatný přínos multi-level features či queue competition.

Na sekundové mřížce `t=0.5+k` s: 3 599 platných bodů, imbalance `(B−A)/(B+A)` má průměr −0,00575, směrodatnou odchylku 0,26679 a rozsah −0,80952 až +0,80488. Při chybějící straně je imbalance neznámá; umělé hodnoty ±1 by vytvářely falešné extrémy.

| Offset sekundové mřížky | Body | Neúplná kniha | SD 1s změny midpointu |
| --- | ---: | ---: | ---: |
| 0 s | 3 600 | **3 600** | nelze určit |
| 0,25 s | 3 599 | 0 | 2,56574 ticku |
| 0,50 s | 3 599 | 0 | 2,56709 ticku |
| 0,75 s | 3 599 | 0 | 2,56606 ticku |

V celých sekundách as-of join správně vidí řádek s rušením kotace. Doplnit následující quote z budoucnosti by bylo leakage. Audit používá poslední event **s časem ≤ bod mřížky**, žádný forward join. Offset 0,5 s je transparentní analytická volba; trading probe funguje na skutečných callback eventech, nikoli na této mřížce.

![Interarrival na logaritmické ose, spread, platná imbalance a sekundové cenové změny. Histogramy stavů jsou eventově vážené, histogram změn má pravidelný časový krok.](results/00_sample/microstructure.png)

## Obchody, returns, volatilita a režimy

604 trade matchů, dohromady **7 706 lotů**, z toho buy 3 868 a sell 3 838. V tomto souboru každý IOC vytvoří právě jeden match. Medián trade size je 12 lotů, průměr 12,758; medián mezery mezi obchody 4,2745 s, průměr 5,9420 s, maximum 31,3861 s. Lag-1 korelace znamének agresora je −0,0153: nejde o silnou autokorelaci po sobě následujících trade směrů.

Midpoint na mřížce 0,5 s má rozsah **9 869–10 073** ticků. Průměrná 1s cenová změna je +0,01028 ticku, SD **2,56709 ticku**, min/max −14/+14; 26,85 % změn je nula. SD 1s log return je **0,00025767 = 2,577 bazického bodu**. Realized variation je 23 711 tick² na této mřížce; nejde o anualizovanou volatilitu a závisí na sampling intervalu.

Autokorelace 1s změn pro lag 1/2/5/10/20 s: **0,5887 / 0,2594 / −0,0344 / −0,0420 / −0,0485**. Krátká persistence a následné oslabení odpovídají popisu syntetického trendu s částečným návratem.

| Čas od začátku | Eventy | Trades | Změna midpointu uvnitř bloku | SD 1s změn |
| --- | ---: | ---: | ---: | ---: |
| 0–15 min | 12 970 | 144 | −14 | 2,529 |
| 15–30 min | 13 552 | 152 | −70 | 2,520 |
| 30–45 min | 13 580 | 152 | +38 | 2,698 |
| 45 min–konec | 13 655 | 156 | +79 | 2,511 |

Hranice jsou `[start,end)`, proto poslední market row na přesném konci nepatří do tabulky. Cenové změny jsou mezi prvním a posledním grid bodem uvnitř bloku; nesčítají se na změnu celého intervalu. Třetí blok je mírně volatilnější, spread se nemění. Čtyři čtvrthodiny jedné syntetické cesty nestačí k tvrzení o stabilních intraday režimech.

Event study používá znaménko agresora a midpoint těsně před obchodem. Průměrná podepsaná změna midpointu po 1/2/5/10/20 s je **+3,056 / +6,652 / +10,053 / +9,139 / +7,248 ticku**; v okamžiku obchodu je nulová. Hodnoty v −5 a −1 s jsou přibližně +0,103 a +0,040. To je konzistentní s reakcí vytvořenou po agresivním eventu. Překrývající se eventy nejsou nezávislé kauzální experimenty a samotná shoda s README není identifikace generátoru.

![Podepsaná změna midpointu vůči stavu před agresivním obchodem. Není to exekvovatelná návratnost.](results/00_sample/event_study.png)

## Predikovatelnost, holdout a leakage

Pevné chronologické hranice podle uplynulého času: **train `[0;1799,5000015)` s**, validation `[1799,5000015;2699,25000225)` s, test `[2699,25000225;3599,000003)` s. Jde o 50/25/25 %, nikoli náhodné promíchání. Žádné koeficienty nebyly fitovány ani grid search laděn. Názvy train/validation/test označují časové bloky pevného screeningu; poslední blok není novým nezávislým dnem.

Features: aktuální L1 imbalance, minulá 1s midpoint změna, podepsaný objem obchodů za minulých 5 s, OFI mezi dvěma sekundovými snapshoty a částečné event OFI. Target je `mid(t+h)−mid(t)` pro h=1/5/10 s. Target musí skončit **striktně před koncem svého bloku**; hraniční labely jsou odstraněny. Trailing features mohou používat minulost před začátkem bloku, která byla v tu chvíli dostupná. Žádný vstup neobsahuje budoucí cenu ani budoucí volume.

OFI mezi sekundovými snapshoty je **sampled L1 proxy**, ne úplný event OFI. Částečné event OFI započítá jen sousední event stavy, v nichž jsou oba BBO platné; chybějící přechody přispějí nulou. Zde existuje jen **604 platných přechodů z 53 757** a jsou to obchody. Jeho vysoké skóre tak především znovu detekuje známý trade pulse. Nesmí se interpretovat jako pokrytí celého order flow.

Následuje průměr `sign(feature) × (mid(t+5s)−mid(t))`, pouze při nenulovém feature. **Bez spreadu, latence a skutečných fillů; nejde o PnL.** Počet aktivních bodů se mezi features liší.

| Feature | Train | Validation | Test | Test: 95% blokový interval | Test aktivních bodů |
| --- | ---: | ---: | ---: | --- | ---: |
| Sampled OFI 1s | 1,580 | 2,363 | 1,547 | [0,989; 2,225] | 890 |
| Queue imbalance | 0,530 | 0,731 | **0,088** | **[−0,204; 0,388]** | 874 |
| Momentum 1s | 1,839 | 3,211 | 2,086 | [1,359; 2,826] | 643 |
| Signed trade volume 5s | 2,612 | 4,260 | 3,136 | [2,016; 4,295] | 522 |
| Partial event OFI 1s | 8,223 | 9,853 | 8,462 | [6,957; 10,448] | 145 |

V testu je korelace feature s 5s targetem 0,024 imbalance, 0,259 momentum, 0,290 signed trade volume. Směrová úspěšnost mezi nenulovými predikcemi a nenulovými pohyby je 51,5 %, 63,3 % a 67,6 %. Podmínění nenulovým pohybem vynechává nuly, a proto není bezpodmínečná klasifikační accuracy.

Intervaly: 2 000 bootstrap resamplů 60s blokových součtů a počtů, seed 20261107. Zachovávají závislost překrývajících se labelů uvnitř bloků, nikoli veškerou závislost mezi bloky; podle aktivity a hranic je v testu jen 15–16 bloků. Nejde o potvrzující statistický test, interval mezi dny ani korekci na současné zkoušení pěti features a tří horizontů. Známý návrh sample a prohlédnutí všech výsledků činí závěry **exploračními**, i když byly labely časově odděleny. Další změny motivované testem vyžadují nový holdout.

## Obchodovatelnost v lokálním enginu

Jediná pevná sonda: po novém market-market trade ve směru čistého agresivního volume poslat **1 lot IOC na právě pozorovaném touch**. Žádná druhá objednávka během čekání. Po fillu držet nejméně 5 s do dalšího dostupného callbacku, pak zavírat IOC proti touch; po uzavření cooldown 10 s. Nefillovaný IOC uvolní čekání. Nové vstupy končí 60 s před koncem bloku a otevřená pozice se tehdy začne zavírat. Celý tape se replayuje od začátku kvůli správné knize, mimo vybraný blok se neotevírá pozice.

Engine aktivuje každou objednávku až po zadané latenci. U IOC zůstává původní limit price, neposouvá se podle budoucího touch; proto může nezískat fill. Všech devět běhů ověřuje, že první/poslední fill leží uvnitř příslušného bloku, konečná inventory je nula a PnL přesně souhlasí se součtem cash flow fill ledgeru. Spread je již započítán v obou exekucích, znovu se neodečítá.

| Latence / směr | Train PnL | Validation PnL | Test PnL | Test uzavřených obchodů |
| --- | ---: | ---: | ---: | ---: |
| 5 ms, po směru | +667 | +330 | **+334** | 39 |
| 20 ms, po směru | +667 | +327 | **+335** | 39 |
| 5 ms, opačný směr | −994 | −486 | **−490** | 39 |
| No-trade | 0 | 0 | 0 | 0 |

Jednotka je **tick × lot**, nikoli odhad dolarového nebo privátního skórovacího výnosu. Train trvá dvojnásobně dlouho; jeho celkový PnL se nemá přímo srovnávat s kratšími bloky. Po směru a 5 ms jsou průměry na roundtrip 8,134 / 8,462 / 8,564. V testu je 84,6 % roundtripů kladných, nejhorší −9 a nejlepší +20. Nulová inventory na konci znamená, že výsledek nestojí na benevolentním terminálním marku. Žádné odmítnutí ani inventory penalizace; absolutní pozice nejvýše jeden lot.

Při 20 ms nastaly 2/1/1 nevyplněné IOC v train/validation/test; následná povolená opakování zavření pozici uzavřela. Horší latence zde neškodí monotonně — +1 v testu je rozdíl načasování této konkrétní cesty, nikoli výhoda pomalosti. Opačný směr je negativní kontrola zavedená po prvním prohlédnutí výsledků, nikoli další kandidát vybraný na testu.

Dodatečný **hypotetický** fee stres na existující fill ledger (poplatek v tick × lot za každý vyplněný lot, stejná politika bez zpětné reakce):

| Po směru, 5 ms | Train | Validation | Test |
| --- | ---: | ---: | ---: |
| Skutečné lokální fees 0 | 667,0 | 330,0 | 334,0 |
| Dodatečných 0,1 za fill lot | 650,6 | 322,2 | 326,2 |
| Dodatečných 0,5 za fill lot | 585,0 | 291,0 | 295,0 |

Není zde modelován další ekonomický náklad, funding ani kalibrovaná tržní reakce. Sonda prokazuje obchodovatelnost daného mechanismu **v tomto lokálním replayi**, nikoli na skutečné burze či dosud nedostupných soutěžních datech. Neprováděla se optimalizace držení, cooldownu, velikosti ani prahů. Ceny obchodů v samotné event study nejsou zpětně dostupné pro následnou objednávku; exekvovatelnou evidenci poskytují výhradně engine běhy.

![Predikční diagnostika a skutečné engine PnL. Levý panel neodečítá exekuci a porovnává různě aktivní features; pravý je fill-based.](results/00_sample/signals_execution.png)

## Reprodukce a soubory

Vlastní výstupy jsou izolované v `research/sample_audit_20261107/`; strategie, simulator ani původní data nebyly změněny. Není vytvořen HTML výstup, server ani API experiment. Grafy jsou lokální PNG a SVG, proto se zde nespouští Devshare. Nic nebylo uploadováno ani externě sdíleno a nebyli spuštěni další agenti.

```bash
cd /home/dev/projects/personal/qminers-templated
uv venv --python 3.13 /tmp/qminers-audit-venv
uv pip install --python /tmp/qminers-audit-venv/bin/python \
  -r research/sample_audit_20261107/requirements.txt
MPLCONFIGDIR=/tmp/qminers-audit-mpl /tmp/qminers-audit-venv/bin/python -B \
  research/sample_audit_20261107/analyze.py
MPLCONFIGDIR=/tmp/qminers-audit-mpl /tmp/qminers-audit-venv/bin/python -B \
  -m pytest -q -p no:cacheprovider research/sample_audit_20261107/test_analysis.py
```

Pro kontrolu reprodukce spustit analýzu znovu s `--out /tmp/qminers-reproduction` a porovnat `diff -rq --exclude=manifest.json research/sample_audit_20261107/results /tmp/qminers-reproduction`. Manifest obsahuje odlišný command s novým výstupním adresářem; při pozdějším research commitu se přirozeně změní i `source_head`, zatímco rozhodující zdrojové hashe mají zůstat shodné.

Skript rekurzivně inventarizuje `data/` a analyzuje všechny `.csv` / `.csv.gz`. Lze použít `--data /cesta/k/souboru-nebo-adresari --out /tmp/qminers-new-audit --provenance 'zdroj, datum, round'`. Původ jiného souboru se neodhaduje z názvu. Manifest uchovává SHA souborů, programu i simulatoru, Python a skutečné verze knihoven, command, seed a pevná nastavení. Pokud budou přítomny gzip i jeho rozbalená kopie, vzniknou dvě samostatné analýzy; identický uncompressed SHA znamená stejná data, nikoli nezávislé replikace. Pro nový dataset použít nový výstupní adresář; tento text je audit konkrétního výše uvedeného hashe, nenahrazuje se automaticky novou interpretací.

Prostředí tohoto běhu: Python **3.13.15**, NumPy **2.5.4**, Matplotlib **3.11.2**, Pydantic **2.14.1**, pytest **9.2.0**. Použito izolované `/tmp/qminers-sample-analysis-20261107-venv`, balíčky z lokální cache bez sítě. První pokus uv narazil na read-only globální cache; metadata byla zkopírována do `/tmp`. Hypothesis v cache chyběl, proto property checks používají pevné generátory a pytest. Projektové plné `uv sync`, Dash ani sandbox submission validace nebyly potřeba a nebyly spuštěny. Analytický program potřebuje jen vypsané knihovny a reálné moduly enginu; není submission soubor a neprohlašuje splnění limitu 2 GB pro velké round datasety (drží řádky a historii v paměti).

- [Strojové výsledky](results/00_sample/summary.json), [inventář](results/inventory.csv), [manifest a hashe výstupů](results/manifest.json).
- [Features a 1s grid](results/00_sample/grid_1s.csv), [signal screening všech horizontů](results/00_sample/signals.csv), [trades](results/00_sample/trades.csv), [režimy](results/00_sample/regimes.csv), [event study](results/00_sample/event_study.csv), [sampling offset](results/00_sample/offset_sensitivity.csv).
- [Výsledky 9 sond](results/00_sample/probes.csv); odpovídající `probe_*_fills.csv` a `probe_*_pnl.csv` obsahují fill ledgery a sekundové engine PnL křivky.
- [Zdroj analýzy](analyze.py), [cílené kontroly](test_analysis.py), [execution evidence](verification.txt).

## Skutečně provedené ověření a zbývající mezery

Zvolená úroveň podle `feature-verification`: L0 příklady matching/latence + reálný engine consumer; L1 hodnotové vztahy. Bez persistentního modelu, bez formálního důkazu a bez nového CI frameworku.

**9 pytest případů prošlo.** Zahrnují FIFO/partial fill/maker cenu/IOC residual/unknown cancel, crossing `G` residual, aktivaci před cancellem v přesném deadline i před vzdálenějším dalším eventem, známé OFI příklady, strict schema, as-of bez budoucích dat včetně duplicitních časů a nezávislost train labelů na změně budoucího suffixu. Generovaná kontrola se seedem 20261107 pokrývá 40 historií × 80 eventů: konzervace objemu po každém eventu, 3× škálování objemu, cenové zrcadlení s obrácením stran a shoda s reálným enginem. To jsou omezené generované historie, nikoli úplný state-space proof.

Na skutečném sample byla nezávislá jednoduchá rekonstrukce porovnána po **všech 53 758 callback eventech**, ve všech veřejně viditelných objednávkách včetně pořadí; všech **604 trade matchů** souhlasí v čase, ceně, objemu, obou ID i znaménku. No-trade PnL/inventory jsou nula. Bilance objemu má přesně nulový residual. Devět obchodních běhů prošlo kontrolou cash a časových hranic. Druhý kompletní běh do čerstvého `/tmp` adresáře reprodukoval všechny datové a grafické artefakty bajt po bajtu; liší se pouze command v manifestu kvůli jinému `--out`. Exportované čtyři PNG byly vizuálně zkontrolovány na popisky, jednotky a ořez; SVG jsou také uložena.

Kontrola staged diffu navíc odhalila CRLF u generovaných CSV a koncové mezery ve SVG exportu; renderer nyní deterministicky ukládá LF a odstraňuje koncové mezery. Numerické výsledky to nezměnilo. Při závěrečném ověření zdrojových hashů byla navíc zachycena souběžná změna README; po read-only preflightu byla ověřena nezměněná sémantika enginu a obnoven manifest. První analytický běh selhal při JSON serializaci NumPy integer v počtu platných OFI přechodů. Opraven explicitní převod na Python `int`; následné kompletní běhy prošly. Toto byl neúspěšný technický pokus, nikoli zamítnutá strategie; opačná trading sonda je zaznamenaná ztrátová kontrola. Všechna relevantní finální data, parametry a výsledky zůstávají v tomto research commitu.

Mezery: jedna syntetická cesta, neznámý generátor, žádné skutečné round/private výsledky, žádná nezávislá kalibrace latence či fees vzdáleného runtime, žádné dlouhodobé/regime holdouty a žádná validace maker strategie. Veškeré kladné PnL zde je lokální diagnostika; soutěžní private score z něj nelze odvozovat.
