# Zx2 — kompaktný execution observer

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T202936714915Z-8153ba9904e7](../runs/20261107T202936714915Z-8153ba9904e7/outcome.json) | r2-20261107-202539z-zx2-observer-Zx2-hb8-off | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T202948144171Z-db8d5e45ec9f](../runs/20261107T202948144171Z-db8d5e45ec9f/outcome.json) | r2-20261107-202539z-zx2-observer-Zx2-hb8-on | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T202959807805Z-1f2d9ed16d5a](../runs/20261107T202959807805Z-1f2d9ed16d5a/outcome.json) | r2-20261107-202539z-zx2-observer-Zx2-hb5-off | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 14498.9 | 42910 | 545.13 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2899.77 | 386.637 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16207.0; F2: -27092.0; F3: -10118.13; F4: 13082.0; F5: 22420.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r2-20261107-202539z-zx2-observer / Round 2 |
| Člen / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Vetva | `experiments/r2-20261107-202539z-zx2-observer` |
| Parent / baseline | [Zx1](../r2-20261107-202011z-zx1-baseline-audit/README.md); HB8 run 20261107T202313047998Z-d693bc2476ba, HB5 20261107T202324265195Z-a5b69ec7272a |
| Experimentálny / povýšený kód | evaluator observer / none |

## 1. Hypotéza

Voliteľný observer iba meria odoslané submit/cancel/modify a private udalosti bez zmeny obchodnej politiky. Kritérium: presná zhoda orders/private events/PnL na riadenom native replayi a všetkých päť výsledkov HB8 off/on zhodných so Zx1. Overhead zmerať, bez tvrdenia o zrýchlení či PnL. Rozpočet pred meraním: 2 HB8 batche off/on a 1 HB5 current-source kontrola. Každý retry navyše evidovať.

