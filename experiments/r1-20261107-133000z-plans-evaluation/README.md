# Round 1: prevzatie a meranie plánov 01–12

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: running / pending. Branch: `experiments/r1-20261107-133000z-plans-evaluation`.
Parent: `origin/experiments/finalization-09-12-20261107` at b4bddcb; current origin/main 953e2c8; local main baa4584. Merge histories retained.

## Hypotéza pred meraním

Hotové implementácie prejdú aktuálnymi technickými kontrolami a aspoň jeden zmrazený kandidát pridá kladné PnL proti svojmu matched control na Round 1 train bez penalty. Každý mechanizmus sa hodnotí samostatne; úspech neznamená promotion celej kombinácie. Žiadny parameter search. Historické QI/OFI/trade prahy zostávajú zmrazené a sú transferom zo starého sample, nie fitom Round 1. Learned L1 a top3: presne jeden ridge alpha=1 fit na train, label 5+50 ms, staleness 10 ms, purge pri hranici; zero a QI controls rovnaký execution. Inventory QAS versus zero skew; QAS alpha versus inventory-only; GLFT corrected versus own OFI-off a simple H20. Kandidát 12 je byte-identický inventory QAS a fallback soft25, preto sa výsledky zhodných bytes neduplikujú.

## Protokol

Existujúci dataset 362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940; nemeníme manifest ani intervaly. Train [8661,7200000000), validation [7200000000,9600000000), test [9600000000,11999999026) us. Natívny backend povinný pred dlhým behom. Bez nového ladenia na validation. Pred prípadnou validation audit globálneho rozpočtu 12 vrátane behov mimo runnera a zmrazených alokácií. Test len jeden zmrazený kandidát cez final, po zohľadnení starších prístupov.

Technické testy: celý tests/, mechanizmy 01–12 a ostatné aktuálne experimentálne suites; finalization_tools.verify. PnL merania využijú existujúci natívny harness a jeho ručnú nemennú evidenciu (source, params, engine/data hashes, command, result/metadata, pnl, status); nejde o duplicitný runner archív. Hranice harnessu sú inclusive end=locked end-1, train bez prefixovej warmup histórie; kniha a signály pred prípadnou validation sa rekonštruujú kauzálne. Scoring cold ledger, EOF drain, executable sweep. Zhodné bytes sa merajú raz. Plány 01/02 sú infraštruktúra/ledger, nie samostatná alpha: ich PnL nemá ekonomický význam.

## Známe prístupy a obmedzenia pred meraním

queue-mm report uvádza full tape a test viacerých stratégií vrátane makeru, no-trade; certified-pnl a hindsight tiež použili celý súbor. `initial_exposure: uninspected` nezaručuje unseen tímovo. Maker C001 už bol vybraný na validation; tento pokus tento výber nemení podľa testu. Žiadny submission ani dashboard final-selection úkon. Repozitár overený private; antoninkriz má Write (zahŕňa Read), oprávnenia nemeníme.

## Skutočné výsledky

Zatiaľ NOT RUN v tomto reporte. Staršie technické dôkazy zostávajú nedotknuté. Nové výsledky a zlyhania sa pridajú pod týmto reportom.
