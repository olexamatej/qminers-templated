# Zx3 — safe reservation bez zmeny HB8 alpha

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

**NEPOTVRDENÉ / not run.** Rozhodnutie pending; runner vlastní výsledky. R/U refit ani normalizácia do tejto safety úlohy nepatria.

### Priebežné pokusy

| UTC | Člen / model / effort | Pokus | Výsledok |
| --- | --- | --- | --- |
| 2026-11-07T20:39:26.127499+00:00 | LufyCZ / gpt-6-astra / xhigh | Registrácia mechanizmu a budgetu | not run |
