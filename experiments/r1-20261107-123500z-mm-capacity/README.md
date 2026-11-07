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

Historické měření je doloženo v původním reportu; pro jednotné srovnání použij samostatnou novou evidenci.

Nový výsledek lze tvrdit až podle dokončeného běhu ve společné evidenci. Zachování původního reportu není potvrzením jeho závěrů. Nezměřené nebo neaplikovatelné položky se nedoplňují odhadem.

- Původní lokální splity 6000/9000 s a šest konfigurací zasáhly týmovou validation. Nejde o unseen validaci; původní Python runtime se nesrovnává jako native runtime.

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `ea4e3ff1cee9e84a294753f77cc6547c756156a51ba8f889465a4fde9b756358`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Commits by Padi142 (Padias) with Co-Authored-By: Claude Opus 5.5; effort assumed.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T125429496274Z-0a0eb06d4931](../runs/20261107T125429496274Z-0a0eb06d4931/outcome.json) | r1-20261107-123500z-mm-capacity-C005 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T125429535155Z-4b20207f4133](../runs/20261107T125429535155Z-4b20207f4133/outcome.json) | r1-20261107-123500z-mm-capacity-C003 | — | 362e8208 / train | Dokončeno | 122225 | 306 | 0 |
| [20261107T125429712453Z-06074daafa96](../runs/20261107T125429712453Z-06074daafa96/outcome.json) | r1-20261107-123500z-mm-capacity-C004 | — | 362e8208 / train | Dokončeno | 178899 | 604 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
