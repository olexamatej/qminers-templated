# r1-20261107-121500z-r31 — Srovnání s náhodným filtrem

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

Informace ze signálu pomůže více než prosté omezení obchodování.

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

<!-- alignment-evidence:begin -->
Aktuální společné vyhodnocení 7. 11. 2026; původní hypotéza a všechny historické výsledky zůstávají v nezměněném archivu.

Nově dokončeno **3** zmrazených konfigurací na společném nativním Round 1 train; všechny requesty jsou train/!final a strict compare přijal společný kontext.

| Konfigurace / původní označení | Nový run | PnL | Δ no-trade | Δ T18 | DD sampled | Penalty | Fills ID / matche / lots | PnL/lot | Koncová I | abs(I) q50 / q68 / q95 / q99.7 | Cash / terminal sweep | Cykly | Runtime s / exit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A005** R31 C001 | [20261107T132848879743Z-261d51694b32](../runs/20261107T132848879743Z-261d51694b32/outcome.json) | -325 | -325 | -3161 | 833 | 0 | 4977 / 4977 / 4977 | -0.0653004 | 19 | 10 / 14 / 19 / 20 | -191313 / 190988 | 147 | 32.219 / 0 |
| **A006** R31 C002 | [20261107T132848878787Z-1b67b1b5244c](../runs/20261107T132848878787Z-1b67b1b5244c/outcome.json) | 722 | 722 | -2114 | 788 | 0 | 4926 / 4926 / 4926 | 0.146569 | 0 | 11 / 14 / 19 / 20 | 722 / 0 | 160 | 36.660 / 0 |
| **A007** R31 C003 | [20261107T132848892309Z-bdc895d4cdb7](../runs/20261107T132848892309Z-bdc895d4cdb7/outcome.json) | 8 | 8 | -2828 | 834 | 0 | 4971 / 4971 / 4971 | 0.00160933 | -5 | 10 / 14 / 20 / 20 | 50273 / -50265 | 133 | 30.378 / 0 |

Přesné efektivní parametry a risk: [neměnný plán včetně aliasů](../../research/experiment_alignment_20261107/plan.json). Rozdílné cap/size nejsou izolovaný signál.

Všechny tři seedy 11/23/47 byly dokončeny. Hodnotí se společně, bez výběru vítězného seedu; starý neúplný pokus je historie.

Společné podmínky, definice metrik a omezení: [úplný audit](../../research/experiment_alignment_20261107/REPORT.cs.md). Train evidence není unseen výhoda, významnost ani nové povýšení.
<!-- alignment-evidence:end -->

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `f6222830b23a33b0274e414ea3751b1ab9f823d731f854437c4cdd75deb281b9`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.prepare.json) |
| Měření | [Hotovo](../../research/experiment_alignment_20261107/results.json) |
| Vyhodnocení | [Hotovo](../../research/experiment_alignment_20261107/REPORT.cs.md) |
| Začlenění | [Začleněno](../../research/experiment_alignment_20261107/REPORT.cs.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T130603288941Z-dba617f14733](../runs/20261107T130603288941Z-dba617f14733/outcome.json) | r1-20261107-121500z-r31-C001 | 362e8208 / train | Dokončeno | -325 | 833 | 0 |
| [20261107T130604053025Z-0ba359797640](../runs/20261107T130604053025Z-0ba359797640/outcome.json) | r1-20261107-121500z-r31-C002 | 362e8208 / train | Dokončeno | 722 | 788 | 0 |
| [20261107T132848878787Z-1b67b1b5244c](../runs/20261107T132848878787Z-1b67b1b5244c/outcome.json) | r1-20261107-132300z-alignment-A006 | 362e8208 / train | Dokončeno | 722 | 788 | 0 |
| [20261107T132848879743Z-261d51694b32](../runs/20261107T132848879743Z-261d51694b32/outcome.json) | r1-20261107-132300z-alignment-A005 | 362e8208 / train | Dokončeno | -325 | 833 | 0 |
| [20261107T132848892309Z-bdc895d4cdb7](../runs/20261107T132848892309Z-bdc895d4cdb7/outcome.json) | r1-20261107-132300z-alignment-A007 | 362e8208 / train | Dokončeno | 8 | 834 | 0 |
| [20261107T134802178290Z-957818106d87](../runs/20261107T134802178290Z-957818106d87/outcome.json) | r1-20261107-132300z-alignment-A005 | 362e8208 / validation | Dokončeno | 69 | 717 | 0 |
| [20261107T134802194545Z-1477fd17d592](../runs/20261107T134802194545Z-1477fd17d592/outcome.json) | r1-20261107-132300z-alignment-A006 | 362e8208 / validation | Dokončeno | -763 | 1091 | 0 |
| [20261107T134802220757Z-d185f070c1fe](../runs/20261107T134802220757Z-d185f070c1fe/outcome.json) | r1-20261107-132300z-alignment-A007 | 362e8208 / validation | Dokončeno | -98 | 600 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
