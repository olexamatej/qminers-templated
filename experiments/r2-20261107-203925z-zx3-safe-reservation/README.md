# Zx3 — safe reservation bez zmeny HB8 alpha

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T204324347959Z-deb90e9c078e](../runs/20261107T204324347959Z-deb90e9c078e/outcome.json) | r2-20261107-203925z-zx3-safe-reservation-Zx3-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T204342937689Z-d504b0fb25aa](../runs/20261107T204342937689Z-d504b0fb25aa/outcome.json) | r2-20261107-203925z-zx3-safe-reservation-Zx3-hb5 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 14498.9 | 42910 | 545.13 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2899.77 | 386.637 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16207.0; F2: -27092.0; F3: -10118.13; F4: 13082.0; F5: 22420.0 |
| [20261107T204353047902Z-3466d848dc53](../runs/20261107T204353047902Z-3466d848dc53/outcome.json) | r2-20261107-203925z-zx3-safe-reservation-Zx3-off | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T204411614380Z-e5df31a37328](../runs/20261107T204411614380Z-e5df31a37328/outcome.json) | r2-20261107-203925z-zx3-safe-reservation-Zx3-safe | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -9676 | 44019 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1935.2 | -258.027 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 7727.0; F2: -30602.0; F3: -12885.0; F4: 11666.0; F5: 14418.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / Round | r2-20261107-203925z-zx3-safe-reservation / 2 |
| Člen / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Vetva | `experiments/r2-20261107-203925z-zx3-safe-reservation` |
| Parent | [Zx1](../r2-20261107-202011z-zx1-baseline-audit/README.md), [Zx2](../r2-20261107-202539z-zx2-observer/README.md) |
| Baseline | Pôvodný HB8 e1cfb6f5…c257; nezmenený HB5 ako referencia; nové remote fixed kontroly |

## 1. Hypotéza

Samostatná safety zmena: potvrdenie, nie send cancel/modify, uvoľní kapacitu. Celé pôvodné R/U alpha, quote ceny a sizing parametre ostávajú. Jediný flag SAFE_RESERVATION; vypnutie zachová parent politiku.

Pred meraním: invariant žiadny nový send nezvýši worst-case same-side exposure nad 100 (už existujúci breach sa nesmie zväčšiť). Partial fill pred cancel/modify, reject modify a opakované private udalosti musia zachovať inventory/remaining. Non-inferiority: sum PnL >=99% kompatibilného pôvodného HB8, penalty nevyššia, najhorší fold nie horší. Pri nesplnení archive/inconclusive, nezamieňať safety mechanizmus za alpha promotion. Rozpočet: 1 safe + 1 flag-off parity + unchanged remote HB8/HB5; žiadny sweep.

