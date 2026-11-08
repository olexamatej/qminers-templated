# R2: vyplatí se splity, nebo ladění na celé pásce?

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · medium.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T210658242607Z-c58d35f23a70](../runs/20261107T210658242607Z-c58d35f23a70/outcome.json) | r2-20261107-211000z-split-value-baseline | Dominik Huml · gpt-6.1-sol · medium | 88ff641e / train | Dokončeno | 9994.64 | 45488 | 1009.36 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1998.93 | 266.524 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18840.0; F2: -32968.0; F3: -8679.36; F4: 13766.0; F5: 19036.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r2-20261107-211000z-split-value / Round 2 |
| Člen / model / effort | Dominik Huml / gpt-6.1-sol / medium |
| Větev | `experiments/r2-20261107-211000z-split-value` |
| Parent | [R2 baseline a dříve autorizovaný full replay](../r2-20261107-183000z-top-three/README.md), [walk-forward](../WALK_FORWARD.cs.md) |
| Baseline | HB5, `strategies/hybrid_mm_hb5.py`, aktivní manifest; FAIR_K=0.75 |

## 1. Hypotéza a předem pevný plán

Uživatel požádal empiricky zjistit, zda se vyplatí ladit na celém R2 místo splitů. Tato žádost autorizuje srovnávací výzkum přes veřejné R2; nemění globální default, immutable manifest ani submission pravidla. Celá páska již byla ekonomicky prohlédnutá při třech full replayích v 18:43 UTC. Žádné níže uvedené okno není nově nedotčený holdout.

Hypotéza: výběr síly forecastu podle pěti expanding oken dosáhne vyššího následujícího PnL než výběr podle resubstitučního PnL celého dostupného prefixu, protože méně odměňuje přizpůsobení konkrétní pásce. Více dat pro finální fit může pomoci; samotný training PnL jeho přenos neověří.

- Jediný laděný parametr: FAIR_K = [0, 0.375, 0.75, 1.125, 1.5]; všechny ostatní policy/risk parametry HB5 zůstávají původní. Pět variant, žádné rozšiřování podle výsledků.
- Dvě outer rozhodnutí: v 60 a 80 minutách; následující skórovaná okna [60,80), [80,100) minut. Výběr nikdy nepoužije jejich výsledky. Jde o retrospektivní časovou diagnostiku již prozkoumaného trhu, nikoli private odhad nebo nezávislý statistický test.
- Pro každý prefix oba selektory používají stejné varianty a stejný finální HB25 OLS fit na celém dostupném prefixu. Resubstituční selektor volí maximální continuous PnL na tomto prefixu s tímto fitem. Walk-forward selektor volí maximální součet pěti expanding oken, initial fraction 0.375, s kauzálním refitem v každém okně.
- Tie-break: nejbližší FAIR_K=0.75, pak menší hodnota. Na následujícím okně mají oba vítězové identický prefixový fit; tím se odděluje způsob výběru od množství finálních trénovacích dat.
- Primární výsledek: součet dvou následujících oken obou selektorů. Podpora hypotézy vyžaduje vyšší součet a výhru v obou oknech; jiné výsledky jsou smíšené nebo proti hypotéze. Baseline je předem pevné FAIR_K=0.75 na stejných outer fitech/oknech.
- Doplňkově: finální fit na celých 100 minutách a continuous full-tape PnL všech pěti variant. Tyto výsledky jsou in-sample a nesmějí rozhodnout o tvrzení přenosu.
- Data: CSV SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, první čas 67 us, poslední 5999996013 us. Původní manifest se nepřepisuje.

## 2. Mechanismus a ověření

Navržené, zatím neměřené. HB25 má 25 původních features a target midpoint [+5ms,+1005ms]. Reuse `experiment_tools.hb25.prepare/fit` a `time_splits.Fold`; každá trénovací feature/label informační závislost musí ležet uvnitř prefixu. Žádné zvolené váhy nevidí následující outer okno. Resubstituční replay záměrně používá váhy fitnuté na budoucnosti uvnitř svého prefixu a není vydáván za OOS.

