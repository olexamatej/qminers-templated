# r3-20261108-034000z-M03-maker-economics

Who: olexamatej / gpt-6.1-sol / high.

## Hypothesis

Opening-only Improve/Touch/Wait selector improves whole-policy PnL despite failed label gate

Mechanism: Reserve closing quantities against all outstanding same-side orders; fit action values per expanding prefix and change only newly submitted opening prices

Baseline: [request](../runs/20261108T032151840118Z-b932d9b73848/request.json), [outcome](../runs/20261108T032151840118Z-b932d9b73848/outcome.json). Frozen strategy SHA-256: `8ae044a248c234fe0a7e2387b808294792155e4666adfe61f3d1cfd0b5584d8a`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `hb25-all-trades-ols-v1`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': 3, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: M00 OFF exact parent and M02 reversed Improve/Touch preference; no grid

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Not run. Decision: pending. The copied source has no new behavior until edited.

Expose the mechanism in `strategy.py` as a constructor keyword whose default keeps the parent behavior, then measure everything in one step (publishes the hypothesis, registers variants, reuses the comparable baseline or measures `baseline.py`, writes `screens/<id>.md`):

```bash
python experiment.py try r3-20261108-034000z-M03-maker-economics --variant off --variant on:FLAG=1
python experiment.py explain <variant-run> --baseline 20261108T032151840118Z-b932d9b73848
```

Keep baseline.py unchanged; never relax comparison checks to reuse an incompatible score. Record the decision here with links to the screen file. Manual equivalent:

```bash
python experiment.py run --config experiments/configs/r3-20261108-034000z-M03-maker-economics-baseline.json --fit hb25-all-trades-ols-v1 --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us 0
python experiment.py run --config experiments/configs/r3-20261108-034000z-M03-maker-economics-C001.json --fit hb25-all-trades-ols-v1 --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us 0
python experiment.py focus --baseline 20261108T032151840118Z-b932d9b73848 --min-gain-pct 2.0 --min-gain 0.0 --min-t 2.0 --min-wins 3
```
