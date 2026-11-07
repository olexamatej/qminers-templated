# Yx8 — forecast-hurdle — nepotvrdené

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Stav práce přebíráme z [evidence kampaně](../../research/yx_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../../research/yx_20261107/tranche2-queue.json) |
| Měření | [Hotovo](README.md) |
| Vyhodnocení | [Hotovo](README.md) |
| Začlenění | [Začleněno](../../research/yx_20261107/tranche2-ranking.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T212802237982Z-7c2b1e400776](../runs/20261107T212802237982Z-7c2b1e400776/outcome.json) | r2-20261107-204823z-yx8-forecast-hurdle-T2-01 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -2805 | 42898 | 0 |
| [20261107T212802242393Z-06b86e7943c4](../runs/20261107T212802242393Z-06b86e7943c4/outcome.json) | r2-20261107-204823z-yx8-forecast-hurdle-T2-02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -3816 | 43055 | 0 |
| [20261107T212802372002Z-3427260e70b0](../runs/20261107T212802372002Z-3427260e70b0/outcome.json) | r2-20261107-204823z-yx8-forecast-hurdle-T2-03 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -6442 | 43538 | 0 |
| [20261107T212802540859Z-44a3a00ade37](../runs/20261107T212802540859Z-44a3a00ade37/outcome.json) | r2-20261107-204823z-yx8-forecast-hurdle-T2-04 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -6224 | 43563 | 0 |
| [20261107T212815619625Z-810050575e99](../runs/20261107T212815619625Z-810050575e99/outcome.json) | r2-20261107-204823z-yx8-forecast-hurdle-T2-06 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -9505 | 44256 | 0 |
| [20261107T212815621302Z-33a801bfbf22](../runs/20261107T212815621302Z-33a801bfbf22/outcome.json) | r2-20261107-204823z-yx8-forecast-hurdle-T2-05 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -9895 | 44278 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx8-forecast-hurdle / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Forecast-scale indexed hurdle improves take selection because forecast amplitude drift need not follow realized volatility.

>=1% aggregate improvement using abs(parent PnL), >=4/5 positive paired fold deltas, no higher penalty, no worse worst fold. >5% sampled drawdown deterioration is an explicit tradeoff. Report HB5/HB8 and HB5-R2ref independently; passing isolated probe does not authorize promotion.

## 2. Mechanism and declared design

EWMA-only screen: H0 {.8,.9,1.0} x K {-.15,0,.15}; 9 logical cells, 6 new candidates. Three K=0 cells exactly reuse Yx7; no rolling-MAD result claimed. Index EWMA(abs(pred))/prefix mean(abs(pred));same .6/1.4 bounds.

Default expanding 5 folds / .375, R2 locked train [67,3600000000)us only. Historical HB5 forecast fixed with documented availability 67us; new yx-policy-v1 fits only reference scalars/quantiles from complete HB25 feature/label intervals contained by Fold.training_mask. Horizon 1s, activation5ms, history>=60s including stale last-change anchors, embargo0. Minimum100 eligible rows; otherwise fail, no later-prefix fallback. Scales warm start at their prefix reference; EWMA15s half-life updates with elapsed time, same timestamp weight0. Account/orders/online state reset; market FIFO rebuilt without trading. Fit scalars/source/cache artifacts remain in central runner records. Fixed HB5/HB8/HB5-R2ref and strict HB5 controls remeasured under same evaluator/environment. No validation/test/full tape. This is a development grid on an already explored public market, not independent hyperparameter confirmation. All error/timeout outcomes retained;900s/candidate. Historical fixed coefficients are not claimed OOS to fitting. Policy economic parent is strict HB5 (OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True), which lost money in tranche1; improvement against it alone cannot promote HB5/HB8.

Prior evidence: Yx first-tranche surfaces, ordinary I-TIME/quote ablations, HB8 parameter study, archived vol-regime-params diagnostic and Zx3 safe reservation were audited. None is this exact matched strict-policy grid; no historical full-tape data are newly replayed. Zx6 raw130-feature refit has since failed its economic rule; it is not a promoted parent. Zx7 flow normalization is a distinct ongoing model mechanism.

New main candidate allocation: 6. Full settings are frozen in [tranche2-plan.json](../../research/yx_20261107/tranche2-plan.json). Instrumentation lacks matured fill markout and exact queue-at-fill; these are unavailable, not zero.

## 3. Actual results

All preregistered tranche2 evaluations completed remotely; see detailed evidence below.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T21:21:28.235586+00:00 / tranche2 preregistration | LufyCZ / gpt-6-astra / xhigh | Freeze independent policy grid | not run |

### Complete tranche2 surface

Family verdict: **inconclusive** within this declared grid. 0/6 pass the registered economic screen against the isolated parent; 0 also satisfy the applicable matched mechanism comparison. Workflow: archive research evidence; no active strategy change or submission. Matched same-H0 static controls are also compared in the surface. A higher static hurdle alone does not support dynamic indexing/hybrid adaptation.

Parent [20261107T212657651617Z-5d66c0838038](../runs/20261107T212657651617Z-5d66c0838038/outcome.json), exact controls and full params/fold deltas/execution counts/inventory/runtime/source identities are linked from [surface](../../research/yx_20261107/tranche2-surface.json) and [guarded comparisons](../../research/yx_20261107/tranche2-comparisons/Yx8-parent.json).

| Config | PnL | Delta parent | Positive folds | Penalty | Worst fold | Batch seconds | Economic pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Yx8-T2-02 | -3816.00 | +624.00 | 3/5 | 0.00 | -30505.00 | 11.73 | False |
| Yx8-T2-04 | -6224.00 | -1784.00 | 1/5 | 0.00 | -30528.00 | 11.65 | False |
| Yx8-T2-01 | -2805.00 | +1635.00 | 3/5 | 0.00 | -29539.00 | 12.09 | False |
| Yx8-T2-03 | -6442.00 | -2002.00 | 1/5 | 0.00 | -30927.00 | 12.32 | False |
| Yx8-T2-06 | -9505.00 | -5065.00 | 0/5 | 0.00 | -32004.00 | 11.72 | False |
| Yx8-T2-05 | -9895.00 | -5455.00 | 0/5 | 0.00 | -32388.00 | 11.98 | False |

Sampled drawdown is max within each reset fold; penalty amount, time abs(I)>=80/90/100 and LIMIT/IOC requested/filled lots are in the surface. LIMIT is a submission type, not guaranteed passive. Queue-at-fill, callback p95 and matured fill markouts are unavailable in this source version. Timing includes prepare/fit/replay/cache; summed parallel phase CPU durations are not wall time. Maximum chosen grid point is development evidence only; no independent confirmation, no future-round claim.

| 2026-11-07T21:36:41.258564+00:00 / complete remote surface | LufyCZ / gpt-6-astra / xhigh | 6 immutable five-fold candidates | inconclusive; archive |

Sampled drawdown by config (parent 43588.0): Yx8-T2-02 43055.00 (-1.2%); Yx8-T2-04 43563.00 (-0.1%); Yx8-T2-01 42898.00 (-1.6%); Yx8-T2-03 43538.00 (-0.1%); Yx8-T2-06 44256.00 (+1.5%); Yx8-T2-05 44278.00 (+1.6%).
