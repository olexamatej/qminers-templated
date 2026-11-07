# r1-20261107-121500z-d01 — Původ a identita dat

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

Ověřit zdroj, round, CSV hash, překryv a dosavadní přístupy.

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

Původní metadata a hranice zachovány; tato kontrola není ekonomické měření.

Důkaz: [ROUND1_SPLITS.cs.md](../ROUND1_SPLITS.cs.md).

Historický full-Round1 přístup z c7aeb3f je nyní doložen shodným hash datasetu a posledním zpracovaným časem na konci celé pásky; původní prohlášení uninspected není týmovou unseen garancí. Audit nečetl ekonomické výsledky testu. Důkaz: [audit historické expozice](../../research/experiment_alignment_20261107/EXPOSURE_AUDIT.cs.md) a [metadata/source receipt](../../research/experiment_alignment_20261107/exposure-audit.json).

Společné podmínky, definice metrik a omezení: [úplný audit](../../research/experiment_alignment_20261107/REPORT.cs.md). Train evidence není unseen výhoda, významnost ani nové povýšení.
<!-- alignment-evidence:end -->

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `ddd5bb7437b5faa31e29aa332aecb3777f59501214fda5935fd30ffecbcf87ec`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Campaign experiment without a recorded delegate; coordinator model and effort assumed.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../ROUND1_SPLITS.cs.md) |
| Měření | [Hotovo](../ROUND1_SPLITS.cs.md) |
| Vyhodnocení | [Hotovo](../ROUND1_SPLITS.cs.md) |
| Začlenění | [Začleněno](../ROUND1_SPLITS.cs.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
