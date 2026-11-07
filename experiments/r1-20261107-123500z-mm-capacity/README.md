# r1-20261107-123500z-mm-capacity — market maker using the full inventory budget

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

**If market_maker quotes 95 lots with a second level, `soft_limit` 80 and `inventory_skew` 0.01 (C004), then its Round 1 train PnL is at least 1.3× that of its previous defaults (C003: 60 lots, 1 level, `soft_limit` 50, skew 0.05), with no penalty. Passive fills earn a roughly constant edge per lot, and the binding constraint is the worst-case inventory cap.**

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

Nově dokončeno **3** zmrazených konfigurací na společném nativním Round 1 train; všechny requesty jsou train/!final a strict compare přijal společný kontext.

| Konfigurace / původní označení | Nový run | PnL | Δ no-trade | Δ T18 | DD sampled | Penalty | Fills ID / matche / lots | PnL/lot | Koncová I | abs(I) q50 / q68 / q95 / q99.7 | Cash / terminal sweep | Cykly | Runtime s / exit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A016** MM-CAPACITY C001, MM-CAPACITY C003 | [20261107T132926978515Z-d59dc4308f35](../runs/20261107T132926978515Z-d59dc4308f35/outcome.json) | 122225 | 122225 | 119389 | 306 | 0 | 11156 / 14107 / 593253 | 0.206025 | 11 | 26 / 37 / 56 / 83 | 11653 / 110572 | 9057 | 31.873 / 0 |
| **A017** MM-CAPACITY C002, MM-CAPACITY C004 | [20261107T132937288320Z-c3c5b3f016b0](../runs/20261107T132937288320Z-c3c5b3f016b0/outcome.json) | 178899 | 178899 | 176063 | 604 | 0 | 13043 / 18197 / 885186 | 0.202103 | 0 | 37 / 57 / 95 / 95 | 178899 / 0 | 7325 | 35.590 / 0 |
| **A018** MM-CAPACITY C005, strategies/inventory_market_maker.py, experiments/r1-20261107-125907z-legacy-mm/current.py | [20261107T132944192393Z-3ba9500b369c](../runs/20261107T132944192393Z-3ba9500b369c/outcome.json) | 245851 | 245851 | 243015 | 899 | 0 | 17800 / 29853 / 1571277 | 0.156466 | 49 | 97 / 100 / 100 / 100 | -246697 / 492548 | 8133 | 22.784 / 0 |

Přesné efektivní parametry a risk: [neměnný plán včetně aliasů](../../research/experiment_alignment_20261107/plan.json). Rozdílné cap/size nejsou izolovaný signál.

Společné podmínky, definice metrik a omezení: [úplný audit](../../research/experiment_alignment_20261107/REPORT.cs.md). Train evidence není unseen výhoda, významnost ani nové povýšení.
<!-- alignment-evidence:end -->

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `ea4e3ff1cee9e84a294753f77cc6547c756156a51ba8f889465a4fde9b756358`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T125429496274Z-0a0eb06d4931](../runs/20261107T125429496274Z-0a0eb06d4931/outcome.json) | r1-20261107-123500z-mm-capacity-C005 | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T125429535155Z-4b20207f4133](../runs/20261107T125429535155Z-4b20207f4133/outcome.json) | r1-20261107-123500z-mm-capacity-C003 | 362e8208 / train | Dokončeno | 122225 | 306 | 0 |
| [20261107T125429712453Z-06074daafa96](../runs/20261107T125429712453Z-06074daafa96/outcome.json) | r1-20261107-123500z-mm-capacity-C004 | 362e8208 / train | Dokončeno | 178899 | 604 | 0 |
| [20261107T132926978515Z-d59dc4308f35](../runs/20261107T132926978515Z-d59dc4308f35/outcome.json) | r1-20261107-132300z-alignment-A016 | 362e8208 / train | Dokončeno | 122225 | 306 | 0 |
| [20261107T132937288320Z-c3c5b3f016b0](../runs/20261107T132937288320Z-c3c5b3f016b0/outcome.json) | r1-20261107-132300z-alignment-A017 | 362e8208 / train | Dokončeno | 178899 | 604 | 0 |
| [20261107T132944192393Z-3ba9500b369c](../runs/20261107T132944192393Z-3ba9500b369c/outcome.json) | r1-20261107-132300z-alignment-A018 | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T134827617031Z-7b74c763e393](../runs/20261107T134827617031Z-7b74c763e393/outcome.json) | r1-20261107-132300z-alignment-A016 | 362e8208 / validation | Dokončeno | 41873 | 296 | 0 |
| [20261107T134837857866Z-063f34f92e9a](../runs/20261107T134837857866Z-063f34f92e9a/outcome.json) | r1-20261107-132300z-alignment-A017 | 362e8208 / validation | Dokončeno | 65295 | 455 | 0 |
| [20261107T134839251792Z-42cb8b6dfdbc](../runs/20261107T134839251792Z-42cb8b6dfdbc/outcome.json) | r1-20261107-132300z-alignment-A018 | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
