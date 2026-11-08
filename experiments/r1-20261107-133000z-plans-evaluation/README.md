# Round 1: prevzatie a meranie plánov 01–12

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): resolve_attribution read the active local Codex session/config and Git identity on 2026-11-07; measurements predate attribution integration; immutable requests were preserved..

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T133931838825Z-e463ac34247e](../runs/20261107T133931838825Z-e463ac34247e/outcome.json) | r1-20261107-133000z-plans-evaluation-frozen-C001 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2048.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134100559493Z-de3484ab45db](../runs/20261107T134100559493Z-de3484ab45db/outcome.json) | r1-20261107-133000z-plans-evaluation-frozen-C001 | — | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2209.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: completed / archive. Branch: `experiments/r1-20261107-133000z-plans-evaluation`.
Parent: `origin/experiments/finalization-09-12-20261107` at b4bddcb; current origin/main 953e2c8; local main baa4584. Merge histories retained.

## Hypotéza pred meraním

Hotové implementácie prejdú aktuálnymi technickými kontrolami a aspoň jeden zmrazený kandidát pridá kladné PnL proti svojmu matched control na Round 1 train bez penalty. Každý mechanizmus sa hodnotí samostatne; úspech neznamená promotion celej kombinácie. Žiadny parameter search. Historické QI/OFI/trade prahy zostávajú zmrazené a sú transferom zo starého sample, nie fitom Round 1. Learned L1 a top3: presne jeden ridge alpha=1 fit na train, label 5+50 ms, staleness 10 ms, purge pri hranici; zero a QI controls rovnaký execution. Inventory QAS versus zero skew; QAS alpha versus inventory-only; GLFT corrected versus own OFI-off a simple H20. Kandidát 12 je byte-identický inventory QAS a fallback soft25, preto sa výsledky zhodných bytes neduplikujú.

## Protokol

Existujúci dataset 362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940; nemeníme manifest ani intervaly. Train [8661,7200000000), validation [7200000000,9600000000), test [9600000000,11999999026) us. Natívny backend povinný pred dlhým behom. Bez nového ladenia na validation. Pred prípadnou validation audit globálneho rozpočtu 12 vrátane behov mimo runnera a zmrazených alokácií. Test len jeden zmrazený kandidát cez final, po zohľadnení starších prístupov.

Technické testy: celý tests/, mechanizmy 01–12 a ostatné aktuálne experimentálne suites; finalization_tools.verify. PnL merania využijú existujúci natívny harness a jeho ručnú nemennú evidenciu (source, params, engine/data hashes, command, result/metadata, pnl, status); nejde o duplicitný runner archív. Hranice harnessu sú inclusive end=locked end-1, train bez prefixovej warmup histórie; kniha a signály pred prípadnou validation sa rekonštruujú kauzálne. Scoring cold ledger, EOF drain, executable sweep. Zhodné bytes sa merajú raz. Plány 01/02 sú infraštruktúra/ledger, nie samostatná alpha: ich PnL nemá ekonomický význam.

## Známe prístupy a obmedzenia pred meraním

queue-mm report uvádza full tape a test viacerých stratégií vrátane makeru, no-trade; certified-pnl a hindsight tiež použili celý súbor. `initial_exposure: uninspected` nezaručuje unseen tímovo. Maker C001 už bol vybraný na validation; tento pokus tento výber nemení podľa testu. Žiadny submission ani dashboard final-selection úkon. Repozitár overený private; antoninkriz má Write (zahŕňa Read), oprávnenia nemeníme.

## Skutočné výsledky

Pred meraním bolo NOT RUN. Pôvodné technické dôkazy zostávajú nedotknuté; aktuálne výsledky sú nižšie.

## Doplnenie protokolu pred kalibráciou 08 a final

08 sa doplní jednou kalibráciou pôvodného QI cost-gate na aktuálnom train (h250ms, 10ms sample spacing, purge260ms, silný bucket direct return>0.25 a >=100 labels; bez gridu). Nová revízia/kandidát odlíši transfer default disabled od nového fitted artefaktu. CLI oprava odstraňuje závislosť od cudzieho `/home/metju` a ignorovaného plánu, nemení matematiku.

Dlhé merania native CLI používajú pôvodný harness; prípadné rozdiely Git HEAD medzi behmi pochádzajú z opráv tooling/reportov, preto sú pri ručnom porovnaní rozhodujúce rovnaké engine source hashes, lock, data/window/settings a account policy. Nový runner navyše zachytí native build vstupy a zostaví frozen worker.

Validačný audit: mm-capacity už vyhodnotil 6 konfigurácií na 75% team validation; queue-mm ďalšie 4 (2 maker baseline a 2 queue variants), aktuálny maker je duplicitný s C001; A2 pridáva ďalšiu konfiguráciu. Konzervatívne najmenej 11 použitých; kohorta T17/T20/cap20 ďalej rezervuje dva nové a jednu duplicitnú. Alokácie preto presahujú 12; tento pokus nové validačné konfigurácie nespúšťa. Opakovanie nezmeneného C001 nezvyšuje počet unikátnych konfigurácií.

