# BB research ledger

Started 2026-11-07 18:41:49 UTC. Team member Dominik Huml; AI gpt-6.1-sol; reasoning xhigh.
Scope: scratch only under /tmp/push1m/BB; max two worker processes; no Git changes or submissions.
Parent HB8 source SHA256: e1cfb6f564f6d8abc7ae9e4710987ee817d3d8d418a66c27240940924250c257.

Verification plan: flags off must reproduce exact HB8 accounting on a; native same-tape comparisons on R1 a/b/c, full old tape and AC independent-price seeds6101–6103/7101–7104. Causal online labels only after maturity; bounded callback/state. PnL, volume, inventory and penalty are observable outputs. These are development and model stress results, not independent holdout evidence.

## 1. Baselines and diagnostic sampling
Hypothesis: the value of touch fills in forecast step-back states distinguishes profitable R1 avoidance from synthetic missed volume; forecast-tail calibration may provide a simpler causal policy gate.
Mechanism: unchanged HB8 with 100ms observations and private fill records; run frozen queue_mm on identical independent-price seeds. Native runtime reused read-only from AC, physically capped R1 train prefix.
Actual result: running; no result yet.

## 2. Joint policy attenuation (BB01)
Hypothesis: weak realised tail forecast value identifies regimes where queue turnover beats forecast placement. Scaling only the forecast is insufficient because HB8 edges and ENTRY retain their selection effect.
Mechanism: BB_MODE=1 smooths the existing causal tail-calibration ratio, maps a configured interval to gain [0,1], and interpolates FAIR_K, ENTRY and edges jointly to exact queue_mm fair/edges. Takes are disabled while attenuated. BB_MODE=2 instead observes the future 1s markout of touch prices in states where HB8 steps back and queue_mm would touch; positive skipped-touch value reduces forecast reliance. Flags off retains HB8.
Planned screening: tail thresholds (.75,.9), (.8,.9), hard .9; time constants 30/60/180s. Skipped-value transitions .06→.12, .10→.15, .10→.20 ticks, time constants 120/180/300s. Screen a and independent seed6101; selected configs then b/c/old and all seven independent seeds. These parameters are research choices, not fitted forecast coefficients.
Actual result: pending baseline completion. Source build.py reproduces bb01.py.
