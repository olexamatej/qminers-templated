# r1-20261107-121500z-t17 — Strategie bez obchodů

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

Prázdná strategie dává nulový účet.

Přesné původní znění a kritérium úspěchu jsou v archivu; nové výsledky je zpětně nepřepisují.

## Mechanismus

Technická kontrola nebo kontrolní baseline. Přesný původní postup, zdroj a parametry jsou v archivu a zachycených zdrojích běhů. Chybějící doložená definice zůstává `unknown`.

## Podmínky a metriky

| Pole | Pravidlo |
| --- | --- |
| Historická data | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; podrobné původní hranice a prostředí jsou v archivu. |
| Společný nový dataset a okno | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, train `[8661,7200000000)` µs; validation/test se tímto auditem neotevírají. |
| Podmínky | Původní engine, prostředí, risk, účet a hranice se nepovažují automaticky za shodné s novou kohortou. Novou společnou konfiguraci určuje audit a konkrétní request nového běhu. |
| Metriky | Výsledky řízených kontrol a účetních identit; u nulové baseline navíc nulový účet. Technický PASS není tradingová výhoda. |
| Srovnatelnost | Shodný dataset, interval, engine, účet a prostředí jsou nutné; risk/quantity a diagnostické definice musí být explicitní. Train není unseen evidence. |

## Výsledky a závěr

<!-- alignment-evidence:begin -->
Aktuální společné vyhodnocení 7. 11. 2026; původní hypotéza a všechny historické výsledky zůstávají v nezměněném archivu.

Nově dokončeno **1** zmrazených konfigurací na společném nativním Round 1 train; všechny requesty jsou train/!final a strict compare přijal společný kontext.

| Konfigurace / původní označení | Nový run | PnL | Δ no-trade | Δ T18 | DD sampled | Penalty | Fills ID / matche / lots | PnL/lot | Koncová I | abs(I) q50 / q68 / q95 / q99.7 | Cash / terminal sweep | Cykly | Runtime s / exit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A001** r0-tracker-smoke-C001, T17 C001, T17 C002, INVENTORY-MM-AUDIT C000 | [20261107T132848833821Z-654d9030eca3](../runs/20261107T132848833821Z-654d9030eca3/outcome.json) | 0 | 0 | -2836 | 0 | 0 | 0 / 0 / 0 | N/A | 0 | 0 / 0 / 0 / 0 | 0 / 0 | 0 | 12.710 / 0 |

Přesné efektivní parametry a risk: [neměnný plán včetně aliasů](../../research/experiment_alignment_20261107/plan.json). Rozdílné cap/size nejsou izolovaný signál.

Společné podmínky, definice metrik a omezení: [úplný audit](../../research/experiment_alignment_20261107/REPORT.cs.md). Train evidence není unseen výhoda, významnost ani nové povýšení.
<!-- alignment-evidence:end -->

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `7d2e2d6241eb29d8a21477dab1e7b6e139478fb282de4c800d58e42e8ed628a2`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-luna · xhigh. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](../../research/experiment_alignment_20261107/results.json) |
| Vyhodnocení | [Hotovo](../../research/experiment_alignment_20261107/REPORT.cs.md) |
| Začlenění | [Začleněno](../../research/experiment_alignment_20261107/REPORT.cs.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T122828140921Z-bffc725b80ee](../runs/20261107T122828140921Z-bffc725b80ee/outcome.json) | r1-20261107-121500z-t17-C001 | — | 362e8208 / train | Dokončeno | 0 | 0 | 0 |
| [20261107T132627241843Z-b9dea84bf065](../runs/20261107T132627241843Z-b9dea84bf065/outcome.json) | r1-20261107-121500z-t17-C001 | — | 362e8208 / validation | Dokončeno | 0 | 0 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
