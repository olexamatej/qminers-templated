# r1-20261107-125300z-ridge-mid-signal — Kauzální ridge predikce mid z L1/L3 knihy a toku

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Importováno ze zachovaných Git objektů bez změny původních větví. Vybraná verze: `9ce05c3a6a1259fb88c65a533f4150af4cfd631d` z `refs/remotes/origin/main`; výběr podle nejnovějšího timestampu commitu, všechny ostatní verze zachovány.

## Hypotéza

**Pokud lineární ridge model z kauzálních příznaků knihy a toku předpovídá změnu mid za h, pak na pozdějším bloku train dosáhne out-of-sample R² > 0 a vyšší korelace než samotné `qi1`, protože OFI, multi-level imbalance a tok nesou informaci nad rámec L1 imbalance.**

Přesné původní kritérium a původní závěry: [nezměněný archiv](archive/20261107-before-train-eval.md).

## Mechanismus

Typ: `prediction-analysis`. Zdrojové varianty, závislosti, parametry a fit/test entrypointy jsou v [konkrétním manifestu](../../research/train_eval_20261107/imports/r1-20261107-125300z-ridge-mid-signal/manifest.json). Historická implementace není automaticky potvrzený predikční signál.

## Podmínky a metriky

Společný Round 1 dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; train `[8661,7200000000)` µs, eval/validation `[7200000000,9600000000)` µs. Fit, scaling a výběr parametrů pouze na train; vyhodnocení zmrazeného artefaktu na eval. Přímo autorizované vyhodnocení všech metod nahrazuje dřívější limit12 eval konfigurací. Test `[9600000000,11999999026)` µs se neotevírá.

Trading: stejný nativní engine a společné účetnictví; PnL, drawdown, penalty, fills/matche/lots, pozice, runtime a explicitní risk. Predikce navíc vyžaduje label/horizont, počty, missing/purge a naivní baseline. Technické kontroly nemají smyšlený obchodní PnL. Oracle se označuje jako nekauzální reference; nepovažuje se za strategii.

## Výsledky a závěr

<!-- train-eval-canonical:begin -->
Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.

Typ: `prediction-model`; kandidát: `N/A`; parametry `{}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../../research/train_eval_20261107/ml-results.json) | N/A | N/A | N/A | N/A / N/A / N/A | N/A | N/A |
| EVAL | [completed](../../research/train_eval_20261107/ml-results.json) | N/A | N/A | N/A | N/A / N/A / N/A | N/A | N/A |

| Horizont µs | MSE TRAIN / EVAL | R² TRAIN / EVAL | QI MSE EVAL |
| ---: | --- | --- | ---: |
| 200000 | 0.140544 / 0.138224 | 0.172768 / 0.166772 | 0.143975 |
| 1000000 | 0.78256 / 0.744679 | 0.101632 / 0.0900788 | 0.766385 |
| 5000000 | 4.31361 / 3.76423 | 0.0218075 / 0.00594261 | 3.75708 |

- Adapt record.py to bounded train/eval feed; fit scalers/ridge only train, score frozen coefficients on eval; current fit.py assumes internal80min split.
- Fresh TRAIN-only fit, frozen EVAL; TRAIN scores are in-sample. Prediction MSE/R²/correlation against QI and zero baselines; no trading PnL. Original historical fits retained separately.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Souběžný report z remote main před sloučením](archive/20261107-remote-before-train-eval-merge.md); zachován v původním znění.

- [Původní report](archive/20261107-before-train-eval.md); SHA-256 `9c848a6ca4fdf7d8a49d165b02f9c0c96f2d9ba5e04a511d4a41b1625e7ee557`.
- Všechny další zachované verze jsou v `archive/version-<git-blob>.md`.
- [Přesné importované zdroje, konfigurace a původ](../../research/train_eval_20261107/imports/r1-20261107-125300z-ridge-mid-signal/manifest.json).
- [Všechny importované metody](../../research/train_eval_20261107/imports/runnable-inventory.json).
- Relativní cesty uvnitř přesných archivů se vztahují k původnímu adresáři experimentu.
