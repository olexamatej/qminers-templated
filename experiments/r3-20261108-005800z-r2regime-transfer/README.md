# r3-20261108-005800z-r2regime-transfer

Who: Dominik Huml / claude-opus-5-5 / high.

## Hypothesis

Pokud nahradím joint6 souborem r2-regime (strategies/hybrid_mm_r2_regime.py), zlepší se R3 train WF PnL proti joint6.

Mechanism: r2-regime má oddělený volatilní stav s takes bez post-change wait; na R3 je ~75 % edge ve volatilním režimu.

Baseline: [request](../runs/20261108T004901115046Z-62e7e4d6021b/request.json), [outcome](../runs/20261108T004901115046Z-62e7e4d6021b/outcome.json). Frozen strategy SHA-256: `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': 3, 'max_penalty': None, 'max_drawdown': None}; unset risk budgets use baseline values; unset min_wins means ceil(0.6 * folds). No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: baseline.py zůstává bajtově joint6 (1d9c33c2) a musí reprodukovat 165590.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Not run. Decision: pending. Draft is not registered. The copied source has no new behavior until edited.

Register this report on main before measurement; develop on `experiments/r3-20261108-005800z-r2regime-transfer`. Publish hypothesis and both candidate drafts after implementing; preserve all attempts. Keep baseline.py unchanged. If evaluator identity changed, run this matched baseline and use its new run ID in focus; never relax comparison checks to reuse an incompatible score.

```bash
python experiment.py run --config experiments/configs/r3-20261108-005800z-r2regime-transfer-baseline.json --fit fixed --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us 0
python experiment.py run --config experiments/configs/r3-20261108-005800z-r2regime-transfer-C001.json --fit fixed --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us 0
python experiment.py focus --baseline 20261108T004901115046Z-62e7e4d6021b --min-gain-pct 2.0 --min-gain 0.0 --min-wins 3
```
