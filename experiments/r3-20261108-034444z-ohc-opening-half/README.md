# r3-20261108-034444z-ohc-opening-half

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T035423913324Z-527f394b31f5](../runs/20261108T035423913324Z-527f394b31f5/outcome.json) | r3-20261108-034444z-ohc-opening-half-p | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T035423915478Z-a0bc1fec99dd](../runs/20261108T035423915478Z-a0bc1fec99dd/outcome.json) | r3-20261108-034444z-ohc-opening-half-m2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 191542 | 1299 | 150 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38308.4 | 5107.79 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16649.0; F2: 34466.0; F3: 78020.0; F4: 21738.0; F5: 40669.0 |
| [20261108T035423956640Z-539044a627d4](../runs/20261108T035423956640Z-539044a627d4/outcome.json) | r3-20261108-034444z-ohc-opening-half-m1 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 207644 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41528.8 | 5537.18 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25871.0; F2: 40198.0; F3: 71071.0; F4: 29281.0; F5: 41223.0 |
| [20261108T035423963824Z-4cc2a825fbb4](../runs/20261108T035423963824Z-4cc2a825fbb4/outcome.json) | r3-20261108-034444z-ohc-opening-half-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T035440905419Z-307671f62941](../runs/20261108T035440905419Z-307671f62941/outcome.json) | r3-20261108-034444z-ohc-opening-half-run | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 200317 | 9624 | 150 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 40063.4 | 5341.79 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 24509.0; F2: 36727.0; F3: 70719.0; F4: 27801.0; F5: 40561.0 |
| [20261108T035441309676Z-09151ab0f020](../runs/20261108T035441309676Z-09151ab0f020/outcome.json) | r3-20261108-034444z-ohc-opening-half-flip | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 197783 | 9724 | 150 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 39556.6 | 5274.21 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 22750.0; F2: 33088.0; F3: 69682.0; F4: 24315.0; F5: 47948.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If calm reducing-side quotes are split into a closing order and an opening order behind it, and only the opening order is removed when the forecast opposes the position it would open (s_O*(pred+fv) < -0.3), paired fold PnL improves >=2% with t>=2 vs C003 because adverse opening fills on sweeps are avoided while the closing queue slot is kept

Mechanism: _side with OHC_MODE>=1: closing qty c=min(200,max(0,-s*I)) then opening qty sent after it at the same price (mode 1) or one tick worse (mode 2); adv_O cancels/reduces only the queue tail beyond c, re-arm after 100 ms (Fable 01 F3). Gated state unchanged.

Baseline: [request](../runs/20261108T014214795881Z-2280d24274f4/request.json), [outcome](../runs/20261108T014214795881Z-2280d24274f4/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': 850.0, 'max_drawdown': 12030.0, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: OHC_MODE=0 reproduces C003 exactly; OHC-P (split, never remove) must reproduce C003 economics; OHC_SIGN=-1 flipped condition must lose

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

**Decision: refuted; archive. Family closed per the preregistered stop rule (OHC-1 and OHC-3 both fail).**

Implementation: Fable design 01 §F3 / 03 §2 X3, coded by Codex `gpt-6-astra` (reasoning high) from a spec written and reviewed by `claude-opus-5-5` (high), which also ran every measurement. Kwargs: `OHC_MODE` (0 off, 1 same price, 2 opening one tick worse), `OHC_TH=.3`, `OHC_SIGN` (−1 = sign-flip control), `OHC_NEVER` (parity control), `OHC_RUN` with `OHC_QRUN=3646` (pooled market-only `D_s(3)` q75 over callbacks of train `[0, 1011.6 s)`, prefix-only), `OHC_REARM_US=100 ms`, `OHC_TOPUP_MIN=20`, `OHC_MODIFY=1` (shrink the straddling order with `modify_order`, which keeps its queue position). Prefix smoke checks (first 400k train rows): [smoke-prefix.md](smoke-prefix.md). They show disabled = parent byte-for-byte, and native = Python for mode 1 with 46 confirmed modifies.

Walk-forward screen [screens/20261108T035455517594Z-26b21343450f.md](screens/20261108T035455517594Z-26b21343450f.md), baseline C003 `20261108T014214795881Z-2280d24274f4` (217 012):

| Variant | Run | PnL | Δ % | paired t | Penalty | DD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| off | `20261108T035423963824Z-4cc2a825fbb4` | 217 012 | 0 | control ok | 350 | 9624 |
| P (split, never remove) | `20261108T035423913324Z-527f394b31f5` | 217 012 | 0 | — (fold-for-fold identical) | 350 | 9624 |
| m1 (core) | `20261108T035423956640Z-539044a627d4` | 207 644 | −4.32 | −1.52 | 350 | 9624 |
| m2 (O one tick worse) | `20261108T035423915478Z-a0bc1fec99dd` | 191 542 | −11.74 | −1.93 | 150 | 1299 |
| run (m1 + runway) | `20261108T035440905419Z-307671f62941` | 200 317 | −7.69 | −2.69 | 150 | 9624 |
| flip (sign-flip control) | `20261108T035441309676Z-09151ab0f020` | 197 783 | −8.86 | −3.75 | 150 | 9724 |

Observations:
- OHC-P reproduces the parent fold for fold, so the equal-ready FIFO assumption holds: a closing order plus an opening order sent in the same callback trade exactly like one order of the combined size. The two-order structure is a sound base for future opening-half work.
- `explain m1 --baseline`: Δ −9368 = spread capture −8673, carry −695. Markout-PnL Δ at 0.1 s −6028 (t −6.09), at 1 s −10514 (t −1.62). The passive lots removed under `s·(pred+fv) < −.3` were profitable at short horizons, so the forecast band (.3, .6) does not identify adverse opening fills.
- The sign-flip control loses more than m1 (−8.9 % vs −4.3 %), so the condition has some direction. But removing opening liquidity costs more in either direction than it saves.
- m2 cuts sampled DD from 9624 to 1299 and penalty to 150, at −11.7 % PnL. That is a tradeoff, not a pass (same reading as `CLOSE_ONLY_IMPROVE`, E09).

Interpretation: in calm, C003's opening-half passive fills are net positive on average even when the forecast mildly opposes them. Not run: the R-25 opening-lot markout diagnostic (D-4). The walk-forward runs cost ~9 s each, so the trading test was run directly. Reserved follow-ups (alarm condition, learned adverse-selection model) stay closed unless a diagnostic shows a strong conditional effect.