Native engine, 5 ms, depth 20, pozice ±100 bez penalty, hard potential 1000, penalty 10000/s, fees 0. Každé skórované okno začíná novou strategií/účtem, market kniha/FIFO se rekonstruuje z prefixu. Full replay má jeden continuous účet. Součty foldů nejsou continuous PnL.

Ověření podle feature-verification: L0/L1 kontrola hranic a receiptů, source/data hashes, žádná budoucí data v outer výběru, stejné účty/risk a fit mezi selektory, úplnost všech pěti variant, reprodukce canonical 60min baseline přes projektový runner. Custom nested protokol má vlastní identitu; nemůže být reprezentován změnou zamčeného dataset manifestu. Všechny běhy a jejich source/fit/parametry zachovat; žádná povýšená strategie.

## 3. Výsledky

Not run. Report byl sepsán před měřením.

| UTC / pokus | Člen / model / effort | Akce | Výsledek |
| --- | --- | --- | --- |
| 2026-11-07 / registrace | Dominik Huml / gpt-6.1-sol / medium | Pevný pětičlenný grid, dva vnější prefixy a shodné finální fity | not run |

### Doplňková ablace množství fit dat, před outer výsledky

Před přečtením výsledků prvního outer okna přidáváme dvě předem pevné kontroly k otázce „víc dat pro fit“: na [60,80) minutách baseline FAIR_K=.75 s fitem 22.5 min proti 60 min; na [80,100) s fitem 60 min proti 80 min. Policy i účet shodné, mění se pouze trénovací prefix. Jde o doplňkovou diagnostiku, nemění primární kritérium ani výběr variant. Finální 100min fit nemá další veřejné budoucí okno pro takovou kontrolu.

### Limity identifikace

FAIR_K mění jen pasivní fair-value posun při spreadu 1; FAIR_K_S2=.3, takes a další použití forecastu zůstávají aktivní i při FAIR_K=0. Není to ablace odstranění forecastu ani široká optimalizace celé policy. Resubstituce skóruje celý prefix s jedním účtem, walk-forward jeho posledních 62.5 % s resetovanými účty/refity. Srovnáváme tyto praktické výběrové postupy jako celek; neizolujeme jen efekt budoucích vah od délky a resetů. Dvě následující okna jednoho již prozkoumaného trhu nemohou určit statisticky spolehlivého vítěze pro private. Zpětný výsledek modelu fitnutého na všech 100 minutách přímo neověříme na budoucích veřejných datech, která nemáme.

## Naměřený závěr (2026-11-07)

**V tomto omezeném testu se přínos ladění na celém dostupném prefixu neprokázal. Walk-forward měl prakticky stejný výsledek; samotné prodloužení fitu zhoršilo obě následující okna. Ani fit na celém R2 nevytvořil ziskovou variantu.**

### Výběr parametrů a následující PnL

| Dostupný prefix | FAIR_K podle training PnL | Následující PnL | FAIR_K podle walk-forward | Následující PnL | WF minus training výběr |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60 min | 0.75 | -90931.91 | 0.75 | -90931.91 | +0.00 |
| 80 min | 0.75 | -26151.75 | 1.125 | -25768.00 | +383.75 |

Součet dvou resetovaných navazujících účtů: training výběr **-117083.66**, walk-forward **-116699.91**, rozdíl **+383.75**. Pevná baseline .75 měla shodný výsledek jako training selektor. Hypotéza o výhře WF v obou oknech nebyla podpořena: první je shodné a druhé lepší jen o 383.75. Dvě pozorování nezakládají významnost ani ekvivalenci metod.

### Samotné množství fit dat

| Fit kratší → delší | Hodnocené okno | PnL kratšího fitu | PnL delšího fitu | Změna |
| --- | --- | ---: | ---: | ---: |
| 22.5 → 60 min | 60–80 min | -83527.67 | -90931.91 | -7404.24 |
| 60.0 → 80 min | 80–100 min | -22874.54 | -26151.75 | -3277.21 |

