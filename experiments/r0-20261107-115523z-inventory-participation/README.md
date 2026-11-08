# r0-20261107-115523z-inventory-participation

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T140411319974Z-09a12d27629e](../runs/20261107T140411319974Z-09a12d27629e/outcome.json) | r1-20261107-135300z-imported-replays-I078 | — | 362e8208 / train | Dokončeno | 6829 | 3608 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 56.9084 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140436353506Z-ab46c2e40d69](../runs/20261107T140436353506Z-ab46c2e40d69/outcome.json) | r1-20261107-135300z-imported-replays-I078 | — | 362e8208 / validation | Dokončeno | 2454 | 549 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 61.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140721634416Z-f0390d4b4f5e](../runs/20261107T140721634416Z-f0390d4b4f5e/outcome.json) | r1-20261107-135300z-imported-replays-I076 | — | 362e8208 / train | Dokončeno | 5773 | 1768 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 48.1084 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140746164859Z-b5909eca7f25](../runs/20261107T140746164859Z-b5909eca7f25/outcome.json) | r1-20261107-135300z-imported-replays-I076 | — | 362e8208 / validation | Dokončeno | 2454 | 549 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 61.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Importováno ze zachovaných Git objektů bez změny původních větví. Vybraná verze: `b4bddcb49484a7be420e79ad054beb7d9eeb32d6` z `refs/remotes/origin/experiments/finalization-09-12-20261107`; výběr podle nejnovějšího timestampu commitu, všechny ostatní verze zachovány.

## Hypotéza

Participation/size skew lowers adding-side exposure and improves net PnL; soft25/50/75 train-only choice.

Přesné původní kritérium a původní závěry: [nezměněný archiv](archive/20261107-before-train-eval.md).

## Mechanismus

Typ: `strategy`. Zdrojové varianty, závislosti, parametry a fit/test entrypointy jsou v [konkrétním manifestu](../../research/train_eval_20261107/imports/r0-20261107-115523z-inventory-participation/manifest.json). Historická implementace není automaticky potvrzený predikční signál.

## Podmínky a metriky

Společný Round 1 dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; train `[8661,7200000000)` µs, eval/validation `[7200000000,9600000000)` µs. Fit, scaling a výběr parametrů pouze na train; vyhodnocení zmrazeného artefaktu na eval. Přímo autorizované vyhodnocení všech metod nahrazuje dřívější limit12 eval konfigurací. Test `[9600000000,11999999026)` µs se neotevírá.

Trading: stejný nativní engine a společné účetnictví; PnL, drawdown, penalty, fills/matche/lots, pozice, runtime a explicitní risk. Predikce navíc vyžaduje label/horizont, počty, missing/purge a naivní baseline. Technické kontroly nemají smyšlený obchodní PnL. Oracle se označuje jako nekauzální reference; nepovažuje se za strategii.

## Výsledky a závěr

<!-- train-eval-canonical:begin -->
Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.

Typ: `strategy`; kandidát: `r1-20261107-135300z-imported-replays-I076`; parametry `{}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../runs/20261107T140721634416Z-f0390d4b4f5e/outcome.json) | 5773 | 1768 | 0 | 22222 / 22222 / 22222 | 24 | 22.4268 |
| EVAL | [completed](../runs/20261107T140746164859Z-b5909eca7f25/outcome.json) | 2454 | 549 | 0 | 7388 / 7388 / 7388 | 18 | 14.0036 |

Naměřený PnL TRAIN **5773**, EVAL **2454**. Jde o různě dlouhá pevná okna; absolutní PnL mezi okny neurčuje zlepšení strategie. Žádné doladění na EVAL.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Souběžný report z remote main před sloučením](archive/20261107-remote-before-train-eval-merge.md); zachován v původním znění.

- [Původní report](archive/20261107-before-train-eval.md); SHA-256 `2081211aa75bfb25e540378f579a30d43da0c8ee05553ba208d3d4d88e9f0132`.
- Všechny další zachované verze jsou v `archive/version-<git-blob>.md`.
- [Přesné importované zdroje, konfigurace a původ](../../research/train_eval_20261107/imports/r0-20261107-115523z-inventory-participation/manifest.json).
- [Všechny importované metody](../../research/train_eval_20261107/imports/runnable-inventory.json).
- Relativní cesty uvnitř přesných archivů se vztahují k původnímu adresáři experimentu.
