# Yx9 — hybrid-hurdle — nepotvrdené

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

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T212816112232Z-2a69b9d2bd30](../runs/20261107T212816112232Z-2a69b9d2bd30/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-01 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4440 | 43588 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -888 | -118.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14019.0; F2: -30336.0; F3: -13400.0; F4: 10449.0; F5: 14828.0 |
| [20261107T212816287462Z-78adb1d01979](../runs/20261107T212816287462Z-78adb1d01979/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -9603 | 44344 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1920.6 | -256.08 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12966.0; F2: -32339.0; F3: -14692.0; F4: 9761.0; F5: 14701.0 |
| [20261107T212829035679Z-d81d7c3db762](../runs/20261107T212829035679Z-d81d7c3db762/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-03 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -450 | 43069 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -90 | -12 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13987.0; F2: -30001.0; F3: -11740.0; F4: 12234.0; F5: 15070.0 |
| [20261107T212829099786Z-3b8c078efdc8](../runs/20261107T212829099786Z-3b8c078efdc8/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-04 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -6271 | 43591 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1254.2 | -167.227 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14848.0; F2: -31355.0; F3: -14597.0; F4: 10053.0; F5: 14780.0 |
| [20261107T212829397473Z-87dbb0700447](../runs/20261107T212829397473Z-87dbb0700447/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-05 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 6130 | 43074 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1226 | 163.467 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15845.0; F2: -29758.0; F3: -10061.0; F4: 14856.0; F5: 15248.0 |
| [20261107T212829446078Z-096186e71da0](../runs/20261107T212829446078Z-096186e71da0/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-06 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -3388 | 43095 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -677.6 | -90.3467 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14132.0; F2: -30940.0; F3: -13324.0; F4: 12163.0; F5: 14581.0 |
| [20261107T212842273653Z-6f12ede33c6a](../runs/20261107T212842273653Z-6f12ede33c6a/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-07 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -7220 | 44278 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1444 | -192.533 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13852.0; F2: -31609.0; F3: -14480.0; F4: 10147.0; F5: 14870.0 |
| [20261107T212842338028Z-229214c1f2f4](../runs/20261107T212842338028Z-229214c1f2f4/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-08 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -11778 | 44224 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2355.6 | -314.08 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12331.0; F2: -32499.0; F3: -15112.0; F4: 9375.0; F5: 14127.0 |
| [20261107T212842390139Z-b9aac736c55b](../runs/20261107T212842390139Z-b9aac736c55b/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-09 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4446 | 43665 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -889.2 | -118.56 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14019.0; F2: -30429.0; F3: -13363.0; F4: 10499.0; F5: 14828.0 |
| [20261107T212842754931Z-1a366a55649b](../runs/20261107T212842754931Z-1a366a55649b/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-10 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -9924 | 44344 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1984.8 | -264.64 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12938.0; F2: -32368.0; F3: -14692.0; F4: 9497.0; F5: 14701.0 |
| [20261107T212856101421Z-fdf030dec3eb](../runs/20261107T212856101421Z-fdf030dec3eb/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-12 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -6592 | 43591 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1318.4 | -175.787 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14820.0; F2: -31384.0; F3: -14597.0; F4: 9789.0; F5: 14780.0 |
| [20261107T212856108379Z-8cba55b70d46](../runs/20261107T212856108379Z-8cba55b70d46/outcome.json) | r2-20261107-204823z-yx9-hybrid-hurdle-T2-11 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -558 | 43146 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -111.6 | -14.88 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13987.0; F2: -30069.0; F3: -11703.0; F4: 12157.0; F5: 15070.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx9-hybrid-hurdle / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

An inventory-reducing hurdle discount with a high-volatility surcharge improves risk-adjusted take outcomes because reducing risk and adverse selection have different marginal costs.

>=1% aggregate improvement using abs(parent PnL), >=4/5 positive paired fold deltas, no higher penalty, no worse worst fold. >5% sampled drawdown deterioration is an explicit tradeoff. Report HB5/HB8 and HB5-R2ref independently; passing isolated probe does not authorize promotion.

## 2. Mechanism and declared design

H0 {.85,.95} x discount {0,.1,.2} x high-vol add {0,.15}:12. High-vol if15s RMS(dm1)>prefix p75(abs(dm1)); only reducing side discounted, floor.6. No qty change. Existing tail calibration is retained; this is hybrid policy, not a new mean calibration model.

Default expanding 5 folds / .375, R2 locked train [67,3600000000)us only. Historical HB5 forecast fixed with documented availability 67us; new yx-policy-v1 fits only reference scalars/quantiles from complete HB25 feature/label intervals contained by Fold.training_mask. Horizon 1s, activation5ms, history>=60s including stale last-change anchors, embargo0. Minimum100 eligible rows; otherwise fail, no later-prefix fallback. Scales warm start at their prefix reference; EWMA15s half-life updates with elapsed time, same timestamp weight0. Account/orders/online state reset; market FIFO rebuilt without trading. Fit scalars/source/cache artifacts remain in central runner records. Fixed HB5/HB8/HB5-R2ref and strict HB5 controls remeasured under same evaluator/environment. No validation/test/full tape. This is a development grid on an already explored public market, not independent hyperparameter confirmation. All error/timeout outcomes retained;900s/candidate. Historical fixed coefficients are not claimed OOS to fitting. Policy economic parent is strict HB5 (OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True), which lost money in tranche1; improvement against it alone cannot promote HB5/HB8.

Prior evidence: Yx first-tranche surfaces, ordinary I-TIME/quote ablations, HB8 parameter study, archived vol-regime-params diagnostic and Zx3 safe reservation were audited. None is this exact matched strict-policy grid; no historical full-tape data are newly replayed. Zx6 raw130-feature refit has since failed its economic rule; it is not a promoted parent. Zx7 flow normalization is a distinct ongoing model mechanism.

New main candidate allocation: 12. Full settings are frozen in [tranche2-plan.json](../../research/yx_20261107/tranche2-plan.json). Instrumentation lacks matured fill markout and exact queue-at-fill; these are unavailable, not zero.

## 3. Actual results

All preregistered tranche2 evaluations completed remotely; see detailed evidence below.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T21:21:28.235586+00:00 / tranche2 preregistration | LufyCZ / gpt-6-astra / xhigh | Freeze independent policy grid | not run |

### Complete tranche2 surface

Family verdict: **supported** within this declared grid. 3/12 pass the registered economic screen against the isolated parent; 3 also satisfy the applicable matched mechanism comparison. Workflow: archive research evidence; no active strategy change or submission. Matched same-H0 static controls are also compared in the surface. A higher static hurdle alone does not support dynamic indexing/hybrid adaptation.

Parent [20261107T212657651617Z-5d66c0838038](../runs/20261107T212657651617Z-5d66c0838038/outcome.json), exact controls and full params/fold deltas/execution counts/inventory/runtime/source identities are linked from [surface](../../research/yx_20261107/tranche2-surface.json) and [guarded comparisons](../../research/yx_20261107/tranche2-comparisons/Yx9-parent.json).

| Config | PnL | Delta parent | Positive folds | Penalty | Worst fold | Batch seconds | Economic pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Yx9-T2-01 | -4440.00 | +0.00 | 0/5 | 0.00 | -30336.00 | 11.89 | False |
| Yx9-T2-02 | -9603.00 | -5163.00 | 0/5 | 0.00 | -32339.00 | 11.95 | False |
| Yx9-T2-05 | 6130.00 | +10570.00 | 5/5 | 0.00 | -29758.00 | 11.15 | True |
| Yx9-T2-03 | -450.00 | +3990.00 | 4/5 | 0.00 | -30001.00 | 11.78 | True |
| Yx9-T2-04 | -6271.00 | -1831.00 | 1/5 | 0.00 | -31355.00 | 11.89 | False |
| Yx9-T2-06 | -3388.00 | +1052.00 | 3/5 | 0.00 | -30940.00 | 11.88 | False |
| Yx9-T2-07 | -7220.00 | -2780.00 | 1/5 | 0.00 | -31609.00 | 12.07 | False |
| Yx9-T2-09 | -4446.00 | -6.00 | 2/5 | 0.00 | -30429.00 | 12.05 | False |
| Yx9-T2-10 | -9924.00 | -5484.00 | 0/5 | 0.00 | -32368.00 | 12.14 | False |
| Yx9-T2-08 | -11778.00 | -7338.00 | 0/5 | 0.00 | -32499.00 | 12.71 | False |
| Yx9-T2-11 | -558.00 | +3882.00 | 4/5 | 0.00 | -30069.00 | 11.89 | True |
| Yx9-T2-12 | -6592.00 | -2152.00 | 1/5 | 0.00 | -31384.00 | 12.13 | False |

Sampled drawdown is max within each reset fold; penalty amount, time abs(I)>=80/90/100 and LIMIT/IOC requested/filled lots are in the surface. LIMIT is a submission type, not guaranteed passive. Queue-at-fill, callback p95 and matured fill markouts are unavailable in this source version. Timing includes prepare/fit/replay/cache; summed parallel phase CPU durations are not wall time. Maximum chosen grid point is development evidence only; no independent confirmation, no future-round claim.

| 2026-11-07T21:36:41.320111+00:00 / complete remote surface | LufyCZ / gpt-6-astra / xhigh | 12 immutable five-fold candidates | supported; archive |

Sampled drawdown by config (parent 43588.0): Yx9-T2-01 43588.00 (+0.0%); Yx9-T2-02 44344.00 (+1.7%); Yx9-T2-05 43074.00 (-1.2%); Yx9-T2-03 43069.00 (-1.2%); Yx9-T2-04 43591.00 (+0.0%); Yx9-T2-06 43095.00 (-1.1%); Yx9-T2-07 44278.00 (+1.6%); Yx9-T2-09 43665.00 (+0.2%); Yx9-T2-10 44344.00 (+1.7%); Yx9-T2-08 44224.00 (+1.5%); Yx9-T2-11 43146.00 (-1.0%); Yx9-T2-12 43591.00 (+0.0%).