R2 train `[67,3600000000)` µs, SHA `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, expanding 5 foldov/0.375, fixed pôvodný artefakt available 67, embargo 0. Reset účtu/online stavu, market prefix bez callbackov. Celá public páska preskúmaná; T1 not evaluated. Žiadna validation/test/submission.

## 2. Čo funguje a ako

Navrhnuté, zatiaľ neoverené. Scope: izolovaná kópia HB8, `on_private_order_update`, `_take`, `_side`, `_unwind` a nové sledovanie pending modify; všetky callers skontrolované. Parent nepoužíva modify, ale lifecycle musí zvládnuť ďalšie ratchet mechanizmy. Duplicate fill sa odlišuje podľa monotónneho remaining qty, nie len timestampu/match ceny. Native engine nemá private notification pri modify neexistujúceho orderu; nevyvodzovať z toho úspešné zmenšenie.

Remote HTTP HB8 job e1bb44c45a6e454d9170b03e75ae13fe skončil pred run alokáciou: `HB25 feature computation changed`. HTTP HB5 job 104dd60b0385442b9df12c0cd5eb3c11 dokončil auto HB25 refit, nie fixed. Použije sa existujúci `experiment.py` priamo vo vzdialenej Slurm alokácii v rovnakej bwrap izolácii s vlastným pracovným adresárom; HTTP služba ostáva nezmenená. Evidence pôjde do centrálnych runner records. Žiadne lokálne ekonomické batche.

## 3. Výsledky po spustení

**Zx3 dokončené: archive, non-inferiority vyvrátená.** runner vlastní výsledky. R/U refit ani normalizácia do tejto safety úlohy nepatria.

### Priebežné pokusy

| UTC | Člen / model / effort | Pokus | Výsledok |
| --- | --- | --- | --- |
| 2026-11-07T20:39:26.127499+00:00 | LufyCZ / gpt-6-astra / xhigh | Registrácia mechanizmu a budgetu | not run |

### Skutočné výsledky

Všetky štyri remote batche dokončené v alokácii 50934, native backend, Python 3.13.18. [Run IDs](remote-runs.json), [zdrojový commit/bundle SHA](remote-provenance.json), [bootstrap](remote-bootstrap.py), [izolovaný launcher](remote-launch.py). Bez lokálneho ekonomického behu. HTTP služba sa nemenila.

[Safe vs pôvodný HB8](compare-safe.json): PnL **−9676.00 vs +9324.23**, penalty **0 vs 437.77**, najhorší fold **−30602 vs −25763**, max fold drawdown **44019 vs 41813**. Bezpečnejšia rezervácia odstránila pokutu, ale nesplnila vopred určenú non-inferiority; drawdown sa zhoršil o 5.27 %. **Archive**, žiadna promotion. Užitočný mechanizmus zostáva za `safe_reservation`; ďalšie nezávislé hypotézy používajú pôvodný HB8, nie zamietnutý safe parent.

[Flag-off](compare-off.json) sa presne rovná pôvodnému HB8 vo všetkých piatich result.json. [HB5 referencia](compare-hb5.json) 14498.87, penalty 545.13. Source/data/plán/prostredie v rámci tejto štvorice sú kompatibilné; pôvodné lokálne výsledky sa reprodukujú, ale remote environment zostáva samostatne archivovaný. Súčet resetovaných účtov nie je súvislý PnL.

Šesť mechanických testov prešlo: pending-new/live/modify/cancel budget, fill pred modify/cancel, reject modify, duplicitný či oneskorený partial/full fill, pôvodná politika pri vypnutom flage. Hypotéza eliminácie kapacitného race je podporená mechanikou a nulovou penalizáciou v tomto batchi; netvrdíme globálnu bezpečnosť pre ľubovoľnú externú modifikáciu stratégie. Výsledok nepreukazuje private prínos. Celý rozpočet 4/4, bez ekonomického retry.

Ďalší krok: Zx4 diagnostika predikčnej škály na pôvodnom HB8, bez zmeny politiky. Zx3 safe mechanizmus môže slúžiť ako explicitná bezpečnostná kontrola pri neskoršej kompozícii, nie ako automatický nový parent.

| UTC / run | Člen / model / effort | Pokus | Výsledok |
| --- | --- | --- | --- |
| 2026-11-07 20:43–20:44 / [20261107T204324347959Z-deb90e9c078e](../runs/20261107T204324347959Z-deb90e9c078e/outcome.json) | LufyCZ / gpt-6-astra / xhigh | remote fixed hb8 | completed 5/5; control |
| 2026-11-07 20:43–20:44 / [20261107T204342937689Z-d504b0fb25aa](../runs/20261107T204342937689Z-d504b0fb25aa/outcome.json) | LufyCZ / gpt-6-astra / xhigh | remote fixed hb5 | completed 5/5; control |
| 2026-11-07 20:43–20:44 / [20261107T204353047902Z-3466d848dc53](../runs/20261107T204353047902Z-3466d848dc53/outcome.json) | LufyCZ / gpt-6-astra / xhigh | remote fixed off | completed 5/5; control |
| 2026-11-07 20:43–20:44 / [20261107T204411614380Z-e5df31a37328](../runs/20261107T204411614380Z-e5df31a37328/outcome.json) | LufyCZ / gpt-6-astra / xhigh | remote fixed safe | completed 5/5; archive |
