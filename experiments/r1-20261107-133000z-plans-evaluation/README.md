# Round 1: prevzatie a meranie plánov 01–12

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T133931838825Z-e463ac34247e](../runs/20261107T133931838825Z-e463ac34247e/outcome.json) | r1-20261107-133000z-plans-evaluation-frozen-C001 | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T134100559493Z-de3484ab45db](../runs/20261107T134100559493Z-de3484ab45db/outcome.json) | r1-20261107-133000z-plans-evaluation-frozen-C001 | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 |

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

## Doplnenie protokolu pred kalibráciou 08 a final

08 sa doplní jednou kalibráciou pôvodného QI cost-gate na aktuálnom train (h250ms, 10ms sample spacing, purge260ms, silný bucket direct return>0.25 a >=100 labels; bez gridu). Nová revízia/kandidát odlíši transfer default disabled od nového fitted artefaktu. CLI oprava odstraňuje závislosť od cudzieho `/home/metju` a ignorovaného plánu, nemení matematiku.

Dlhé merania native CLI používajú pôvodný harness; prípadné rozdiely Git HEAD medzi behmi pochádzajú z opráv tooling/reportov, preto sú pri ručnom porovnaní rozhodujúce rovnaké engine source hashes, lock, data/window/settings a account policy. Nový runner navyše zachytí native build vstupy a zostaví frozen worker.

Validačný audit: mm-capacity už vyhodnotil 6 konfigurácií na 75% team validation; queue-mm ďalšie 4 (2 maker baseline a 2 queue variants), aktuálny maker je duplicitný s C001; A2 pridáva ďalšiu konfiguráciu. Konzervatívne najmenej 11 použitých; kohorta T17/T20/cap20 ďalej rezervuje dva nové a jednu duplicitnú. Alokácie preto presahujú 12; tento pokus nové validačné konfigurácie nespúšťa. Opakovanie nezmeneného C001 nezvyšuje počet unikátnych konfigurácií.

Pre používateľom požadovaný fulltest je finálny lokálny kandidát už skôr vybraný **C001 / presný strategies/inventory_market_maker.py**, bez zmeny po testovom výsledku. Tento pokus reprodukuje train/validation aktuálnym frozen native runnerom a potom raz otvorí `experiment.py final --from ...` pre rovnaký balík. Jeden celosúborový replay presných produkčných bytes overí 1 CPU/2GB/900s až po tomto otvorení. Test je tímovo už preskúmaný; výsledok nebude unseen ani súťažné private skóre. Žiadny submission/dashboard selection.