Pre používateľom požadovaný fulltest je finálny lokálny kandidát už skôr vybraný **C001 / presný strategies/inventory_market_maker.py**, bez zmeny po testovom výsledku. Tento pokus reprodukuje train/validation aktuálnym frozen native runnerom a potom raz otvorí `experiment.py final --from ...` pre rovnaký balík. Jeden celosúborový replay presných produkčných bytes overí 1 CPU/2GB/900s až po tomto otvorení. Test je tímovo už preskúmaný; výsledok nebude unseen ani súťažné private skóre. Žiadny submission/dashboard selection.

## Namerané výsledky a rozhodnutie

Všetkých **27** úplných train CLI behov skončilo exit0 a penalty0. [Úplná tabuľka](results.md), [strojové výsledky a 6 časových prírastkov](results.json), [zmrazené metódy](methods.json), [learned súbory](learned-methods.json). Účtovanie je executable sweep a štandardný EOF drain, nie midpoint. Bloky sú rozdiely 1s vzorkovanej PnL krivky; nedokazujú nezávislé cykly a môžu prehliadnuť intrasekundový drawdown. Runtime obsahuje prípravu prefixu a lokálnu súbežnosť.

| Kandidát | Train PnL | Matched control | Δ |
| --- | ---: | ---: | ---: |
| QI withdrawal | 3294 | soft25 4514 | -1220 |
| OFI withdrawal | 2724 | soft25 4514 | -1790 |
| Trade-flow withdrawal | 2957 | soft25 4514 | -1557 |
| QAS inventory skew | 3280 | zero-skew 3870 | -590 |
| QAS alpha overlay | 2927 | inventory-only 3280 | -353 |
| Learned L1 ridge | 2798 | alpha-off 3280 | -482 |
| Learned top3 ridge | 2813 | alpha-off 3280 | -467 |
| GLFT corrected OFI | 661 | own OFI-off 1067 | -406 |

GLFT simple H20 má 4275; rozdiel -3614 je celý ladder/execution efekt, nie len OFI. One-lot maker 6829, soft25 4514, queue-persistence 3870, queue-conditioned 4666, inventory-participation 5773, inventory-price-skew 5842, risk-IOC 6544. Risk/size a pravidlá týchto alternatív sa líšia; nie sú matched controls nových QAS/ML/GLFT modelov. Size-robustness default q1 reprodukoval 6829; nevykonal sa nový size grid. Queue-conditioned default `blind` nezisťuje príspevok deep/gemini queue flagov. Žiadna taká vlastnosť sa nevyhlasuje za overený edge.

L1 ridge train MSE 0.039513 versus zero 0.041682; top3 0.039498. Skalárna parity max chyba 4.44e-16 / 2.22e-16. L1 a top3 alpha-off majú úplne rovnaké výsledky, QI controls oba2771. Lepšie train MSE nezlepšilo obchodné PnL. Scaler/model fit iba train, jeden fit/rodinu, label purge a missing/cutoff mask podľa pôvodného kontraktu. [Modely](models/) obsahujú parametre aj identitu exportov; veľké feature CSV sú ignorované v logs/ a reprodukovateľné z export-plan. Historický L1 model zaznamenal pôvodnú absolútnu cestu; aktuálny plán používa prenositeľnú repo-relatívnu cestu, CSV hash aj hranice sú identické.

08: [nová kalibrácia](ioc-calibration/calibration.json), 556775 prospektívnych rozhodnutí. Silný bucket alpha +0.230902 tick, paired cost1.052203, direct return **-0.821300**, 262832 entry-fillable labels. Predregistrovaný limit +0.25 neprešiel. Fitted standalone správne abstinuje a jeho actual replay má PnL0. Default-disabled a fitted-disabled sú samostatné merané artefakty, žiadny neautorizovaný speculative IOC.

12: integračný candidate má identické bytes ako QAS inventory (3280), fallback ako soft25 (4514). Ich ďalšie celé train kópie sa neduplikovali. [Sedem bounded train diagnostík](diagnostic-summary.json) používa presné runtime artefakty, private ledger, maker/taker role, markouty a nezávislý endpoint replay; všetkých 7 má official_cli_parity=true. Sú to prvé600s train, nie celý dataset. Pôvodný strict comparison odmietol rozdielny Git HEAD počas súbežného merge; pôvodná chyba zostala v diagnostics/strict-comparison.stderr. Odvodený receipt overuje totožné engine/data/prefix/settings/lock hashe.

**Rozhodnutie: archive, bez novej promotion.** Nové ML/QAS/GLFT overlaye znížili PnL oproti vlastným controls už na train; historické mechanizmy a všetky straty zostávajú zachované. Nová validation sa na ne nespotrebovala. Výsledky jednej public pásky nie sú private skóre ani robustnosť.

## Zmrazený C001 a produkčný fulltest