Delší historie zde nepomohla. To samo neidentifikuje příčinu (změna režimu, model, execution) ani nevyvrací přínos dat pro jiný model.

### Fit a zpětný replay na všech 100 minutách

| FAIR_K | In-sample continuous PnL | Penalty již odečtena | Fills | Loty | Sampled drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.0 | -176466.57 | 4045.57 | 19977 | 1880370 | 206717.74 |
| 0.375 | -100635.35 | 2929.35 | 16653 | 1654059 | 159778.45 |
| 0.75 | -78993.75 | 3124.75 | 14990 | 1526757 | 141670.24 |
| 1.125 | -94167.87 | 3134.87 | 13249 | 1374563 | 146764.94 |
| 1.5 | -106765.91 | 2586.91 | 11878 | 1236154 | 153772.98 |

Nejlepší in-sample FAIR_K=.75: **−78993.75**. Všech pět variant ztrácí i na pásce použité k fitu. Toto číslo není out-of-sample a nesrovnává se jako stejný účet se součtem outer nebo inner oken.

### Rozhodnutí a evidence

Rozhodnutí: **archive** jako diagnostika; žádná strategie povýšena, žádný submission. Výsledek nepodporuje hypotézu, že zde hlavní překážkou jsou splity nebo nedostatek dat pro HB25 fit. Doporučení: používat veřejné R2 k výzkumu všech období s časovým ověřováním; tvrzení „finální fit na všech datech je automaticky lepší“ tento test nepodpořil. Globální train-only default se tím nemění. Změna výzkumného protokolu pro jiné kampaně je samostatný krok.

- [Strojový souhrn](runs/nested-v1/summary.json), [množství dat](runs/nested-v1/more-data.json), [audit](runs/nested-v1/verification.json). Každý z 77 ručních replayů má request, fit identitu, parametry, výsledek, metadata, PnL křivku, runtime a exit status. Source snapshot a prostředí jsou ve společném request/source. Všech pět variant v každém porovnání zůstalo zachováno.

- [Canonical run](../runs/20261107T210658242607Z-c58d35f23a70/outcome.json): pět foldů přes `experiment.py run --config experiments/configs/r2-20261107-211000z-split-value-baseline.json --model gpt-6.1-sol --effort medium`, bez `--split`. Všech pět kompletních result JSON i koeficienty souhlasí přesně. Trénovací masky mají shodné vybrané řádky; celé mask hash se liší pouze délkou nulového suffixu extraction array, což audit ověřuje normalizací na délku canonical extraction, nikoli ignorováním rozdílu. Celkem tedy 77 diagnostických a 5 kontrolních skórovaných replayů.

- `verify.py 20261107T210658242607Z-c58d35f23a70`: PASS, 77/77 receipts, obě volby zapsané před outer requesty, přepočet výběru a součtů, accounting identity, source/data identity, prefix containment. Tři existující `test_time_splits.py` testy a `test_evaluation.FitCausality` prošly (4/4); mutation test ověřuje nezměněný fit po změně budoucích labelů. Doctor READY, native backend aktivní.

- Pro reprodukci použij existující Python 3.13 venv, `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`; sestav native a obnov cache původního manifestu. Spusť `measure.py`, `more_data.py`, pak `verify.py <canonical-run-id>`. Cache velkých arrays je v ignorovaných `logs/<id>/features`; výsledky jsou uložené v reportu.

| UTC / pokus | Člen / model / effort | Akce | Výsledek |
| --- | --- | --- | --- |
| 2026-11-07 / nested-v1 | Dominik Huml / gpt-6.1-sol / medium | 75 nested/full replayů + 2 fit-length kontroly, 5 canonical foldů | Archive: WF +383.75 proti training výběru; delší fit horší 2/2; full fit nejlepší −78993.75 |
