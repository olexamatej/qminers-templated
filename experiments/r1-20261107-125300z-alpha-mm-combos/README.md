# r1-20261107-125300z-alpha-mm-combos — Market making s predikcí ceny a kombinace

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T125746134765Z-f43ec054b9aa](../runs/20261107T125746134765Z-f43ec054b9aa/outcome.json) | r1-20261107-125300z-alpha-mm-combos-C123 | — | 362e8208 / train | Dokončeno | 120936 | 1018 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1007.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125746134776Z-0f40e9192f74](../runs/20261107T125746134776Z-0f40e9192f74/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A2 | — | 362e8208 / train | Dokončeno | 248473 | 1017 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2070.61 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125746134885Z-5c08d7728d52](../runs/20261107T125746134885Z-5c08d7728d52/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A0 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2048.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125746135253Z-a9f243d9b0aa](../runs/20261107T125746135253Z-a9f243d9b0aa/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A1 | — | 362e8208 / train | Dokončeno | 208096 | 1131 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1734.14 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125746135798Z-49f6b63ad270](../runs/20261107T125746135798Z-49f6b63ad270/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A3 | — | 362e8208 / train | Dokončeno | 182801 | 679 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1523.34 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125746137134Z-02903c017e20](../runs/20261107T125746137134Z-02903c017e20/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A4 | — | 362e8208 / train | Dokončeno | 246122 | 1119 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2051.02 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125746137835Z-53d7468a5387](../runs/20261107T125746137835Z-53d7468a5387/outcome.json) | r1-20261107-125300z-alpha-mm-combos-C12 | — | 362e8208 / train | Dokončeno | 174034 | 1104 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1450.29 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125746138017Z-aa97968173c4](../runs/20261107T125746138017Z-aa97968173c4/outcome.json) | r1-20261107-125300z-alpha-mm-combos-C1234 | — | 362e8208 / train | Dokončeno | 121247 | 1018 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1010.39 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T130010827129Z-f48e9d4fcb81](../runs/20261107T130010827129Z-f48e9d4fcb81/outcome.json) | r1-20261107-125300z-alpha-mm-combos-P03 | — | 362e8208 / train | Dokončeno | 225693 | 951 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1880.78 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T130010827212Z-a50a817351f2](../runs/20261107T130010827212Z-a50a817351f2/outcome.json) | r1-20261107-125300z-alpha-mm-combos-P05 | — | 362e8208 / train | Dokončeno | 248473 | 1017 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2070.61 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T130010827791Z-30a022ebeb3b](../runs/20261107T130010827791Z-30a022ebeb3b/outcome.json) | r1-20261107-125300z-alpha-mm-combos-P10 | — | 362e8208 / train | Dokončeno | 246181 | 1041 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2051.51 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T130010828596Z-1806a587c40d](../runs/20261107T130010828596Z-1806a587c40d/outcome.json) | r1-20261107-125300z-alpha-mm-combos-F05 | — | 362e8208 / train | Dokončeno | 188125 | 1422 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1567.71 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T130010829022Z-60e73184540f](../runs/20261107T130010829022Z-60e73184540f/outcome.json) | r1-20261107-125300z-alpha-mm-combos-P07 | — | 362e8208 / train | Dokončeno | 246366 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2053.05 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T130010829646Z-b6f402401872](../runs/20261107T130010829646Z-b6f402401872/outcome.json) | r1-20261107-125300z-alpha-mm-combos-R05 | — | 362e8208 / train | Dokončeno | 213140 | 1305 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1776.17 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T131215916157Z-8d575f266205](../runs/20261107T131215916157Z-8d575f266205/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A2 | — | 362e8208 / validation | Dokončeno | 88123 | 678 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2203.07 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140510300495Z-ae1e8c676aac](../runs/20261107T140510300495Z-ae1e8c676aac/outcome.json) | r1-20261107-135300z-imported-replays-I117 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2048.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140608169470Z-3c2f83fdae44](../runs/20261107T140608169470Z-3c2f83fdae44/outcome.json) | r1-20261107-135300z-imported-replays-I117 | — | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2209.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140614039229Z-c0773f6d78b9](../runs/20261107T140614039229Z-c0773f6d78b9/outcome.json) | r1-20261107-135300z-imported-replays-I119 | — | 362e8208 / train | Dokončeno | 248473 | 1017 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2070.61 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140702650287Z-467f1d514a1c](../runs/20261107T140702650287Z-467f1d514a1c/outcome.json) | r1-20261107-135300z-imported-replays-I119 | — | 362e8208 / validation | Dokončeno | 88123 | 678 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2203.07 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Importováno ze zachovaných Git objektů bez změny původních větví. Vybraná verze: `9ce05c3a6a1259fb88c65a533f4150af4cfd631d` z `refs/remotes/origin/main`; výběr podle nejnovějšího timestampu commitu, všechny ostatní verze zachovány.