| Režim | PnL | DD sampled | Penalty | Final I |
| --- | ---: | ---: | ---: | ---: |
| [Train frozen native](../runs/20261107T133931838825Z-e463ac34247e/outcome.json) | 245851 | 899 | 0 | 49 |
| [Validation rovnakého balíka](../runs/20261107T134100559493Z-de3484ab45db/outcome.json) | 88384 | 697 | 0 | -100 |
| [Jediný formálny final/test](../runs/20261107T134208326360Z-143ed56ad966/outcome.json) | 88060 | 776 | 0 | 100 |
| [Celý súvislý produkčný replay](production/result.json) | 422391 | pozri pnl.csv | 0 | pozri result |

Neresetované full PnL nie je súčet resetovaných splitov. [Resource receipt](production/resources.txt): **17.78s wall**, user17.70s, 99% CPU, **52936KiB peak RSS**, CPU affinity0 cez taskset, timeout900s, exit0. Presný [meraný súbor](production/strategy.py) je byte-identický s `strategies/inventory_market_maker.py`; žiadny split/EOF gate. Platí to pre lokálny native engine, nie serverový sandbox ani jeho Python runtime; vzdialenú 15-minútovú evaluáciu to nenahrádza. Žiadny upload/evaluation/final selection.

Počas práce sa origin/main posunul z953e2c8 na9ce05c3 a lokálny main zbaa4584 na72adf92. Všetky histórie sa začleňujú no-ff. Súbežne publikovaná kampanová [validation.decision](../../research/round1_execution_20261107/validation.decision.json) vybrala odlišný risk-cap20 C004 (PnL30448, DD109). Je to iný risk-protokol než starší C001/A2 výber s cap100; jeho rozhodnutie ani zdroje neprepisujeme. V našom už otvorenom final sa testoval iba predtým zmrazený C001. Nové main záznamy potvrdzujú ďalšie používanie validation; rozpočet nemožno označiť za nevyčerpaný.

## Reprodukcia

`uv sync --frozen --extra native`, `uv run --frozen --extra native python build_native.py`, potom cache existujúceho datasetu podľa ROUND1_SPLITS. `run_train.py` spustí zmrazené transfery, `run_train.py --learned` zachytené runtime modely; pre nové opakovanie použi nový adresár/report/ID, pretože evidence a kandidáti sa neprepisujú. L1/top3 export→fit→runtime sú pôvodné finalization_tools.learn príkazy s export-plan.json a --levels1/3, jedným train fitom. `summarize.py` z overených immutable behov odvodí tabuľku, blokové čísla a diagnostický receipt. Final sa neopakuje iným kandidátom; pre technický retry platia runner pravidlá.

## Aktuálne technické overenie po concurrent merge

[Posledný úspešný výsledok každej suite](technical/delivery-summary.json): **670 kontrol v46 suites, 668 PASS a2 skips, bez failure**. Celý priechod668 testov je zachovaný v technical/final; po poslednom concurrent dashboard merge sa celý repozitárový balík zopakoval. Súhrn zahŕňa163 repozitárových testov (runner, nový dashboard/API, natívna/reference parity, EOF/FIFO/replay) a507 experimentálnych/learning testov. Dva skips sú existujúce QAS unsafe-cap send-rejection prípady: konzervatívna validácia odmietne nebezpečný cap ešte pred sendom; skutočné dosiahnuteľné rejection/race cesty sú pokryté ostatnými testmi.

[finalization_tools.verify po merge](technical/final-verifier/summary.json): PASS, učenie/export/inference, inventory/alpha QAS, GLFT audit a15 skutočných syntetických CLI behov. Doctor po frozen sync: [ready=true](technical/final-doctor.json). Kontroly prebehli v novom kanonickom worktree s Python3.13.6 a uv.lock bez aktualizácie závislostí. Staršie aj nové zlyhania sú zachované: pôvodne neobnovená old-data cache, zastaraný katalóg po merge, nesprávny D05 import kontext, kolízia CLI logov a dashboard test závislý od uzavretého skutočného testu. Všetky konečné kontroly prešli.

Príslušné opravy sú v shared runner/store, prenositeľnom08 CLI a jeho regresnom teste, a v explicitnom closed-state dashboard teste. Nové frozen native balíky sa zostavia zo zachytených source inputs a zaznamenajú backend; legacy frozen binary balíky aj reference parity zostali podporované. Natívny source invalidation test spustil skutočne znovuzostavený frozen worker a overil odmietnutie zmeneného vstupu.

Pridaný React dashboard sa zachoval zo súbežného main; lokálny Node/pnpm nie je k dispozícii, preto jeho nový frontend build/lint nebol opakovaný. Committed static súbory a Python HTTP/API sú testované. Serverový sandbox, remote Python resource limit a private skóre neboli overené; žiadna súťažná submission sa nevykonala. Veľké ignored debug logy sú zachované bezstratovo v gzip; pred kompresiou a po dekompresii sa overil rovnaký SHA-256 (receipt diagnostic-log-archives.json).

Posledný merge zachoval aj dashboard atribúciu z5fe6004. Jeho celý163-testový repozitárový balík prešiel. Sedem debug logov (10 308 893 322 bajtov) je uložených v bezstratovom gzip (364 246 316 bajtov), [hash receipts](diagnostic-log-archives.json); na explorer ich najprv rozbaľ cez `gzip -dk` na pôvodnú cestu.
