# r1-20261107-121500z-r25 — Vliv zpoždění příkazů

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

Výsledek přežije 10/20 ms oproti základním 5 ms.

Přesné původní znění a kritérium úspěchu jsou v archivu; nové výsledky je zpětně nepřepisují.

## Mechanismus

Obchodní politika nebo její parametrická varianta. Přesný původní postup, zdroj a parametry jsou v archivu a zachycených zdrojích běhů. Chybějící doložená definice zůstává `unknown`.

## Podmínky a metriky

| Pole | Pravidlo |
| --- | --- |
| Historická data | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; podrobné původní hranice a prostředí jsou v archivu. |
| Společný nový dataset a okno | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, train `[8661,7200000000)` µs; validation/test se tímto auditem neotevírají. |
| Podmínky | Původní engine, prostředí, risk, účet a hranice se nepovažují automaticky za shodné s novou kohortou. Novou společnou konfiguraci určuje audit a konkrétní request nového běhu. |
| Metriky | Pro trading: PnL, delta vůči odpovídající kontrole, sampled drawdown, penalty, fills i objem, konečná/maximální pozice a runtime. Diagnostiky navíc nesou vlastní definici; nepoužitelné metriky jsou unknown nebo N/A. |
| Srovnatelnost | Shodný dataset, interval, engine, účet a prostředí jsou nutné; risk/quantity a diagnostické definice musí být explicitní. Train není unseen evidence. |

## Výsledky a závěr

<!-- train-eval-canonical:begin -->
Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.

Typ: `latency-stress`; kandidát: `N/A`; parametry `{}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../../research/experiment_alignment_20261107/risk-checks/20261107T133411022787Z-a47cb2b24790/r25.json) | N/A | N/A | N/A | N/A / N/A / N/A | N/A | N/A |
| EVAL | [completed](../../research/train_eval_20261107/risk-eval/20261107T135837269017Z-95d4a9c398db/r25.json) | N/A | N/A | N/A | N/A / N/A / N/A | N/A | N/A |

| Část | Latence ms | PnL | Penalty |
| --- | ---: | ---: | ---: |
| TRAIN | 5 | 2836 | 0 |
| TRAIN | 10 | 2813 | 0 |
| TRAIN | 20 | 2640 | 0 |
| TRAIN | 25 | 2260 | 0 |
| TRAIN | 50 | 1967 | 0 |
| EVAL | 5 | 1281 | 0 |
| EVAL | 10 | 1089 | 0 |
| EVAL | 20 | 1176 | 0 |
| EVAL | 25 | 784 | 0 |
| EVAL | 50 | 445 | 0 |

Obě pevná okna byla skutečně vyhodnocena; analytické metriky jsou v odkazovaných receipts. N/A v tradingových sloupcích neznamená nulové PnL.

- Intentional treatment differences; not pooled with common 5 ms strategy cohort. R32 is retrospective, not factorial attribution.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `87c49b3dc944d75b388b75c859210602cdb903623d63067b69f4ef3f870ac7bc`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Campaign experiment without a recorded delegate; coordinator model and effort assumed.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../../research/experiment_alignment_20261107/risk-checks/20261107T133411022787Z-a47cb2b24790/plan.json) |
| Měření | [Hotovo](../../research/experiment_alignment_20261107/risk-checks/20261107T133411022787Z-a47cb2b24790/r25.json) |
| Vyhodnocení | [Hotovo](../../research/experiment_alignment_20261107/REPORT.cs.md) |
| Začlenění | [Začleněno](../../research/experiment_alignment_20261107/REPORT.cs.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
