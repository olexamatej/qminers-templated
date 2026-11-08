# r3-20261108-040536z-gated-forecast-fit

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T041011103309Z-e32c2840e6d0](../runs/20261108T041011103309Z-e32c2840e6d0/outcome.json) | r3-20261108-040536z-gated-forecast-fit-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T041011116821Z-b213098f6bc8](../runs/20261108T041011116821Z-b213098f6bc8/outcome.json) | r3-20261108-040536z-gated-forecast-fit-veto0 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 218619 | 9300 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43723.8 | 5829.84 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27003.0; F2: 41552.0; F3: 73301.0; F4: 29111.0; F5: 47652.0 |
| [20261108T041011124132Z-24909d67d46d](../runs/20261108T041011124132Z-24909d67d46d/outcome.json) | r3-20261108-040536z-gated-forecast-fit-g1 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 207450 | 9833 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41490 | 5532 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26986.0; F2: 38577.0; F3: 68729.0; F4: 25974.0; F5: 47184.0 |
| [20261108T041011134682Z-9edca5ab3f71](../runs/20261108T041011134682Z-9edca5ab3f71/outcome.json) | r3-20261108-040536z-gated-forecast-fit-veto | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 215143 | 9300 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43028.6 | 5737.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28544.0; F2: 37423.0; F3: 70385.0; F4: 31069.0; F5: 47722.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C003's gated take forecast (fixed R1 HB25 + FV) is replaced by a forecast fitted only on gated-state R3 prefix samples [0,1350 s) at a horizon matched to the gated holding period, paired fold PnL improves >=2% with t>=2 because the always-in +-100 flip rule then flips on better-signed direction

Mechanism: Gated branch only: t_pred = GF_INTERCEPT + GF_COEF . z (z = HB25 features, FV components, depth/flow extras), embedded prefix-only ridge fit; same .5 threshold, cooldown, sizing and calm policy. Unconditional per-fold refit (E08) lost; this differs by gated-only samples and horizon.

Baseline: [request](../runs/20261108T014214795881Z-2280d24274f4/request.json), [outcome](../runs/20261108T014214795881Z-2280d24274f4/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': 850.0, 'max_drawdown': 12030.0, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: GF_MODE=0 reproduces C003 exactly; GF fit on a label with sign-shuffled blocks / sign-flipped coefficients must lose

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

**Decision: refuted; archive. Within prefix-fitted linear signals on the available gated-state features, C003's gated `t_pred` (fixed R1 HB25 + FV .5) is at or near the frontier for its always-in ±100 flip engine.** Implemented, run and reviewed by `claude-opus-5-5` (high).

### Offline study (zero trading)

1. [gated_dataset.py](gated_dataset.py) replays C003 on R3 train rows only (t < 3600 s, continuous). The logger is a subclass that only reads state; it reproduces C003's continuous train PnL 330084.76 exactly. It writes 85 240 gated callbacks (≥ 10 ms apart) with C003's 25 HB features, 4 FV components, FV signal, gated `t_pred`, 3-tick depths, 300 ms taker flow and LAF, plus the market mid at every callback for labels (`logs/gated_forecast/r3_train_gated.npz`, not committed; rebuild with the script).
2. [fit.py](fit.py) ([output](offline-fit.txt), [json](offline-fit.json)) runs ridge fits on gated samples with t < 1350 s only (29 011), with labels `mid(t+5ms+H) − mid(t+5ms)`. Evaluation is on the five walk-forward blocks [1350, 3600) using an **always-in flip proxy** that mirrors the gated engine: spread 1, |f| > th flips to ±100 at the touch, 50 ms cooldown, carry `p·Δmid`, segment start inventory = C003's.

| Forecast (OOS) | corr 1 s | corr 3 s | proxy @ .5 | proxy lots |
| --- | ---: | ---: | ---: | ---: |
| C003 `t_pred` | .329 | .181 | 158 077 | 114 448 |
| gated refit HB25+FV, H = 1 s | .338 | .203 | 143 890 | 145 024 |
| gated refit + FV components + depth/flow, H = 1 s | .336 | .203 | 140 690 | 148 224 |
| gated refit, H = 3 s | .293 | .235 | 94 539 | — |

The gated-only refit (Fable VSR) improves 1 s correlation by only .008, below Fable's .02 revival bar. It also crosses the .5 threshold far more often (+27 % lots), so the flip engine pays more spread than the better correlation earns. A horizon matched to the hold time raises 3 s correlation but collapses the proxy.

3. [combos.py](combos.py) ([output](offline-combos.txt)) keeps `t_pred` for timing and gates it with a second prefix-fitted signal. The second signal is either a ridge forecast at 1/3/5 s or a first-passage score (±2/3/5 ticks within 2/3/5 s, timeout class 0). The rules are veto (flip toward s only if s·g > v·sd) or blend. All of them land within about −10 % … +2.6 % of `t_pred` on the OOS proxy. The prefix-selected rule (veto on the ±2-tick first-passage score, v = +.5) gives −1 % OOS.

### Walk-forward check

Coefficients are in [coef.json](coef.json) (prefix-only) and embedded as literals. `GF_MODE` 0 = off, 1 = replace the gated `t_pred` with the 1 s refit g1, 2 = first-passage veto. Screen: [screens/20261108T041029628444Z-2ea2d12781a5.md](screens/20261108T041029628444Z-2ea2d12781a5.md), baseline C003 `20261108T014214795881Z-2280d24274f4` (217 012).

| Variant | Run | PnL | Δ % | paired t | Penalty | DD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| off | `20261108T041011103309Z-e32c2840e6d0` | 217 012 | 0 | control ok | 350 | 9624 |
| g1 (gated refit replaces `t_pred`) | `20261108T041011124132Z-24909d67d46d` | 207 450 | −4.41 | −1.92 | 300 | 9833 |
| veto (fpt2, v = .5, prefix-selected) | `20261108T041011134682Z-9edca5ab3f71` | 215 143 | −0.86 | −0.42 | 300 | 9300 |
| veto0 (fpt2, v = 0) | `20261108T041011116821Z-b213098f6bc8` | 218 619 | +0.74 | +1.11 | 350 | 9300 |

Observations: the walk-forward results follow the proxy's ranking: the refit is clearly worse, and the vetoes are within about ±1 %. None reaches t ≥ 2. veto0 (+0.74 %, t 1.1) is noise by the repository rule; its grid will not be widened.

Interpretation:
- The lever is not forecast correlation. Under a threshold flip rule, what counts is how often the forecast crosses the threshold and when. C003's R1 coefficients happen to produce a well-timed, low-turnover crossing process on R3, and MSE refits destroy that.
- A future attempt at the gated direction channel should optimize the flip process directly: for example, fit to the proxy objective on the prefix with turnover cost, or use a classifier for "the next ±K move exceeds the flip cost". Either needs a held-out check because of overfitting risk.
- The proxy is a cheap (~1 s) offline screen whose ranking agreed with walk-forward on these four points, but it is not validated beyond them.
