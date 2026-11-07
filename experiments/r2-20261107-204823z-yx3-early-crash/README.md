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

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T205751748674Z-ab69fecffc0d](../runs/20261107T205751748674Z-ab69fecffc0d/outcome.json) | r2-20261107-204823z-yx3-early-crash-hb5-prefix | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 30924.3 | 32566 | 1250.65 |
| [20261107T205751748820Z-f8b04b2afe50](../runs/20261107T205751748820Z-f8b04b2afe50/outcome.json) | r2-20261107-204823z-yx3-early-crash-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 51546.7 | 32580 | 655.32 |
| [20261107T205751748937Z-4b0484bfc710](../runs/20261107T205751748937Z-4b0484bfc710/outcome.json) | r2-20261107-204823z-yx3-early-crash-hb5 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 54245.9 | 33719 | 695.13 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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
