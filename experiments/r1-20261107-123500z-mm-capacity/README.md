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

<!-- train-eval-canonical:begin -->
Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.

Typ: `strategy`; kandidát: `r1-20261107-132300z-alignment-A017`; parametry `{"inventory_skew": 0.01, "levels": 2, "quote_size": 95, "soft_limit": 80}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../runs/20261107T132937288320Z-c3c5b3f016b0/outcome.json) | 178899 | 604 | 0 | 13043 / 18197 / 885186 | 0 | 35.5896 |
| EVAL | [completed](../runs/20261107T134837857866Z-063f34f92e9a/outcome.json) | 65295 | 455 | 0 | 4344 / 6059 / 296582 | -66 | 19.778 |

Naměřený PnL TRAIN **178899**, EVAL **65295**. Jde o různě dlouhá pevná okna; absolutní PnL mezi okny neurčuje zlepšení strategie. Žádné doladění na EVAL.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Souběžný report z remote main před sloučením](archive/20261107-remote-before-train-eval-merge.md); zachován v původním znění.

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `ea4e3ff1cee9e84a294753f77cc6547c756156a51ba8f889465a4fde9b756358`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Commits by Padi142 (Padias) with Co-Authored-By: Claude Opus 5.5; effort assumed.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T125429496274Z-0a0eb06d4931](../runs/20261107T125429496274Z-0a0eb06d4931/outcome.json) | r1-20261107-123500z-mm-capacity-C005 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2048.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125429535155Z-4b20207f4133](../runs/20261107T125429535155Z-4b20207f4133/outcome.json) | r1-20261107-123500z-mm-capacity-C003 | — | 362e8208 / train | Dokončeno | 122225 | 306 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1018.54 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T125429712453Z-06074daafa96](../runs/20261107T125429712453Z-06074daafa96/outcome.json) | r1-20261107-123500z-mm-capacity-C004 | — | 362e8208 / train | Dokončeno | 178899 | 604 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1490.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132926978515Z-d59dc4308f35](../runs/20261107T132926978515Z-d59dc4308f35/outcome.json) | r1-20261107-132300z-alignment-A016 | — | 362e8208 / train | Dokončeno | 122225 | 306 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1018.54 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132937288320Z-c3c5b3f016b0](../runs/20261107T132937288320Z-c3c5b3f016b0/outcome.json) | r1-20261107-132300z-alignment-A017 | — | 362e8208 / train | Dokončeno | 178899 | 604 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1490.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132944192393Z-3ba9500b369c](../runs/20261107T132944192393Z-3ba9500b369c/outcome.json) | r1-20261107-132300z-alignment-A018 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2048.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134827617031Z-7b74c763e393](../runs/20261107T134827617031Z-7b74c763e393/outcome.json) | r1-20261107-132300z-alignment-A016 | — | 362e8208 / validation | Dokončeno | 41873 | 296 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 1046.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134837857866Z-063f34f92e9a](../runs/20261107T134837857866Z-063f34f92e9a/outcome.json) | r1-20261107-132300z-alignment-A017 | — | 362e8208 / validation | Dokončeno | 65295 | 455 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 1632.38 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134839251792Z-42cb8b6dfdbc](../runs/20261107T134839251792Z-42cb8b6dfdbc/outcome.json) | r1-20261107-132300z-alignment-A018 | — | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2209.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
