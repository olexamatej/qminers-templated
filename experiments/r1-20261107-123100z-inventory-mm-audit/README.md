# r1-20261107-123100z-inventory-mm-audit — Audit týmového InventoryMarketMaker na Round 1 train

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

**Pokud InventoryMarketMaker kotuje na touch (s jednotickovým zlepšením při spreadu ≥3) s pozicí omezenou na ±100 včetně všech pending objednávek, pak na Round 1 train dosáhne kladného PnL proti no-trade bez penalizace, protože zachytí spread rychleji, než ztrácí na adverse selection a terminálním sweepu.**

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

Typ: `strategy`; kandidát: `r1-20261107-132300z-alignment-A013`; parametry `{"edge": 0.5, "improve": 1, "lot_size": 200, "max_orders": 3, "max_position": 100, "skew": 0.0}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../runs/20261107T132924619294Z-eeae043f0520/outcome.json) | 245851 | 899 | 0 | 17800 / 29853 / 1571277 | 49 | 21.0116 |
| EVAL | [completed](../runs/20261107T134822974024Z-9b7de37ec905/outcome.json) | 88384 | 697 | 0 | 5956 / 9939 / 528506 | -100 | 19.2923 |

Naměřený PnL TRAIN **245851**, EVAL **88384**. Jde o různě dlouhá pevná okna; absolutní PnL mezi okny neurčuje zlepšení strategie. Žádné doladění na EVAL.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Souběžný report z remote main před sloučením](archive/20261107-remote-before-train-eval-merge.md); zachován v původním znění.

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `58dc98a80709130ee8b45aff976196550ed0395914ff20a08e6adafcc4f58692`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T123523886700Z-610148d71a1f](../runs/20261107T123523886700Z-610148d71a1f/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C002 | — | 362e8208 / train | Dokončeno | 87906 | 107 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 732.551 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T123523886734Z-956a4b2f4826](../runs/20261107T123523886734Z-956a4b2f4826/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C003 | — | 362e8208 / train | Dokončeno | 130019 | 1071 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1083.49 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T123523886770Z-481792756873](../runs/20261107T123523886770Z-481792756873/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C000 | — | 362e8208 / train | Dokončeno | 0 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T123523886847Z-e23134dc6c55](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C001 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2048.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T130321897144Z-618a74af9460](../runs/20261107T130321897144Z-618a74af9460/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | — | 362e8208 / train | Dokončeno | 87906 | 107 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 732.551 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T131215916157Z-ca3f34244fe9](../runs/20261107T131215916157Z-ca3f34244fe9/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C001 | — | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2209.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132352431286Z-14cf355357cc](../runs/20261107T132352431286Z-14cf355357cc/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | — | 362e8208 / validation | Selhalo | — | — | — | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132546744911Z-d11c187f0077](../runs/20261107T132546744911Z-d11c187f0077/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | — | 362e8208 / validation | Dokončeno | 30448 | 109 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 761.2 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132924619294Z-eeae043f0520](../runs/20261107T132924619294Z-eeae043f0520/outcome.json) | r1-20261107-132300z-alignment-A013 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2048.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132925000872Z-c686eaefeacb](../runs/20261107T132925000872Z-c686eaefeacb/outcome.json) | r1-20261107-132300z-alignment-A014 | — | 362e8208 / train | Dokončeno | 87906 | 107 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 732.551 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T132925763523Z-7706c086cd9e](../runs/20261107T132925763523Z-7706c086cd9e/outcome.json) | r1-20261107-132300z-alignment-A015 | — | 362e8208 / train | Dokončeno | 130019 | 1071 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 1083.49 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134822974024Z-9b7de37ec905](../runs/20261107T134822974024Z-9b7de37ec905/outcome.json) | r1-20261107-132300z-alignment-A013 | — | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2209.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134823644914Z-00324a7d0924](../runs/20261107T134823644914Z-00324a7d0924/outcome.json) | r1-20261107-132300z-alignment-A014 | — | 362e8208 / validation | Dokončeno | 30448 | 109 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 761.2 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T134824883145Z-bda5760dfad6](../runs/20261107T134824883145Z-bda5760dfad6/outcome.json) | r1-20261107-132300z-alignment-A015 | — | 362e8208 / validation | Dokončeno | 47580 | 637 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 1189.5 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
