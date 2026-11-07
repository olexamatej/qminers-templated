# Krátký repricing burst a nové opening kotace

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / round | r2-20261107-230500z-burst-quote-pause / 2 |
| Member / model / reasoning effort | Dominik Huml / gpt-6.1-sol / xhigh |
| Branch | experiments/r2-20261107-230500z-burst-quote-pause |
| Parent | niche-refresh-clock: periodicita zamítnuta, krátký repricing burst zůstal pozorovanou stopou |
| Baseline | research/ifj_niche_wave_20261107/baseline_181377.py SHAe20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e |

## 1. Hypotéza před měřením

Po změně touch je pravděpodobnost dalšího repricingu v dosažitelných5–25ms vyšší. Pokud se v prvních20ms zdržíme nových opening pasivních kotací, můžeme snížit adverse selection při zachování stávající fronty, reducing quotes a agresivních obchodů. Nejde o periodické hodiny ani prodloužení jejich neúspěšného testu. Novou intervenci hodnotí přímo PnL, nikoli SSE.

Jediná enabled varianta: po každé změně market touch na dané straně20ms nevystavit novou opening část LIMIT quote. Původní rušení stale kotací funguje stejně. Živé kotace na cíli se nemění. Nově odesílaná reducing část smí nejvýše zavřít inventář po započtení stejnostranné expozice. IOC a všechny jiné policy parametry zůstávají beze změny.

Druhá enabled varianta je předem určená časová kontrola100–120ms po stejné změně ceny. Není garantovaně objemově matched; rozdíl účasti je materiální limit. Dále fresh exact baseline a disabled control. Celkem4joby, bez gridu či dodatečné změny20/100ms podle výsledků.

R2train hash88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4, standard5expanding folds/init0.375 na autorizovaném HTTP runneru. Fixed model dostupný před1350s. Žádné nové full běhy, holdout ani submission. Full uvést unavailable; součet resetovaných foldů jej nenahrazuje.

Fresh baseline musí reprodukovat181377 i foldy původního jobu; disabled musí dát stejné fold metrics a křivkové hashe, pokud je API poskytne. Úspěch cíle jen při naměřené delta>=30000; menší contribution>=2%,>=4/5wins, penalty<=baseline+250 a DD<=1.10baseline. Bez kladného přínosu nebo<=2foldwins rodinu archivovat, nepřidávat threshold grid. Horší časová kontrola sama nestačí k tvrzení přenositelné alpha.

## 2. Ověření

Testovat přesné hranice0/20ms a100/120ms, cold start, obě strany, reducing versus opening část, zachování cancelu a žádné nové pending exposure nad baseline. Disabled callback/order trace musí odpovídat baseline na skutečném malém simulator replayi. Kód a source hash zachytit před uploadem. Ekonomika jen vzdáleně.

## 3. Výsledky

Not run. Rozhodnutí pending. Nová hypotéza byla zapsaná před ekonomickým měřením.
