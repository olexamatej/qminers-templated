# r0-20261107-112900z-tracker-smoke — průchod evidencí bez obchodování

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

Prázdná strategie musí na každém ze tří zamknutých bloků skončit bez obchodů a s nulovou cash, inventory, penalty a PnL. Kritérium: všechny běhy `completed`, uvedené hodnoty i počet vlastních fillů přesně 0; zachovaný parent řetězec a totožné zachycené zdroje/data. Cíl není predikce ani zisková strategie, netunujeme žádný parametr.

Přesné původní znění a kritérium úspěchu jsou v archivu; nové výsledky je zpětně nepřepisují.

## Mechanismus

Samostatná analýza; viz původní předregistrace. Přesný původní postup, zdroj a parametry jsou v archivu a zachycených zdrojích běhů. Chybějící doložená definice zůstává `unknown`.

## Podmínky a metriky

| Pole | Pravidlo |
| --- | --- |
| Historická data | Historický `dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08`; není Round 1. |
| Společný nový dataset a okno | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, train `[8661,7200000000)` µs; validation/test se tímto auditem neotevírají. |
| Podmínky | Původní engine, prostředí, risk, účet a hranice se nepovažují automaticky za shodné s novou kohortou. Novou společnou konfiguraci určuje audit a konkrétní request nového běhu. |
| Metriky | Pro trading: PnL, delta vůči odpovídající kontrole, sampled drawdown, penalty, fills i objem, konečná/maximální pozice a runtime. Diagnostiky navíc nesou vlastní definici; nepoužitelné metriky jsou unknown nebo N/A. |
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
- SHA-256 archivovaných bajtů: `46b42f1f36b3922238aabfd344de4d8df8b486a75efe9ac2c6ed9bed6a43a663`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Report names Codex as author; model and effort assumed from the later campaign.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T113303592051Z-7254ee725782](../runs/20261107T113303592051Z-7254ee725782/outcome.json) | r0-tracker-smoke-C001 | — | dd4e00e2 / train | Dokončeno | 0 | 0 | 0 |
| [20261107T113331338003Z-b3c6a6ecd6aa](../runs/20261107T113331338003Z-b3c6a6ecd6aa/outcome.json) | r0-tracker-smoke-C001 | — | dd4e00e2 / validation | Dokončeno | 0 | 0 | 0 |
| [20261107T113400378375Z-42d66bd98399](../runs/20261107T113400378375Z-42d66bd98399/outcome.json) | r0-tracker-smoke-C001 | — | dd4e00e2 / check | Dokončeno | 0 | 0 | 0 |
| [20261107T132848833821Z-654d9030eca3](../runs/20261107T132848833821Z-654d9030eca3/outcome.json) | r1-20261107-132300z-alignment-A001 | — | 362e8208 / train | Dokončeno | 0 | 0 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
