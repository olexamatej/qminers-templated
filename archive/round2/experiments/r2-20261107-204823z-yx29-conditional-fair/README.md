# Yx29 — conditional-fair — nepotvrdené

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
| [20261107T212949394227Z-4ee775bc1d37](../runs/20261107T212949394227Z-4ee775bc1d37/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-01 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -8656 | 43881 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1731.2 | -230.827 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12678.0; F2: -31047.0; F3: -13929.0; F4: 9814.0; F5: 13828.0 |
| [20261107T213002118080Z-652deaf2112b](../runs/20261107T213002118080Z-652deaf2112b/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-02 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -5913 | 42181 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1182.6 | -157.68 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13454.0; F2: -28894.0; F3: -13978.0; F4: 10723.0; F5: 12782.0 |
| [20261107T213002198436Z-d81d620f017d](../runs/20261107T213002198436Z-d81d620f017d/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-03 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -11763 | 45339 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2352.6 | -313.68 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12934.0; F2: -31996.0; F3: -15626.0; F4: 10068.0; F5: 12857.0 |
| [20261107T213002613676Z-0fa590687b13](../runs/20261107T213002613676Z-0fa590687b13/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-04 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -4262 | 42751 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -852.4 | -113.653 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12794.0; F2: -29403.0; F3: -14363.0; F4: 11222.0; F5: 15488.0 |
| [20261107T213003067295Z-abc873233fb4](../runs/20261107T213003067295Z-abc873233fb4/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-05 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -2270 | 43609 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -454 | -60.5333 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14446.0; F2: -30079.0; F3: -12556.0; F4: 11078.0; F5: 14841.0 |
| [20261107T213015633816Z-74074108ce68](../runs/20261107T213015633816Z-74074108ce68/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-06 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 568 | 44261 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 113.6 | 15.1467 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16227.0; F2: -30875.0; F3: -11934.0; F4: 12373.0; F5: 14777.0 |
| [20261107T213016123729Z-a9f79f9948bc](../runs/20261107T213016123729Z-a9f79f9948bc/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-07 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -6527 | 44722 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1305.4 | -174.053 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12562.0; F2: -31039.0; F3: -13314.0; F4: 9900.0; F5: 15364.0 |
| [20261107T213016222271Z-83583a2d5dc8](../runs/20261107T213016222271Z-83583a2d5dc8/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-08 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -7680 | 44189 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -1536 | -204.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13158.0; F2: -31487.0; F3: -12987.0; F4: 9100.0; F5: 14536.0 |
| [20261107T213016509395Z-52cb90ede665](../runs/20261107T213016509395Z-52cb90ede665/outcome.json) | r2-20261107-204823z-yx29-conditional-fair-T2-09 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -10986 | 45030 | 0 | expanding-walk-forward-v1 / fit=yx-policy-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -2197.2 | -292.96 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 12842.0; F2: -32937.0; F3: -15116.0; F4: 10060.0; F5: 14165.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx29-conditional-fair / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

State-conditioned fair-value gain improves passive pricing because the same alpha needs different price shifts across volatility, confidence and depth states.

>=1% aggregate improvement using abs(parent PnL), >=4/5 positive paired fold deltas, no higher penalty, no worse worst fold. >5% sampled drawdown deterioration is an explicit tradeoff. Report HB5/HB8 and HB5-R2ref independently; passing isolated probe does not authorize promotion.

## 2. Mechanism and declared design

driver {vol,confidence,queue} x gain {.25,.5,.75}:9. Multiply original FAIR_K by clip(1+gain*(index-1),.25,1.75). indices reciprocal vol ratio,abs(pred)/prefix meanabs capped2,mean market touch depth/prefix minimum-depth p25 capped2. queue is a market depth proxy, not exact per-order queue-ahead; explicitly limited screen. IOC forecast/trigger unchanged.

Default expanding 5 folds / .375, R2 locked train [67,3600000000)us only. Historical HB5 forecast fixed with documented availability 67us; new yx-policy-v1 fits only reference scalars/quantiles from complete HB25 feature/label intervals contained by Fold.training_mask. Horizon 1s, activation5ms, history>=60s including stale last-change anchors, embargo0. Minimum100 eligible rows; otherwise fail, no later-prefix fallback. Scales warm start at their prefix reference; EWMA15s half-life updates with elapsed time, same timestamp weight0. Account/orders/online state reset; market FIFO rebuilt without trading. Fit scalars/source/cache artifacts remain in central runner records. Fixed HB5/HB8/HB5-R2ref and strict HB5 controls remeasured under same evaluator/environment. No validation/test/full tape. This is a development grid on an already explored public market, not independent hyperparameter confirmation. All error/timeout outcomes retained;900s/candidate. Historical fixed coefficients are not claimed OOS to fitting. Policy economic parent is strict HB5 (OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True), which lost money in tranche1; improvement against it alone cannot promote HB5/HB8.

Prior evidence: Yx first-tranche surfaces, ordinary I-TIME/quote ablations, HB8 parameter study, archived vol-regime-params diagnostic and Zx3 safe reservation were audited. None is this exact matched strict-policy grid; no historical full-tape data are newly replayed. Zx6 raw130-feature refit has since failed its economic rule; it is not a promoted parent. Zx7 flow normalization is a distinct ongoing model mechanism.

New main candidate allocation: 9. Full settings are frozen in [tranche2-plan.json](../../research/yx_20261107/tranche2-plan.json). Instrumentation lacks matured fill markout and exact queue-at-fill; these are unavailable, not zero.

## 3. Actual results

All preregistered tranche2 evaluations completed remotely; see detailed evidence below.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T21:21:28.235586+00:00 / tranche2 preregistration | LufyCZ / gpt-6-astra / xhigh | Freeze independent policy grid | not run |

### Complete tranche2 surface

Family verdict: **supported** within this declared grid. 1/9 pass the registered economic screen against the isolated parent; 1 also satisfy the applicable matched mechanism comparison. Workflow: archive research evidence; no active strategy change or submission. 

Parent [20261107T212657651617Z-5d66c0838038](../runs/20261107T212657651617Z-5d66c0838038/outcome.json), exact controls and full params/fold deltas/execution counts/inventory/runtime/source identities are linked from [surface](../../research/yx_20261107/tranche2-surface.json) and [guarded comparisons](../../research/yx_20261107/tranche2-comparisons/Yx29-parent.json).

| Config | PnL | Delta parent | Positive folds | Penalty | Worst fold | Batch seconds | Economic pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Yx29-T2-01 | -8656.00 | -4216.00 | 0/5 | 0.00 | -31047.00 | 11.99 | False |
| Yx29-T2-02 | -5913.00 | -1473.00 | 2/5 | 0.00 | -28894.00 | 11.93 | False |
| Yx29-T2-03 | -11763.00 | -7323.00 | 0/5 | 0.00 | -31996.00 | 12.31 | False |
| Yx29-T2-04 | -4262.00 | +178.00 | 3/5 | 0.00 | -29403.00 | 11.93 | False |
| Yx29-T2-05 | -2270.00 | +2170.00 | 5/5 | 0.00 | -30079.00 | 11.83 | True |
| Yx29-T2-06 | 568.00 | +5008.00 | 3/5 | 0.00 | -30875.00 | 11.26 | False |
| Yx29-T2-08 | -7680.00 | -3240.00 | 1/5 | 0.00 | -31487.00 | 11.07 | False |
| Yx29-T2-07 | -6527.00 | -2087.00 | 2/5 | 0.00 | -31039.00 | 11.35 | False |
| Yx29-T2-09 | -10986.00 | -6546.00 | 0/5 | 0.00 | -32937.00 | 11.35 | False |

Sampled drawdown is max within each reset fold; penalty amount, time abs(I)>=80/90/100 and LIMIT/IOC requested/filled lots are in the surface. LIMIT is a submission type, not guaranteed passive. Queue-at-fill, callback p95 and matured fill markouts are unavailable in this source version. Timing includes prepare/fit/replay/cache; summed parallel phase CPU durations are not wall time. Maximum chosen grid point is development evidence only; no independent confirmation, no future-round claim.

| 2026-11-07T21:36:41.521714+00:00 / complete remote surface | LufyCZ / gpt-6-astra / xhigh | 9 immutable five-fold candidates | supported; archive |

Sampled drawdown by config (parent 43588.0): Yx29-T2-01 43881.00 (+0.7%); Yx29-T2-02 42181.00 (-3.2%); Yx29-T2-03 45339.00 (+4.0%); Yx29-T2-04 42751.00 (-1.9%); Yx29-T2-05 43609.00 (+0.0%); Yx29-T2-06 44261.00 (+1.5%); Yx29-T2-08 44189.00 (+1.4%); Yx29-T2-07 44722.00 (+2.6%); Yx29-T2-09 45030.00 (+3.3%).
