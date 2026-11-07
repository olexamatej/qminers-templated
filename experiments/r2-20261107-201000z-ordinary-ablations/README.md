# Ordinary-volatility execution ablations on Round 2

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-201000z-ordinary-ablations / 2 |
| Member / exact model / reasoning effort | LufyCZ / gpt-6.1-sol / xhigh |
| Branch | experiments/r2-20261107-201000z-ordinary-ablations |
| Created | 2026-11-07 20:10 UTC |
| Parent evidence | [Ordinary volatility and execution capture](../r2-20261107-193300z-noncrash-volatility/REPORT.md), [HB5-R2 reference](../r2-20261107-191000z-hb8-params/README.md) |
| Primary baseline | HB5-R2 reference: MAX_POS 50, PULL_TH 0.6, original HB5 forecast literals; exact source in ../r2-20261107-191000z-hb8-params/hb5_r2ref.py |
| Context control | Original HB5, MAX_POS 100 and PULL_TH 0 |
| Scope / decision | Registered controlled execution-allocation ablations; not run, no promotion/submission |

## Hypothesis and causal mechanism, before measurement

Selective allocation of the existing HB5 forecast to passive quotes and IOC execution can improve Round 2 walk-forward PnL relative to the stronger HB5-R2 reference. Related ablations isolate (Q) avoiding inventory-increasing quotes against the forecast while retaining reduction orders, (I) removing individual IOC gates, and (R) a bounded 30-second reversal input to passive fair value. Historical ordinary-period fill marks motivate these mechanisms but do not establish executable improvements. No hindsight crash exclusion enters trading or scoring.

Primary evidence is the current locked Round 2 train CSV 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. The entire public tape has prior exposure, including parent descriptive analysis. This benchmark opens no new validation/test window. The current reference parameters were already selected in prior research and remain fixed here.

## Fixed benchmark protocol

Run the repository evaluator, default five expanding windows with initial train fraction 0.375, wholly within train [67,3600000000) microseconds. Score [1350000041,3600000000) across five ~450-second reset accounts. Inspect --plan-only first. Each fold reconstructs the market book/FIFO from its prefix; cash/inventory/orders/features/calibration reset, and warm-up inside the scored window counts.

Use --fit fixed --model-available-us 67 for every policy, including both controls. The unchanged literal forecast was trained on historical Round 1 before Round 2 existed; 67 is the declared availability at R2's first event. There is no coefficient fitting, target fitting, scaling, feature selection or extra embargo in this execution-isolation experiment; do not claim coefficient OOS refitting. Slow reversal uses only the last known midpoint at or before now-30s and has a 30-second warm-up. Native engine; 5 ms actions, public depth 20, penalty-free +/-100, hard potential limit 1000, penalty 10000/s, no fees. All variants retain the 50-lot strategy cap, existing fill guard/unwind/pending-action accounting and the same forecast. Original HB5 is explicitly a different-cap context control.

## Predeclared suite and implementation boundary

Use one standalone HB5-R2 source copy with explicit optional controls, all disabled by default. Default copy must exactly match every SimulationResult field of the untouched reference in all five folds before interpreting any change.

- Q10/Q20: against-sign prediction threshold 0.1/0.2 ticks. Set PULL_TH=0 so the old symmetric pull no longer removes reduction exits. Cancel quotes on a currently increasing side when the forecast opposes them; reduction-side new and retained quote quantity is limited to current reducible inventory, including same-side outstanding exposure and cancel-in-flight orders. Cancellation latency still permits previously live orders to execute. IOC policy is unchanged.
- I-TIME: TSL_MIN_US=0 only.
- I-DEPTH: OPPQ_LO=0 only.
- I-CAL: CAL_MODE=0 only.
- I-ALL: all three gate changes together, with the same passive policy, inventory cap and take threshold.
- R02/R05: add clip(REVERT_K * (mid_asof_30s_ago - current_mid), -0.25, +0.25) ticks to passive fair value, REVERT_K=0.02/0.05. Keep the fast predictor and IOC decisions unchanged. The gains bracket the existing approximately -0.02 long-lag forecast coefficient without fitting to new results. Reuse the existing bounded/trimmed midpoint history; no new horizon fit.
- BASE: untouched HB5-R2 file.
- ORIGINAL: untouched original HB5.
- PARITY: variant copy with default parameters.

Budget: these 11 configurations, plus at most one predeclared combination. A family supports follow-up only if aggregate PnL improves >=5% AND >=1000, wins >=3/5 paired folds, has >=4/5 positive folds, penalty <= baseline+500, and maximum fold sampled drawdown <=1.10*baseline. Among two strengths choose higher aggregate subject to that risk rule; if within 2%, prefer weaker intervention. If at least two families independently pass, run one combined candidate using their selected controls (keep other defaults). No further tuning after results.

Record all outcomes and failures. Compare only identical protocol/plan/source/environment, using experiment.py compare against the newly captured BASE; historical totals are context only because evaluator/build tooling has changed. Report total PnL, paired fold differences, drawdown, penalty, fills/volume and runtime. Totals sum five reset accounts over 37.5 minutes, not a continuous full-round PnL.

## Validation and preservation

Small tests must cover reduction-order size, cancel-in-flight reservation, retaining risk-reducing exits, reversal sign/cap/as-of boundary/warm-up, unchanged feature contract, and exact default replay parity. Source/candidate identity freezes before economic measurement. Preserve the standalone experimental implementation and every runner record, then refresh the generated catalog and merge with --no-ff. No active-strategy edit, policy promotion or submission is preauthorized by this train-only benchmark.

## Results

Not run at registration.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 / registration | LufyCZ / gpt-6.1-sol / xhigh | Lock reference, fit recipe, suite, budget and risk/selection rule | not run |

Implementation check: the first unit pass found that a direct _side fixture retained the initializer lim=(100,100), before the real public callback sets the strategy cap to 50. The fixture now reproduces that caller precondition. This was a fixture error before candidate publication/economic measurement, not a measured trading change.
