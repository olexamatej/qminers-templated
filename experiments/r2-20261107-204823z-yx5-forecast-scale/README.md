# Yx5 — forecast-scale — nepotvrdené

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
| [20261107T205719032432Z-4569a0abda57](../runs/20261107T205719032432Z-4569a0abda57/outcome.json) | r2-20261107-204823z-yx5-forecast-scale-hb5-scale-minus1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -79078.1 | 50817.1 | 111.08 |
| [20261107T205719035567Z-0c8439073c41](../runs/20261107T205719035567Z-0c8439073c41/outcome.json) | r2-20261107-204823z-yx5-forecast-scale-hb5-scale-1p3 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 17132.6 | 42472.3 | 572.44 |
| [20261107T205719039836Z-9da049bcf03b](../runs/20261107T205719039836Z-9da049bcf03b/outcome.json) | r2-20261107-204823z-yx5-forecast-scale-hb5-scale-1p6 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 10838.8 | 41313 | 832.22 |
| [20261107T205719066110Z-96f8ba0d7901](../runs/20261107T205719066110Z-96f8ba0d7901/outcome.json) | r2-20261107-204823z-yx5-forecast-scale-hb5-scale-0p5 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -3197 | 46161 | 100 |
| [20261107T205729684824Z-02ba396fb288](../runs/20261107T205729684824Z-02ba396fb288/outcome.json) | r2-20261107-204823z-yx5-forecast-scale-hb8-scale-1p3 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 8335.04 | 40246.7 | 681.96 |
| [20261107T205729684894Z-4c6f174f6e25](../runs/20261107T205729684894Z-4c6f174f6e25/outcome.json) | r2-20261107-204823z-yx5-forecast-scale-hb8-scale-0p5 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -1719.59 | 45778 | 271.59 |
| [20261107T205729685234Z-6d4a76fc7ea9](../runs/20261107T205729685234Z-6d4a76fc7ea9/outcome.json) | r2-20261107-204823z-yx5-forecast-scale-hb8-scale-minus1 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -85194 | 53382 | 150 |
| [20261107T205730059124Z-946a6fa3ed23](../runs/20261107T205730059124Z-946a6fa3ed23/outcome.json) | r2-20261107-204823z-yx5-forecast-scale-hb8-scale-1p6 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 11494.2 | 38549.7 | 348.84 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx5-forecast-scale / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Forecast output scaling exposes action-map fragility.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. Scale final output before calibration and actions by 0.5, -1, 1.3, 1.6; untouched scale 1 controls. Both HB5 and HB8. Calibration can compensate. Eight stress batches, outside main budget.

Main new candidate allocation: 0; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Forecast stress evidence

All eight perturbation batches completed; unscaled controls reused exact compatible source/environment/plans. The multiplier is applied once after the HB8 expert transfer (or HB5 forecast), before slow signal, tail calibration and all action mapping. Therefore calibration sees the scaled forecast and may compensate; these tests do not isolate fixed calibration. A .5 multiplier attenuates amplitude, not information content or rank. Sign flip is a negative policy/signal control, not a new market.

| Perturbation | PnL | Delta own unscaled control | Penalty | Worst fold |
| --- | ---: | ---: | ---: | ---: |
| [hb5-scale-0p5](../runs/20261107T205719066110Z-96f8ba0d7901/outcome.json) | -3197.00 | -17695.87 | 100.00 | -35266.00 |
| [hb5-scale-1p3](../runs/20261107T205719035567Z-0c8439073c41/outcome.json) | 17132.56 | +2633.69 | 572.44 | -27644.31 |
| [hb5-scale-1p6](../runs/20261107T205719039836Z-9da049bcf03b/outcome.json) | 10838.78 | -3660.09 | 832.22 | -27624.02 |
| [hb5-scale-minus1](../runs/20261107T205719032432Z-4569a0abda57/outcome.json) | -79078.08 | -93576.95 | 111.08 | -47308.08 |
| [hb8-scale-0p5](../runs/20261107T205729684894Z-4c6f174f6e25/outcome.json) | -1719.59 | -11043.82 | 271.59 | -34314.00 |
| [hb8-scale-1p3](../runs/20261107T205729684824Z-02ba396fb288/outcome.json) | 8335.04 | -989.19 | 681.96 | -23962.71 |
| [hb8-scale-1p6](../runs/20261107T205730059124Z-946a6fa3ed23/outcome.json) | 11494.16 | +2169.93 | 348.84 | -22910.71 |
| [hb8-scale-minus1](../runs/20261107T205729685234Z-6d4a76fc7ea9/outcome.json) | -85194.00 | -94518.23 | 150.00 | -50955.00 |

Inversion is strongly harmful for both carriers; half-amplitude also loses. Inflating by 1.3/1.6 is non-monotonic and carrier-dependent: HB8 x1.6 improves aggregate and penalty, while HB5 x1.3 improves PnL but raises penalty and worsens its worst fold. This does not support a simple monotonic "inflated predictions cause all losses" explanation. No causal regime attribution or separate calibration-off ablation was measured. Archive diagnostic evidence; these scale stresses are not promoted as tuned strategy candidates.
