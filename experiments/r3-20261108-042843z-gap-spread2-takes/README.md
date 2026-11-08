# r3-20261108-042843z-gap-spread2-takes

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T042914307075Z-052c5031c9b5](../runs/20261108T042914307075Z-052c5031c9b5/outcome.json) | r3-20261108-042843z-gap-spread2-takes-baseline | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T042914334052Z-6cb453378ac1](../runs/20261108T042914334052Z-6cb453378ac1/outcome.json) | r3-20261108-042843z-gap-spread2-takes-gs2late | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 213484 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42696.8 | 5692.91 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26610.0; F2: 40696.0; F3: 71273.0; F4: 28850.0; F5: 46055.0 |
| [20261108T042914359366Z-d984b143757a](../runs/20261108T042914359366Z-d984b143757a/outcome.json) | r3-20261108-042843z-gap-spread2-takes-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T042914397289Z-65fadcad0e2d](../runs/20261108T042914397289Z-65fadcad0e2d/outcome.json) | r3-20261108-042843z-gap-spread2-takes-gs2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 218077 | 9462 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43615.4 | 5815.39 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26890.0; F2: 41332.0; F3: 72022.0; F4: 29915.0; F5: 47918.0 |
| [20261108T042932471945Z-2d7eb122894a](../runs/20261108T042932471945Z-2d7eb122894a/outcome.json) | r3-20261108-042843z-gap-spread2-takes-gs2ga100 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 236919 | 1299 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 47383.8 | 6317.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27441.0; F2: 44713.0; F3: 81063.0; F4: 31229.0; F5: 52473.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C003, while gated, may also take at spread 2 during GS2_WIN_US after an order-ID gap is revealed, PnL improves vs C003, because gated spread-2 IOCs on |pred+fv|>.5 earn +0.90 ticks/lot at 1 s within 100 ms of a gap (n 135; thirds +1.05/+1.24/+0.28) against -0.18 otherwise, so TAKE_S1 blocks a profitable subset of the gated spread>=2 blind spot (42% of gated time).

Mechanism: Same gap tracker as r3-20261108-042502z-gap-armed-takes (unseen market IDs revealed by a higher ID, not within 5 ms after a market trade). In the gated state the spread==1 take condition becomes spread==1 or (spread==2 and a gap was revealed within GS2_WIN_US). Thresholds, cooldown and size unchanged. Offline: research/fresh_mechanisms_20261108/gap_actions.py.

Baseline: [request](../runs/20261108T014214795881Z-2280d24274f4/request.json), [outcome](../runs/20261108T014214795881Z-2280d24274f4/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: GS2_WIN_US=0 reproduces C003 exactly; GS2_DELAY_US=1e6 delayed placebo; gs2ga100 combines with GA_WIN_US=1e5 to test additivity.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 04:29 UTC by LufyCZ / claude-opus-5-5 / high. Baseline C003 `20261108T014214795881Z-2280d24274f4`
(217,012; matched re-measure `20261108T042914307075Z-052c5031c9b5`). Screen:
[screens/20261108T042944266868Z-f5de14c71b1a.md](screens/20261108T042944266868Z-f5de14c71b1a.md). Source is the
gap-armed experiment's strategy plus the GS2 permission (all new flags default off). Offline motivation:
[gap_actions.py](../../research/fresh_mechanisms_20261108/gap_actions.py). Grid fixed before measuring.

| Variant | Run | Overrides | PnL | Δ | Paired t | Fold Δ | Notes |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| off | 20261108T042914359366Z-d984b143757a | — | 217,012 | 0 | — | — | control ok (fold for fold) |
| gs2 | 20261108T042914397289Z-65fadcad0e2d | GS2_WIN_US=1e5 | 218,077 | +1,065 (+0.49%) | +1.03 | −120/−15/+117/+560/+523 | stop: below 2% floor |
| gs2late | 20261108T042914334052Z-6cb453378ac1 | GS2_WIN_US=1e5, GS2_DELAY_US=1e6 (placebo) | 213,484 | −3,528 (−1.63%) | **−2.42** | all five negative | placebo loses (volatile t −2.49) |
| gs2ga100 | 20261108T042932471945Z-2d7eb122894a | GS2_WIN_US=1e5, GA_WIN_US=1e5 | 236,919 | +19,907 (+9.17%) | +1.93 | +431/+3366/+9158/+1874/+5078 | ≈ ga100 (+19,611) + 296 |

Interpretation (separate from the numbers): allowing gated spread-2 takes only right after a gap is mildly positive.
The same permission 1 s later loses significantly, so a spread-2 crossing pays only when the gap marks fresh
information, which matches the offline table (+0.90 vs −0.18 ticks/lot). The effect is too small to matter (+0.5%) and
roughly adds to the gap-armed calm take mode. The placebo contrast (gs2 − gs2late ≈ +4.6k, all folds in the placebo
negative) is a second, independent sign that gap timing carries information.

Decision: **archive** as a standalone change (below the 2% floor). Keep `GS2_WIN_US` available; include it only in
a matched combination test with `GA_WIN_US=100000`. Do not widen the grid.
