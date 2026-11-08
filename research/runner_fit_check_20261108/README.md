# Runner fit check: per-fold HB25 refit vs fixed coefficients

Padias / claude-opus-5-5 / high (attribution line detected by `experiment.py run`). Train only, R3 dataset `1021586b…`,
native engine, 5 expanding folds, initial fraction 0.375. Validation/test and runner full-tape numbers were not read.

## Hypothesis

The upload runner's 5-fold WF refits the HB25 1 s forecast (`COEF`, `INTERCEPT`) on each fold's R3 prefix, while local
sprint WF numbers use the file's fixed coefficients. Runner deltas were then measured on a weaker model than the one we
would submit.

## Mechanism (code)

- `runner/service.py` `evaluate()` runs `experiment.py run --config experiments/configs/upload.json --member … --model … --effort …`
  with **no `--fit`**, so `EvaluationSpec.fit = 'auto'`. No header or config changes this.
- `experiment_tools/evaluation.py` `resolve_fit()`: with `fit='auto'`, a source whose `FEATS = (...)` assignment equals
  `hb25.FEATURES` and whose `_features` AST hashes to `620bbb27…` returns `'hb25-ols-v1'` (last line of the function).
  C003 and C006 both match.
- The fold worker then replaces `strategy.COEF, strategy.INTERCEPT` with an OLS fit on the fold's training prefix
  (`evaluation.py`, `hb25.fit`). `FV_COEF` and all other parameters stay as in the file.
- C003's `COEF` was fitted on Round 1 train (source comment), so fixed-fit WF has no R3 look-ahead in the forecast;
  `FV_COEF` was fitted on R3 `[0, 1350 s)` (sprint/README.md), hence `--model-available-us 1350000000`.

## What was run

Byte copies of `sprint/laneL/{c003_base,tb75s,c003_fc75os100,c006_base}.py` (the files uploaded to the runner),
registered under hypothesis `r3-20261108-044500z-runner-fit-check`, then for each `<name>`:

```bash
research/runner_fit_check_20261108/run.sh <name> auto    # = runner: experiment.py run --config … (fit auto -> hb25-ols-v1)
research/runner_fit_check_20261108/run.sh <name> fixed   # + --fit fixed --model-available-us 1350000000
uv run python experiment.py paired <variant run> --baseline <c003 run of the same fit>
```

## Results

Per-fold PnL. "Runner" is from `sprint/laneL/runner_out/*.json`.

| Strategy | Fit | Run | F1 | F2 | F3 | F4 | F5 | Total |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C003 | runner | `…f7a22a2a0599` | 27 601.53 | 34 859 | 65 071 | 26 417 | 40 391 | 194 339.53 |
| C003 | local auto | `20261108T034327796748Z-8441a86d95de` | 27 601.53 | 34 859 | 65 071 | 26 417 | 40 391 | 194 339.53 |
| C003 | local fixed | `20261108T034516858541Z-7b3c86807cec` | 27 010 | 41 347 | 71 905 | 29 355 | 47 395 | **217 012** |
| C006 | runner | `…6bb716f7c20e` | 27 164.53 | 30 233 | 67 625 | 26 364 | 43 232 | 194 618.53 |
| C006 | local auto | `20261108T034909081456Z-ff3c671a26a3` | 27 164.53 | 30 233 | 67 625 | 26 364 | 43 232 | 194 618.53 |
| C006 | local fixed | `20261108T034735809926Z-185226d0c7e2` | 27 643.53 | 44 552 | 74 093 | 28 172.03 | 46 557 | **221 017.56** |

Local auto reproduces the runner exactly on every fold (also for tb75s and fc75+os100). Fixed fit is +22.7k (C003)
and +26.4k (C006). Under refit C006 − C003 is only +279; under fixed fit it is +4 006.

Variant deltas vs C003, same fit on both sides:

| Variant | Fit | Total | Δ | Fold Δ | Folds won | Paired t |
| --- | --- | ---: | ---: | --- | --- | ---: |
| tb75s (`TB_MAX` 75, `TB_US` 500 ms) | auto (runner) | 197 718 | +3 378 | +492 / +14 / +225 / +142 / +2 505 | 5/5 | +1.37 |
| tb75s | **fixed** | 217 564 | **+552** | −107 / −869 / −441 / −299 / +2 268 | **1/5** | **+0.17** |
| fc75 + os100 | auto (runner) | 196 646 | +2 306 | +248 / +59 / +203 / +153 / +1 643 | 5/5 | +1.47 |
| fc75 + os100 | **fixed** | 215 634 | **−1 378** | −189 / −1 248 / −361 / −204 / +624 | **1/5** | **−1.15** |

Fixed runs: tb75s `20261108T034600733595Z-2580c385902b`, fc75+os100 `20261108T034649400325Z-45acd2fbaaee`.
Paired outputs are in `out/paired_*.txt`.

## Verdict

Confirmed. The runner evaluates HB25 strategies with a per-fold R3-prefix refit, a model about 23k weaker than the
fixed coefficients we submit. Runner deltas do not transfer: both "5/5" exposure limiters become 1/5 under fixed fit,
with only fold 5 positive (one block at 3390 s). None of them reached |t| ≥ 2 even on the runner. Runner results
for HB25 strategies are evidence about the refit model, not the submitted one.

## Making the runner use fixed coefficients

`runner-fixed-fit.patch` (not deployed) adds optional headers `X-Fit: fixed` and `X-Model-Available-Us: <us>`; the
evaluator then gets `--fit fixed --model-available-us <us>` and still rejects provenance after the first validation
fold. Default behaviour is unchanged. For C003/C006 send `X-Model-Available-Us: 1350000000`.

Without redeploying, writing `FEATS: tuple = (...)` (annotated assignment) makes `resolve_fit` return `fixed` because it
only scans plain `Assign` nodes. That bypasses the evaluator's provenance check, so treat it as a loophole to close,
not a workflow.
