# r2-20261107-212730z-insert-fair-slip15-remeasure — Insert-fair maker-taker (SLIP1.5), local re-measurement

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh; Padi142 · claude-sonnet-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Strategy author and original remote measurement (r2-20261107-205200z-insert-fair-jump-mm, runner job eeddc2f196d34189869b30bec8ba9033); this run is a local re-measurement by Padi142.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T212800959122Z-01ee706bbb1f](../runs/20261107T212800959122Z-01ee706bbb1f/outcome.json) | r2-20261107-212730z-insert-fair-slip15-remeasure-C001 | Padi142 · claude-sonnet-5-5 · high | 88ff641e / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261107T212811587755Z-f8993a5e44ca](../runs/20261107T212811587755Z-f8993a5e44ca/outcome.json) | r2-20261107-212730z-insert-fair-slip15-remeasure-C001 | Padi142 · claude-sonnet-5-5 · high | 88ff641e / train | Dokončeno | 173027 | 3311 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34605.4 | 4614.05 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 31808.0; F2: 52505.0; F3: 40641.0; F4: 23242.0; F5: 24831.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-212730z-insert-fair-slip15-remeasure / 2 |
| Strategy author and original measurement | LufyCZ / claude-opus-5-5 / xhigh, [r2-20261107-205200z-insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md), config `s5_SLIP1.5` in [results/stage5.jsonl](../r2-20261107-205200z-insert-fair-jump-mm/results/stage5.jsonl) |
| Re-measurement run by | Padi142 / claude-sonnet-5-5 / high |
| Branch | `feat/dashboard-insert-fair-lukas` |
| Created | 2026-11-07 21:27 UTC |
| Parent | [Insert-fair jump MM](../r2-20261107-205200z-insert-fair-jump-mm/README.md), baseline HB5-R2-VOL runner WF 97133 |
| Code | [strategy.py](strategy.py), SHA-256 `b8c869d8538932fb5126a281f43942274764c16808b0f866b45780a0dd51547b` |

## 1. Hypothesis

**If** the exact source Lukas uploaded to the remote runner for `s5_SLIP1.5` (parent strategy with `TAKE_SLIP_TH = 1.5`) is replayed locally on the native simulator under the identical five expanding folds, **then** it reproduces his walk-forward PnL of 173027, **because** the simulator and plan are deterministic and the file is byte-identical.

- Purpose: the remote API returned only compact metrics, so the dashboard had no run record or PnL curve for this result. This is a reproduction, not a new idea; there is no change to code or parameters.
- Source identity: regenerated from the parent `strategy.py` with Lukas's own `generate()` in `tools/runner_client.py`; the hash equals the `sha256` recorded in `stage5.jsonl`.
- Success criterion: aggregate within 1 % of 173027, 5/5 positive folds, penalty 250.
- Data and protocol: Round 2 train, default expanding walk-forward (5 folds, initial fraction 0.375), dataset `88ff641e…f9f4`. The check window and test are not opened.

## 2. Mechanism

Unchanged from the [parent report](../r2-20261107-205200z-insert-fair-jump-mm/README.md): an insert-price fair-value forecast drives quote skew, quote pulling and IOC takes, with a volatility gate for passive quotes. `TAKE_SLIP_TH = 1.5` is the one stage-5 flag added to the parent's best stage-2 configuration; its mechanism is documented there, not re-derived here.

## 3. Results

Runs are listed by the generated block above. The first attempt `20261107T212800959122Z-01ee706bbb1f` failed before any fold because this host has no C compiler to rebuild the native engine; it is kept as recorded. The measured run is `20261107T212811587755Z-f8993a5e44ca`, built with a user-space `zig cc` wrapper outside the repository.

| Measure | Lukas, remote runner (job `eeddc2f196d34189869b30bec8ba9033`) | Local native re-measurement |
| --- | ---: | ---: |
| Aggregate PnL | 173027 | 173027 |
| Penalty | 250 | 250 |
| Positive folds | 5/5 | 5/5 |

The result reproduces exactly, so the success criterion holds. Fold PnL is 31808, 52505, 40641, 23242 and 24831. The full tape (432116 / 469088, including the arena submission) is a separate, user-requested measurement that exposes [3600, 6000); see the parent report. This run does not use or extend it and is not holdout evidence.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:27 / registration | Padi142 / claude-sonnet-5-5 / high | Register hypothesis and candidate for the byte-identical upload | not run |
| 2026-11-07 21:28 / run 1 | Padi142 / claude-sonnet-5-5 / high | Walk-forward run | failed: native build needs `cc` |
| 2026-11-07 21:28 / run 2 | Padi142 / claude-sonnet-5-5 / high | Walk-forward run with compiler wrapper | 173027, 5/5 positive folds, penalty 250 |
