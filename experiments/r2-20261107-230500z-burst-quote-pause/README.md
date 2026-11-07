# Krátký repricing burst a nové opening kotace

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T230939694210Z-16669b0ef65e](../runs/20261107T230939694210Z-16669b0ef65e/outcome.json) | r2-20261107-230500z-burst-quote-pause-baseline | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |
| [20261107T230939697160Z-41379cffd139](../runs/20261107T230939697160Z-41379cffd139/outcome.json) | r2-20261107-230500z-burst-quote-pause-delayed100 | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 181673 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36334.6 | 4844.61 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34938.0; F2: 54198.0; F3: 42305.0; F4: 24466.0; F5: 25766.0 |
| [20261107T230939698387Z-e6b204473971](../runs/20261107T230939698387Z-e6b204473971/outcome.json) | r2-20261107-230500z-burst-quote-pause-burst20 | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 178537 | 3099 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35707.4 | 4760.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34178.0; F2: 53904.0; F3: 41368.0; F4: 23840.0; F5: 25247.0 |
| [20261107T230939709596Z-51155b84cea0](../runs/20261107T230939709596Z-51155b84cea0/outcome.json) | r2-20261107-230500z-burst-quote-pause-disabled | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |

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

**Archive: ekonomická hypotéza neprošla.** Všechna4měření skutečně proběhla na remote native runneru. Přesné zdroje byly zachycené před uploadem. Fresh baseline a disabled control mají všech5foldových metrik i PnL curve SHA256 přesně shodných s původním181377jobem.

| Varianta | WF | Delta baseline | Fold deltas | Penalty | SampledDD |
| --- | ---: | ---: | --- | ---: | ---: |
| Baseline |181377|0|0/0/0/0/0|250|3099|
| Disabled |181377|0|0/0/0/0/0|250|3099|
| Burst0–20ms |178537|-2840|-755/-337/-603/-626/-519|300|3099|
| Kontrola100–120ms |181673|+296|+5/-43/+334/0/0|250|3099|

Směrově nespecifický burst pause prohrál ve všech5foldech. Posunutá kontrola přidala pouze0.163%, vyhrála2/5 a nesplnila contribution gate. Ani jeden výsledek neopravňuje k dalšímu časovému gridu. Nález vyššího repricing hazardu se touto intervencí na obchodovatelný zisk nepřenesl.

Skutečné běhy a sources jsou ve společných `experiments/runs/`, [comparison.json](comparison.json) a [remote-jobs.json](remote-jobs.json). `request.json` je jasně označený client receipt, nikoli původní request serveru. HTTP API neexportuje kompletní prostředí/evaluator source, ale poskytuje původní outcome, přesné fold metrics a curve hashes.

Šest cílených testů prošlo v native i samostatném Python procesu: disabled objednávky/účet, cold start, obě časové hranice, reducing množství a zachování stale cancelu. Žádná nová IOC pravidla ani risk limity se neměnila.

Full PnL pro všechny4nové běhy: unavailable. API neposkytuje souvislý full režim a vlně nebyl povolen nový full replay. Žádná extrapolace ani submission. Cíl+30000 nesplněn. Původní clock experiment zůstává zamítnutý; toto je jiná, samostatně registrovaná ekonomická hypotéza.

| UTC / pokus | Member / model / effort | Výsledek |
| --- | --- | --- |
| 23:09 remote4joby | Dominik Huml / gpt-6.1-sol / xhigh | baseline/disabled181377; burst178537; temporalcontrol181673;archive |

Project compare limitation: `experiment.py compare <burst-run> --baseline <baseline-run> --json` skončilo exit2, `KeyError: plan_sha256`. Původní serverový request/evaluator identity API neexportuje a client receipt nemá toto pole. Nebylo doplněno vymyšlenou hodnotou. Párové metriky a hash parity v comparison.json jsou samostatné ověření; oficiální compare kompatibilita se netvrdí.
