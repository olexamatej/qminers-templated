# R3 lessons → R4 playbook (Dominik Huml / claude-opus-5-5 / high, 2026-11-08)

Current R3 recommendation: **C003** (`strategies/hybrid_mm_r3_regime_fv.py`), not C006. C006 missed the WF screen; its marginal train gain does not establish a promotion. See [correction, uncertainty source and Arena record](R3_CANDIDATE_CORRECTION.cs.md). Submission is exclusively Dominik Huml’s decision.


## What moved PnL in R3 (WF Σ on train, 5 expanding folds, fraction 0.375)
1. **Pick the right base model first**: r2-regime beat joint6 by +25% WF and +6% on validation. Replay every past incumbent on the new tape before any research (`sprint/r4/bootstrap.sh`).
2. **New information beats tuning**: insert-price fair value (C003) added +5% WF and +16% validation vs r2-regime. Every tuning or recalibration lane we tried gave 0% or less.
3. Nothing else cleared the screen (≥2%, ≥3/5 folds): follow trigger, regime recalibration, HB25 refit, passive guard, calm MM changes, feature cleaning, order age, and the R3 residual features (+1–2%).

## How the models make money
- They sit at |inv| = 100 almost all the time, so they act as directional flippers. ~70–75% of PnL comes from volatile-regime takes.
- Pulling inventory to zero in calm periods loses money. Penalties are negligible (<1k).
- Oversize on jumps is dead. Jumps are slow cascades with a median of 3.5 s.
- Ceiling: a perfect 1 s forecast gives +54%, a 5 s forecast +17%. The limit is forecast quality at 0.5–1 s, not size.

## Process rules that worked
- Fix the acceptance rule before measuring: beat the incumbent in both train halves, penalty not growing, and the off-switch reproduces the baseline exactly.
- Stop a lane immediately when the residual corr of its new feature is < 0.05 (lane G took 10 min to kill instead of 40).
- Prefer one continuous native train replay for screening (~1 min) and WF only for the top 1–2 candidates.
- Log every lane in `sprint/README.md`, including failures. Commit at least every 30 min.

## R4 day-zero checklist
1. `sprint/r4/bootstrap.sh data/round4.csv.gz 4` runs 6 past models + C003 refit on fold-0 and full train, and prints a table.
2. Register the dataset and the experiment (`experiment.py dataset`, `experiment.py idea`), then WF the top 2 (`sprint/wf.sh` pattern).
3. Run the 25 s window dissection (`sprint/windows.py`) on the winner to see where it loses.
4. Only then add new-information lanes. Tuning comes last.
