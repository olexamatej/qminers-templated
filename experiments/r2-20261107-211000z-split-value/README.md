# R2: vyplatí se splity, nebo ladění na celé pásce?

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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
