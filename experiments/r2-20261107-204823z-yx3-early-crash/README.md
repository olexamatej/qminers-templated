# Yx3 — early-crash — nepotvrdené

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Stav práce přebíráme z [evidence kampaně](../../research/yx_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../../research/yx_20261107/queue.json) |
| Měření | [Hotovo](../../research/yx_20261107/surface.json) |
| Vyhodnocení | [Hotovo](../../research/yx_20261107/surface.json) |
| Začlenění | [Začleněno](../../research/yx_20261107/CHECKPOINT.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T205751748674Z-ab69fecffc0d](../runs/20261107T205751748674Z-ab69fecffc0d/outcome.json) | r2-20261107-204823z-yx3-early-crash-hb5-prefix | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 30924.3 | 32566 | 1250.65 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=b7a145fbb0db | Σ 20/20 folds; 57 min; seconds [180,351); [351,522); [522,693); [693,864); [864,1035); [1035,1206); [1206,1377); [1377,1548); [1548,1719); [1719,1890); [1890,2061); [2061,2232); [2232,2403); [2403,2574); [2574,2745); [2745,2916); [2916,3087); [3087,3258); [3258,3429); [3429,3600); flat-cold-start-market-history-eof-drain-v1 | 1546.22 | 542.532 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 1851.0; F2: -11725.0; F3: 7742.0; F4: 5872.0; F5: 5157.88; F6: 7474.0; F7: 4356.0; F8: 6030.0; F9: 6798.0; F10: 6859.0; F11: -7052.0; F12: -29968.0; F13: 5517.0; F14: -564.53; F15: -9087.0; F16: 4124.0; F17: 3825.0; F18: 5356.0; F19: 10245.0; F20: 8114.0 |
| [20261107T205751748820Z-f8b04b2afe50](../runs/20261107T205751748820Z-f8b04b2afe50/outcome.json) | r2-20261107-204823z-yx3-early-crash-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 51546.7 | 32580 | 655.32 | expanding-walk-forward-v1 / fit=fixed / plan=b7a145fbb0db | Σ 20/20 folds; 57 min; seconds [180,351); [351,522); [522,693); [693,864); [864,1035); [1035,1206); [1206,1377); [1377,1548); [1548,1719); [1719,1890); [1890,2061); [2061,2232); [2232,2403); [2403,2574); [2574,2745); [2745,2916); [2916,3087); [3087,3258); [3258,3429); [3429,3600); flat-cold-start-market-history-eof-drain-v1 | 2577.33 | 904.328 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 5559.0; F2: -8964.0; F3: 9763.0; F4: 6693.45; F5: 6239.0; F6: 8301.0; F7: 6539.0; F8: 5511.0; F9: 1834.0; F10: 8328.0; F11: -1550.0; F12: -29522.0; F13: 4517.0; F14: -372.0; F15: -8147.77; F16: 3388.0; F17: 4391.0; F18: 5490.0; F19: 13420.0; F20: 10129.0 |
| [20261107T205751748937Z-4b0484bfc710](../runs/20261107T205751748937Z-4b0484bfc710/outcome.json) | r2-20261107-204823z-yx3-early-crash-hb5 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 54245.9 | 33719 | 695.13 | expanding-walk-forward-v1 / fit=fixed / plan=b7a145fbb0db | Σ 20/20 folds; 57 min; seconds [180,351); [351,522); [522,693); [693,864); [864,1035); [1035,1206); [1206,1377); [1377,1548); [1548,1719); [1719,1890); [1890,2061); [2061,2232); [2232,2403); [2403,2574); [2574,2745); [2745,2916); [2916,3087); [3087,3258); [3258,3429); [3429,3600); flat-cold-start-market-history-eof-drain-v1 | 2712.29 | 951.682 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 7493.0; F2: -9390.0; F3: 9724.0; F4: 7301.0; F5: 5685.0; F6: 7431.0; F7: 6587.0; F8: 5028.0; F9: 6452.0; F10: 7094.0; F11: -2753.0; F12: -29086.0; F13: 5564.0; F14: -1239.0; F15: -9865.13; F16: 4640.0; F17: 3897.0; F18: 5282.0; F19: 15434.0; F20: 8967.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx3-early-crash / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Fixed HB5/HB8 and prefix-refitted HB5 react differently on early reset windows.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. Supplemental expanding .05 / 20 folds, fixed controls available at 67 us from R1 provenance; HB5 auto as a separately labelled fit protocol. No cascade artifact verified.

Main new candidate allocation: 0; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Early-window evidence, separate from the default benchmark

Three / three registered remote 20-fold batches completed. Score starts at 180000063 us, each score block is approximately 171s, and ends at 3600000000 us. Exact score/reset and fit windows are in [early plan](../../research/yx_20261107/plan-early-fixed.json) and each run. The first 180s are unscored. Twenty account resets cannot establish continuous inventory carry through a crash/recovery. No cascade artifact was verified, so no cascade result is claimed.

| Control / actual fit | Total reset PnL | Worst fold | Penalty | Run |
| --- | ---: | ---: | ---: | --- |
| hb5 / fixed | 54245.87 | -29086.00 | 695.13 | [20261107T205751748937Z-4b0484bfc710](../runs/20261107T205751748937Z-4b0484bfc710/outcome.json) |
| hb8 / fixed | 51546.68 | -29522.00 | 655.32 | [20261107T205751748820Z-f8b04b2afe50](../runs/20261107T205751748820Z-f8b04b2afe50/outcome.json) |
| hb5-prefix / hb25-ols-v1 | 30924.35 | -29968.00 | 1250.65 | [20261107T205751748674Z-ab69fecffc0d](../runs/20261107T205751748674Z-ab69fecffc0d/outcome.json) |

The first HB25 prefix fit has 43555 training rows, rank 26, first/last feature timestamps 60000857/178995025 us, nominal 60s history and 1.005s label endpoint; its complete information intervals are contained in [67,180000063). No fallback or later-prefix weights were needed. Every subsequent fit is retained per fold. Fixed controls keep original R1 weights and still update their causal online state after each reset.

[Guarded crash comparison](../../research/yx_20261107/comparisons/Yx3-crash.json). Fixed controls have higher total PnL than the prefix-refitted HB5 in this exposed train schedule; that is not a proof about an unscored opening or a new market. Workflow archive diagnostic evidence; no promotion.
