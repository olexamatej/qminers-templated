# r0-20261107-123500z-integration-artifacts

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T140458239745Z-93b4553554fe](../runs/20261107T140458239745Z-93b4553554fe/outcome.json) | r1-20261107-135300z-imported-replays-I111 | — | 362e8208 / train | Dokončeno | 2927 | 85 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 24.3917 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140458919720Z-05d484d7c6ba](../runs/20261107T140458919720Z-05d484d7c6ba/outcome.json) | r1-20261107-135300z-imported-replays-I093 | — | 362e8208 / train | Dokončeno | 3280 | 47 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 27.3334 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140601175842Z-a79ba349f408](../runs/20261107T140601175842Z-a79ba349f408/outcome.json) | r1-20261107-135300z-imported-replays-I111 | — | 362e8208 / validation | Dokončeno | 1054 | 55 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 26.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140612366058Z-a5bbe6364a6b](../runs/20261107T140612366058Z-a5bbe6364a6b/outcome.json) | r1-20261107-135300z-imported-replays-I093 | — | 362e8208 / validation | Dokončeno | 1113 | 31 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 27.825 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Importováno ze zachovaných Git objektů bez změny původních větví. Vybraná verze: `b4bddcb49484a7be420e79ad054beb7d9eeb32d6` z `refs/remotes/origin/experiments/finalization-09-12-20261107`; výběr podle nejnovějšího timestampu commitu, všechny ostatní verze zachovány.

## Hypotéza

Functional integration-artifacts can meet the handoff technical contract. Economic acceptance requires positive matched deltas on two preregistered future-data validation blocks and zero penalty. No promotion before that evidence.

Přesné původní kritérium a původní závěry: [nezměněný archiv](archive/20261107-before-train-eval.md).

## Mechanismus

Typ: `strategy`. Zdrojové varianty, závislosti, parametry a fit/test entrypointy jsou v [konkrétním manifestu](../../research/train_eval_20261107/imports/r0-20261107-123500z-integration-artifacts/manifest.json). Historická implementace není automaticky potvrzený predikční signál.

## Podmínky a metriky

Společný Round 1 dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; train `[8661,7200000000)` µs, eval/validation `[7200000000,9600000000)` µs. Fit, scaling a výběr parametrů pouze na train; vyhodnocení zmrazeného artefaktu na eval. Přímo autorizované vyhodnocení všech metod nahrazuje dřívější limit12 eval konfigurací. Test `[9600000000,11999999026)` µs se neotevírá.

Trading: stejný nativní engine a společné účetnictví; PnL, drawdown, penalty, fills/matche/lots, pozice, runtime a explicitní risk. Predikce navíc vyžaduje label/horizont, počty, missing/purge a naivní baseline. Technické kontroly nemají smyšlený obchodní PnL. Oracle se označuje jako nekauzální reference; nepovažuje se za strategii.

## Výsledky a závěr

<!-- train-eval-canonical:begin -->
Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.

Typ: `aggregate-source-artifacts`; kandidát: `r1-20261107-135300z-imported-replays-I093`; parametry `{}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../../research/train_eval_20261107/imports/import-verification.json) | N/A | N/A | N/A | N/A / N/A / N/A | N/A | N/A |
| EVAL | [completed](../../research/train_eval_20261107/imports/import-verification.json) | N/A | N/A | N/A | N/A / N/A / N/A | N/A | N/A |

Obě pevná okna byla skutečně vyhodnocena; analytické metriky jsou v odkazovaných receipts. N/A v tradingových sloupcích neznamená nulové PnL.

- Source integration receipt; economic results belong to the named GLFT/QAS/linear/MLOFI reports, not an independent strategy.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Souběžný report z remote main před sloučením](archive/20261107-remote-before-train-eval-merge.md); zachován v původním znění.

- [Původní report](archive/20261107-before-train-eval.md); SHA-256 `f69e755a98b96d423050ba860d7a0ae18e2a09156b3f6b0a082b6b9c73b95568`.
- Všechny další zachované verze jsou v `archive/version-<git-blob>.md`.
- [Přesné importované zdroje, konfigurace a původ](../../research/train_eval_20261107/imports/r0-20261107-123500z-integration-artifacts/manifest.json).
- [Všechny importované metody](../../research/train_eval_20261107/imports/runnable-inventory.json).
- Relativní cesty uvnitř přesných archivů se vztahují k původnímu adresáři experimentu.