## Hypotéza

**Pokud C001 maker použije kauzální predikci mid za 1 s k posunu kotací, stažení ohrožené strany nebo k IOC výstupu z pozice, pak na posledních 40 min train (mimo fit predikce) vydělá víc než C001 se stejným risk capem ±100, protože se vyhne fillům těsně před nepříznivým pohybem.**

Přesné původní kritérium a původní závěry: [nezměněný archiv](archive/20261107-before-train-eval.md).

## Mechanismus

Typ: `strategy`. Zdrojové varianty, závislosti, parametry a fit/test entrypointy jsou v [konkrétním manifestu](../../research/train_eval_20261107/imports/r1-20261107-125300z-alpha-mm-combos/manifest.json). Historická implementace není automaticky potvrzený predikční signál.

## Podmínky a metriky

Společný Round 1 dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; train `[8661,7200000000)` µs, eval/validation `[7200000000,9600000000)` µs. Fit, scaling a výběr parametrů pouze na train; vyhodnocení zmrazeného artefaktu na eval. Přímo autorizované vyhodnocení všech metod nahrazuje dřívější limit12 eval konfigurací. Test `[9600000000,11999999026)` µs se neotevírá.

Trading: stejný nativní engine a společné účetnictví; PnL, drawdown, penalty, fills/matche/lots, pozice, runtime a explicitní risk. Predikce navíc vyžaduje label/horizont, počty, missing/purge a naivní baseline. Technické kontroly nemají smyšlený obchodní PnL. Oracle se označuje jako nekauzální reference; nepovažuje se za strategii.

## Výsledky a závěr

<!-- train-eval-canonical:begin -->
Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.

Typ: `strategy`; kandidát: `r1-20261107-135300z-imported-replays-I117`; parametry `{}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../runs/20261107T140510300495Z-ae1e8c676aac/outcome.json) | 245851 | 899 | 0 | 17800 / 29853 / 1571277 | 49 | 56.035 |
| EVAL | [completed](../runs/20261107T140608169470Z-3c2f83fdae44/outcome.json) | 88384 | 697 | 0 | 5956 / 9939 / 528506 | -100 | 21.7757 |

Naměřený PnL TRAIN **245851**, EVAL **88384**. Jde o různě dlouhá pevná okna; absolutní PnL mezi okny neurčuje zlepšení strategie. Žádné doladění na EVAL.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Souběžný report z remote main před sloučením](archive/20261107-remote-before-train-eval-merge.md); zachován v původním znění.

- [Původní report](archive/20261107-before-train-eval.md); SHA-256 `566fd13b7e4925b2f2fb15e82a5b3706d7438bc8ccb686233b036492b738c440`.
- Všechny další zachované verze jsou v `archive/version-<git-blob>.md`.
- [Přesné importované zdroje, konfigurace a původ](../../research/train_eval_20261107/imports/r1-20261107-125300z-alpha-mm-combos/manifest.json).
- [Všechny importované metody](../../research/train_eval_20261107/imports/runnable-inventory.json).
- Relativní cesty uvnitř přesných archivů se vztahují k původnímu adresáři experimentu.
