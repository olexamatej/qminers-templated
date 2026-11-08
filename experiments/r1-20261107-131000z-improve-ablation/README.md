# r1-20261107-131000z-improve-ablation — Přínos zlepšení ceny o tick u InventoryMarketMaker

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T131437534663Z-c8ec63bff493](../runs/20261107T131437534663Z-c8ec63bff493/outcome.json) | r1-20261107-131000z-improve-ablation-I0 | — | 362e8208 / train | Dokončeno | 243941 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2032.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140610177789Z-a1d8fb63dc6f](../runs/20261107T140610177789Z-a1d8fb63dc6f/outcome.json) | r1-20261107-135300z-imported-replays-I135 | — | 362e8208 / train | Dokončeno | 243941 | 899 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2032.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T140702101279Z-cb8e23d04914](../runs/20261107T140702101279Z-cb8e23d04914/outcome.json) | r1-20261107-135300z-imported-replays-I135 | — | 362e8208 / validation | Dokončeno | 88099 | 705 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2202.47 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Importováno ze zachovaných Git objektů bez změny původních větví. Vybraná verze: `9ce05c3a6a1259fb88c65a533f4150af4cfd631d` z `refs/remotes/origin/main`; výběr podle nejnovějšího timestampu commitu, všechny ostatní verze zachovány.

## Hypotéza

**Pokud InventoryMarketMaker nebude zlepšovat cenu o tick (`improve=0`), jeho train PnL se změní méně než o 1 %, protože spread ≥ 3 ticky nastává jen v 0.07 % času; zisk tedy pochází z kotování na nejlepší ceně ve frontě.**

Přesné původní kritérium a původní závěry: [nezměněný archiv](archive/20261107-before-train-eval.md).

## Mechanismus

Typ: `paired-strategy-replay`. Zdrojové varianty, závislosti, parametry a fit/test entrypointy jsou v [konkrétním manifestu](../../research/train_eval_20261107/imports/r1-20261107-131000z-improve-ablation/manifest.json). Historická implementace není automaticky potvrzený predikční signál.

## Podmínky a metriky

Společný Round 1 dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; train `[8661,7200000000)` µs, eval/validation `[7200000000,9600000000)` µs. Fit, scaling a výběr parametrů pouze na train; vyhodnocení zmrazeného artefaktu na eval. Přímo autorizované vyhodnocení všech metod nahrazuje dřívější limit12 eval konfigurací. Test `[9600000000,11999999026)` µs se neotevírá.

Trading: stejný nativní engine a společné účetnictví; PnL, drawdown, penalty, fills/matche/lots, pozice, runtime a explicitní risk. Predikce navíc vyžaduje label/horizont, počty, missing/purge a naivní baseline. Technické kontroly nemají smyšlený obchodní PnL. Oracle se označuje jako nekauzální reference; nepovažuje se za strategii.

## Výsledky a závěr

<!-- train-eval-canonical:begin -->
Aktuální kanonické TRAIN → EVAL vyhodnocení; historické alternativy jsou archivované.

Typ: `paired-strategy-replay`; kandidát: `r1-20261107-135300z-imported-replays-I135`; parametry `{"improve": 0}`.

| Část | Stav / konkrétní důkaz | PnL | DD sampled | Penalty | Fills ID / matche / lots | Koncová I | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TRAIN | [completed](../runs/20261107T140610177789Z-a1d8fb63dc6f/outcome.json) | 243941 | 899 | 0 | 17746 / 29791 / 1567375 | 49 | 49.5698 |
| EVAL | [completed](../runs/20261107T140702101279Z-cb8e23d04914/outcome.json) | 88099 | 705 | 0 | 5956 / 9930 / 527992 | -100 | 20.483 |

Naměřený PnL TRAIN **243941**, EVAL **88099**. Jde o různě dlouhá pevná okna; absolutní PnL mezi okny neurčuje zlepšení strategie. Žádné doladění na EVAL.

[Úplné metriky a evidence všech 78 ID](../../research/train_eval_20261107/results.json) · [Společný přehled](../../research/train_eval_20261107/README.md). EVAL je `[7200,9600)` s; žádný reserved TEST. Historický full-tape přístup je doložen, nejde o unseen garanci.
<!-- train-eval-canonical:end -->

## Historie a důkazy

- [Souběžný report z remote main před sloučením](archive/20261107-remote-before-train-eval-merge.md); zachován v původním znění.

- [Původní report](archive/20261107-before-train-eval.md); SHA-256 `85b26e35619ad378c2538ee30a6068d0814781d5fbd93cedb056cd28f31f9f12`.
- Všechny další zachované verze jsou v `archive/version-<git-blob>.md`.
- [Přesné importované zdroje, konfigurace a původ](../../research/train_eval_20261107/imports/r1-20261107-131000z-improve-ablation/manifest.json).
- [Všechny importované metody](../../research/train_eval_20261107/imports/runnable-inventory.json).
- Relativní cesty uvnitř přesných archivů se vztahují k původnímu adresáři experimentu.
