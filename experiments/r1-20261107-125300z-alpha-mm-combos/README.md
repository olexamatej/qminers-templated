# r1-20261107-125300z-alpha-mm-combos — Market making s predikcí ceny a kombinace

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T140510300495Z-ae1e8c676aac](../runs/20261107T140510300495Z-ae1e8c676aac/outcome.json) | r1-20261107-135300z-imported-replays-I117 | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T140608169470Z-3c2f83fdae44](../runs/20261107T140608169470Z-3c2f83fdae44/outcome.json) | r1-20261107-135300z-imported-replays-I117 | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 |
| [20261107T140614039229Z-c0773f6d78b9](../runs/20261107T140614039229Z-c0773f6d78b9/outcome.json) | r1-20261107-135300z-imported-replays-I119 | 362e8208 / train | Dokončeno | 248473 | 1017 | 0 |
| [20261107T140702650287Z-467f1d514a1c](../runs/20261107T140702650287Z-467f1d514a1c/outcome.json) | r1-20261107-135300z-imported-replays-I119 | 362e8208 / validation | Dokončeno | 88123 | 678 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

- [Původní report](archive/20261107-before-train-eval.md); SHA-256 `566fd13b7e4925b2f2fb15e82a5b3706d7438bc8ccb686233b036492b738c440`.
- Všechny další zachované verze jsou v `archive/version-<git-blob>.md`.
- [Přesné importované zdroje, konfigurace a původ](../../research/train_eval_20261107/imports/r1-20261107-125300z-alpha-mm-combos/manifest.json).
- [Všechny importované metody](../../research/train_eval_20261107/imports/runnable-inventory.json).
- Relativní cesty uvnitř přesných archivů se vztahují k původnímu adresáři experimentu.
