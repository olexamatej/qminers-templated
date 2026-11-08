# Jednotná reprodukce a audit experimentů

## Hypotéza

Existující politiky lze reprodukovat na jediném Round 1 train se stejným enginem, účetnictvím a metrikami. Kritérium: všechny proveditelné politiky mají zachycené vstupy, dokončený běh a strict compare se stejnou cohort. Změny risku jsou explicitní, nikoli signal-only srovnání. Nejde o novou hypotézu ziskovosti.

## Mechanismus

Zmrazení existujících konfigurací, deduplikace přes zdroj/parametry/seed a nový nativní train replay. Žádný nový tuning.

## Podmínky a metriky

[Předem zmrazený společný protokol](../../research/experiment_alignment_20261107/PROTOCOL.cs.md); všechny metriky a rozdíly risku jsou v [úplném auditu](../../research/experiment_alignment_20261107/REPORT.cs.md).

## Výsledky a závěr

<!-- train-eval-canonical:begin -->
Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.

Typ: `aggregate-audit`; kandidát: `r1-20261107-132300z-alignment-A018`; parametry `{}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../../research/experiment_alignment_20261107/results.json) | N/A | N/A | N/A | N/A / N/A / N/A | N/A | N/A |
| EVAL | [completed](../../research/train_eval_20261107/existing-cohort-eval.json) | N/A | N/A | N/A | N/A / N/A / N/A | N/A | N/A |

Obě pevná okna byla skutečně vyhodnocena; analytické metriky jsou v odkazovaných receipts. N/A v tradingových sloupcích neznamená nulové PnL.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Souběžný report z remote main před sloučením](archive/20261107-remote-before-train-eval-merge.md); zachován v původním znění.

[Zmrazené vstupy a aliasy](../../research/experiment_alignment_20261107/plan.json) · [Původní reporty a archivní hashe](../../research/experiment_alignment_20261107/report-audit.json) · [Původních sedm kohort](../../research/experiment_alignment_20261107/run-audit.json).

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T132952500775Z-45ba715ee94f](../runs/20261107T132952500775Z-45ba715ee94f/outcome.json) | r1-20261107-132300z-alignment-A021 | — | 362e8208 / train | Dokončeno | 8297 | 212 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 69.1417 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132958105785Z-860ffc2d38eb](../runs/20261107T132958105785Z-860ffc2d38eb/outcome.json) | r1-20261107-132300z-alignment-A022 | — | 362e8208 / train | Dokončeno | 178899 | 604 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1490.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132959004155Z-7720d45cd1b5](../runs/20261107T132959004155Z-7720d45cd1b5/outcome.json) | r1-20261107-132300z-alignment-A023 | — | 362e8208 / train | Dokončeno | 2340 | 3360 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 19.5 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T133000639356Z-9093b6b343bb](../runs/20261107T133000639356Z-9093b6b343bb/outcome.json) | r1-20261107-132300z-alignment-A024 | — | 362e8208 / train | Dokončeno | -410 | 410 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | -3.41667 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T133005855650Z-e73127a1a0c7](../runs/20261107T133005855650Z-e73127a1a0c7/outcome.json) | r1-20261107-132300z-alignment-A025 | — | 362e8208 / train | Dokončeno | 154944 | 922 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1291.2 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134843636423Z-c9045d42850c](../runs/20261107T134843636423Z-c9045d42850c/outcome.json) | r1-20261107-132300z-alignment-A021 | — | 362e8208 / validation | Dokončeno | 2395 | 177 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 59.875 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134843941802Z-4af45d5de6f7](../runs/20261107T134843941802Z-4af45d5de6f7/outcome.json) | r1-20261107-132300z-alignment-A022 | — | 362e8208 / validation | Dokončeno | 65295 | 455 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 1632.38 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134843961699Z-5c4f7d237170](../runs/20261107T134843961699Z-5c4f7d237170/outcome.json) | r1-20261107-132300z-alignment-A023 | — | 362e8208 / validation | Dokončeno | 0 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134844729581Z-58425dcda9e1](../runs/20261107T134844729581Z-58425dcda9e1/outcome.json) | r1-20261107-132300z-alignment-A024 | — | 362e8208 / validation | Dokončeno | -93 | 93 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | -2.325 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134855048052Z-24794e628c89](../runs/20261107T134855048052Z-24794e628c89/outcome.json) | r1-20261107-132300z-alignment-A025 | — | 362e8208 / validation | Dokončeno | 57790 | 803 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 1444.75 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
