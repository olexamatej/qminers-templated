# Prefix fit evidence

Dominik Huml / `gpt-6-astra` / high. This is a fit and numerical verification artifact, with no economic PnL claim. Registration and the frozen hypothesis are in the parent experiment report and contract.

Source commit before measurement: `42b5b3a2fc3e36eb61c99917d2206c7b6a5c760c`. `source/` captures all trainer, contract, baseline and recorder source bytes before fitting; `fit-request.json` captures their hashes before measurement. No raw market arrays are retained here.

Run command (shared Python environment):

```sh
/home/dev/projects/personal/qminers-templated/.venv/bin/python experiments/r2-20261107-225600z-hmm-regimes/fit_models.py --cache /tmp/ifj-insert-information-diagnostic/prefix.npz --out experiments/r2-20261107-225600z-hmm-regimes/fit --workers 5
```

Five independent emission fits ran in five processes, each with BLAS threads set to one. The fit took 4.387 seconds. A rerun must use a fresh output directory; the CLI refuses to overwrite fitted evidence.

The cache SHA matched the contract, and the recorder's `_features` AST exactly matched the frozen baseline. Baseline coefficients, intercept and clip were extracted from its AST and prediction arithmetic preserved its accumulation order. The full cache contains 25,459 prefix observations. The emission fit uses 24,323 observations, starting at 60,004,113us and ending at 1,349,960,135us. Calibration uses 24,310 forward-filtered observations, with the last label ending at 1,349,790,808us, strictly before both the last observed mid-change (1,349,807,420us) and 1,350,000,000us.

| Emission fit | EM iterations | Initial log likelihood | Final log likelihood |
| --- | ---: | ---: | ---: |
| full K3 | 9 | -100958.053495 | -48624.919360 |
| a01 K1 | 2 | -206864.795773 | -206864.795773 |
| a08 no price | 20 | -24201.396481 | 6266.747257 |
| a09 no flow/depth | 10 | -79917.130459 | 13614.541220 |
| a10 K2 | 6 | -150361.859868 | -60637.998324 |

Likelihoods across different feature dimensions are not a ranking. Every model had sufficient state mass: no final degeneracy warning and no calibration fallback. All iteration likelihoods, effective masses, calibration masses, model-array hashes and deterministic implementation choices are in `fit-evidence.json`.

The eleven-model JSON SHA256 is `bc54758fa1d106148d5cb91b4da5a1fdc4e4cfef7685a66e203bd353610d9a1d`. An identical convenient copy is at `/tmp/qminers-hmm-fit-20261107/models.json`. Exactly ten ablations accompany `full`; baseline and disabled are the runtime generator's responsibility.

Verification:

```sh
/home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -p test_hmm_training.py -v
```

Eight tests passed. They cover exact likelihood via hidden-path enumeration; K1 closed-form MLE; seed determinism; finite, normalized and causal forward posteriors; strict label purge and out-of-prefix suffix invariance including fitted parameters; emission ordering; mass<200 fallback and ridge/constrained calibration; IID memory removal; and the actual saved eleven-model schema, constrained coefficients, emission reuse and channel flags.

Runtime/offline agreement, disabled economic parity, native/reference engine checks and remote economic evaluation belong to parent integration and were not run by this trainer worker. No model was selected using scored PnL.