R2 locked train SHA `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, expanding 5 × initial 0.375, fixed celý artefakt available 67 µs, embargo 0. Presné score okná zo Zx1. Účet/online features reset, prefix market FIFO bez callbackov. Žiadny fit, validation/test/submission. Public páska preskúmaná, T1 not evaluated.

## 2. Čo funguje a ako to funguje

Navrhnuté, zatiaľ neoverené. Observer v spoločnom evaluátore, flag `--observe-execution`, bez zmeny standalone súborov. Kompaktný sidecar: requests, requested lots, private statuses, fill matches/lots, deterministické action/private SHA-256. Provenance: run/fold/source hash a definície. Nepridáva public wrapper ani plné arrays. Markout, queue, forecast, race a callback latency zatiaľ **unavailable**; patria do príslušných ďalších izolovaných diagnostík. Runtime per fold a batch; RSS označíme process peak, nie izolovaný fold peak.

Scope: experiment.py CLI/spec, evaluation.py, nový execution observer, cielené behavior/integration testy, workflow dokumentácia. Zachovať legacy CLI: nový observer flag sa s legacy split odmieta. Native source/invalidácia/replay okná sa nemenia. Zmena evaluátora znamená nové immutable candidates a aktuálne baseline. Remote API stále nemá požadovaný fixed protokol, preto lokálny native fallback.

## 3. Výsledky po spustení

**Zx2 dokončené: observer nemení overené rozhodnutia a výsledky.** Runner vlastní run/fold artefakty. Výstupom je merateľný observer, nie promotion stratégie.

### Záver a rozhodnutie

Rozhodnutie: prijať infra mechanizmus, archivovať výsledky bez promotion stratégie. Ďalší krok po deterministickej kontrole: Zx3 safe reservation.

### Priebežné pokusy

| UTC / run | Člen / model / effort | Pokus | Výsledok |
| --- | --- | --- | --- |
| 2026-11-07T20:25:39.777711+00:00 / registrácia | LufyCZ / gpt-6-astra / xhigh | Izolovaný observer | not run |

### Skutočné výsledky (2026-11-07 20:32 UTC)

Všetky 3 plánované batche dokončené, žiadny failed/partial/retry market batch. [Audit zhody a runtime](audit.json), [observer off/on compare](observer-comparison.json), [aktuálne HB8/HB5 compare](baseline-comparison.json). Všetkých 15 `result.json` a `pnl.csv` je zhodných so Zx1 kontrolami; pri on sidecare sa filled lots rovnajú runner traded volume po každom folde. Výsledok podporuje invariant observeru, nie alpha hypotézu.

Native synthetic replay aj Python reference zachovali identické odoslané akcie, private callback trace, výsledok a krivku vrátane partial fill pred modify, invalidného zväčšenia a cancelu. 19 evaluator, 21 experiment-store, 7 workflow a 12 catalog testov prešlo; navyše 1 behavior scenár v oboch backendoch. Počas prípravy boli opravené chyby test fixture (povinný LIMIT typ, reject sa určuje statusom bez správy, enum hodnoty sú lowercase); deterministický parallel/sequential test teraz oddeľuje iba nondeterministické runtime/RSS polia a naďalej porovnáva všetky ostatné údaje. Tieto test runs nie sú ekonomické pokusy.

Dodatočná frozen diagnostika, bez tuningu: dve replaye prvého už skórovaného okna `[1350000041,1800000032)` µs s plnými order/trade logmi, off/on. [Kompaktné hashe](log-parity.json) dokazujú byte-identické logy a zhodu výsledku s runner foldom. [Reprodukčný skript](verify_logs.py) je commitnutý pred vykonaním; v čistom worktree spusti `PYTHONPATH=. uv run --no-sync python experiments/r2-20261107-202539z-zx2-observer/verify_logs.py`. Kontroluje native backend, source/data hashe aj pevné score okno. Veľké logy sú ignorované v `logs/zx2-log-parity/`. Rozpočet: 3/3 päťfoldové batche + 2 diagnostické replaye už skórovaného okna; bez nového dátového okna.

Batch HB8 off 11.1785 s, on 11.4289 s: +2.24 %. Súčet fold wall time 49.4739 → 50.4086 s: +1.89 %. Jediné off/on porovnanie na zdieľanom stroji s paralelnými foldmi, nie stabilný odhad alebo single-CPU limit test. Max worker process RSS off 60656 KiB, on 60584 KiB; nejde o peak celého batchu. HB5 batch 4.9738 s. Callback latency a ďalšie nepodporované metriky ostávajú unavailable. Native build obnovený z existujúceho source-hash cache; engine zdroje, replay okná ani baseline stratégie sa nemenili.

Prostredie worktree bolo explicitne pripojené k `/home/lufy/hackathons/qminers/qminers-templated/.venv` a jeho overenému `data/snapshots/`; runner requesty zachytávajú skutočné verzie. Zx3–Zx42 zostávajú v tejto práci **not run**. Zx3 má osobitne riešiť pending/live/modify/cancel reservation a idempotenciu; observer nie je oprava risk politiky.

| UTC / run | Člen / model / effort | Pokus | Výsledok |
| --- | --- | --- | --- |
| 2026-11-07 20:29–20:30 / [20261107T202936714915Z-8153ba9904e7](../runs/20261107T202936714915Z-8153ba9904e7/outcome.json) | LufyCZ / gpt-6-astra / xhigh | hb8-off, 5 foldov | zhodné so Zx1 |
| 2026-11-07 20:29–20:30 / [20261107T202948144171Z-db8d5e45ec9f](../runs/20261107T202948144171Z-db8d5e45ec9f/outcome.json) | LufyCZ / gpt-6-astra / xhigh | hb8-on, 5 foldov | zhodné so Zx1 |
| 2026-11-07 20:29–20:30 / [20261107T202959807805Z-1f2d9ed16d5a](../runs/20261107T202959807805Z-1f2d9ed16d5a/outcome.json) | LufyCZ / gpt-6-astra / xhigh | hb5-off, 5 foldov | zhodné so Zx1 |
| 2026-11-07 20:31 / log-parity.json | LufyCZ / gpt-6-astra / xhigh | 2 frozen fold-1 log replaye | orders/trades byte-identické |
