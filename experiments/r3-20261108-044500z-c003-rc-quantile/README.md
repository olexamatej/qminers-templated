# r3-20261108-044500z-c003-rc-quantile

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T042759650197Z-3fce1ea06b35](../runs/20261108T042759650197Z-3fce1ea06b35/outcome.json) | r3-20261108-044500z-c003-rc-quantile-baseline | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T042759681925Z-92b76f8617f9](../runs/20261108T042759681925Z-92b76f8617f9/outcome.json) | r3-20261108-044500z-c003-rc-quantile-thq | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 209433 | 9624 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41886.6 | 5584.88 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 22630.0; F2: 40150.0; F3: 72730.0; F4: 27936.0; F5: 45987.0 |
| [20261108T042759682617Z-47c870914a8d](../runs/20261108T042759682617Z-47c870914a8d/outcome.json) | r3-20261108-044500z-c003-rc-quantile-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T042759754362Z-dc25d3e4886f](../runs/20261108T042759754362Z-dc25d3e4886f/outcome.json) | r3-20261108-044500z-c003-rc-quantile-rcq | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 205153 | 9344 | 150 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41030.6 | 5470.75 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 23672.0; F2: 40150.0; F3: 73701.0; F4: 23505.0; F5: 44125.0 |
| [20261108T042816247202Z-d3e11f87dc65](../runs/20261108T042816247202Z-d3e11f87dc65/outcome.json) | r3-20261108-044500z-c003-rc-quantile-rcq_tsl20 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 211768 | 9344 | 280.82 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42353.6 | 5647.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 21871.0; F2: 43037.0; F3: 74003.0; F4: 24905.18; F5: 47952.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If the residual forecast correction (r3-20261108-043000z-c003-residual-forecast, RC_K=1) is applied with take/pull thresholds re-set so each fires as often on [0,1349 s) as in C003 (TAKE_TH 0.85->1.076, VT_TH 0.5->0.514, PULL_TH 0.6->0.634), walk-forward PnL improves vs C003, because rc1 showed +32.7k carry from better positioning but lost it to +459 extra takes; matching firing rates keeps execution cost constant while trades are selected by a higher-IC signal (rank IC higher in all six windows).

Mechanism: RC_K=1 correction (unchanged coefficients) plus constructor overrides TAKE_TH, VT_TH, PULL_TH set by quantile matching on A only (research/oracle_patterns_20261108/rc_quantile_thresholds.py). Control thq: same thresholds with RC_K=0 separates threshold shift from forecast quality. Combination rcq_tsl20 adds TSL_MIN_US=20000. Fixed budget: off, rcq, thq, rcq_tsl20.

Baseline: [request](../runs/20261108T024125643797Z-8ce57eb2778f/request.json), [outcome](../runs/20261108T024125643797Z-8ce57eb2778f/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: Defaults reproduce C003 exactly; thq (thresholds without correction) is the falsifying control

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 04:28 UTC by LufyCZ / claude-opus-5-5 / high vs C003 (217,012). Screen:
[screens/20261108T042826359305Z-688827635934.md](screens/20261108T042826359305Z-688827635934.md).

| Variant | Run | Δ PnL | Paired t | Penalty |
| --- | --- | ---: | ---: | ---: |
| off | 20261108T042759682617Z-47c870914a8d | 0 | — | 350 (control ok) |
| rcq (correction + matched thresholds) | 20261108T042759754362Z-dc25d3e4886f | −11,859 | −1.85 | 150 |
| thq (matched thresholds, no correction) | 20261108T042759681925Z-92b76f8617f9 | −7,579 | −1.97 | 200 |
| rcq_tsl20 | 20261108T042816247202Z-d3e11f87dc65 | −5,244 | −0.68 | 281 |

Interpretation: at matched firing rates the corrected forecast is ~4.3k worse than C003's own forecast, and raising
thresholds alone loses. The rc1 carry gain came from taking more, not from selecting better; higher rank IC of the
corrected forecast does not translate into better take selection. Decision: **archive**; the residual-correction
family is closed (r3-20261108-043000z-c003-residual-forecast and this iteration).
