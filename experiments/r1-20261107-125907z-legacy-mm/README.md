# Legacy market maker versus current replenishment on Round 1 train

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

The current capacity-replenishing policy earns more train PnL than the original single-order policy by placing newly available same-side capacity without canceling incumbent orders. Both reserve pending and canceling exposure and use the same ±100 inventory cap, zero skew, half-tick edge, and one-tick price improvement.

Přesné původní znění a kritérium úspěchu jsou v archivu; nové výsledky je zpětně nepřepisují.

## Mechanismus

Samostatná analýza; viz původní předregistrace. Přesný původní postup, zdroj a parametry jsou v archivu a zachycených zdrojích běhů. Chybějící doložená definice zůstává `unknown`.

## Podmínky a metriky

| Pole | Pravidlo |
| --- | --- |
| Historická data | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; podrobné původní hranice a prostředí jsou v archivu. |
| Společný nový dataset a okno | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, train `[8661,7200000000)` µs; validation/test se tímto auditem neotevírají. |
| Podmínky | Původní engine, prostředí, risk, účet a hranice se nepovažují automaticky za shodné s novou kohortou. Novou společnou konfiguraci určuje audit a konkrétní request nového běhu. |
| Metriky | Pro trading: PnL, delta vůči odpovídající kontrole, sampled drawdown, penalty, fills i objem, konečná/maximální pozice a runtime. Diagnostiky navíc nesou vlastní definici; nepoužitelné metriky jsou unknown nebo N/A. |
| Srovnatelnost | Shodný dataset, interval, engine, účet a prostředí jsou nutné; risk/quantity a diagnostické definice musí být explicitní. Train není unseen evidence. |

## Výsledky a závěr

<!-- alignment-evidence:begin -->
Aktuální společné vyhodnocení 7. 11. 2026; původní hypotéza a všechny historické výsledky zůstávají v nezměněném archivu.

Nově dokončeno **2** zmrazených konfigurací na společném nativním Round 1 train; všechny requesty jsou train/!final a strict compare přijal společný kontext.

| Konfigurace / původní označení | Nový run | PnL | Δ no-trade | Δ T18 | DD sampled | Penalty | Fills ID / matche / lots | PnL/lot | Koncová I | abs(I) q50 / q68 / q95 / q99.7 | Cash / terminal sweep | Cykly | Runtime s / exit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A018** MM-CAPACITY C005, strategies/inventory_market_maker.py, experiments/r1-20261107-125907z-legacy-mm/current.py | [20261107T132944192393Z-3ba9500b369c](../runs/20261107T132944192393Z-3ba9500b369c/outcome.json) | 245851 | 245851 | 243015 | 899 | 0 | 17800 / 29853 / 1571277 | 0.156466 | 49 | 97 / 100 / 100 / 100 | -246697 / 492548 | 8133 | 22.784 / 0 |
| **A025** experiments/r1-20261107-125907z-legacy-mm/original.py | [20261107T133005855650Z-e73127a1a0c7](../runs/20261107T133005855650Z-e73127a1a0c7/outcome.json) | 154944 | 154944 | 152108 | 922 | 0 | 16212 / 25430 / 1153760 | 0.134295 | 0 | 49 / 84 / 100 / 100 | 154944 / 0 | 7192 | 19.733 / 0 |

Přesné efektivní parametry a risk: [neměnný plán včetně aliasů](../../research/experiment_alignment_20261107/plan.json). Rozdílné cap/size nejsou izolovaný signál.

Společné podmínky, definice metrik a omezení: [úplný audit](../../research/experiment_alignment_20261107/REPORT.cs.md). Train evidence není unseen výhoda, významnost ani nové povýšení.
<!-- alignment-evidence:end -->

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `366444c586f996efefea2d2d3e1ec734e51ae8e5b2185580d9e279091d0bcc95`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Report names LufyCZ + Codex; model and effort assumed.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
