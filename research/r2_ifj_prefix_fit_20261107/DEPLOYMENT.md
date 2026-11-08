# IFJ prefix-fit deployment handoff

This is a train-WF adapter, independent of any full-tape API. Full API work is deferred.

The exact markerless frozen IFJ control (`e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`)
intentionally resolves to `fixed`. The refit arm is the standalone
`experiments/r2-20261107-214500z-ifj-prefix-fit/refit.py`; its only source change is
class metadata `FIT_RECIPE = 'ifj-ols-v1'`. The existing upload server invokes
`experiment.py run` with auto selection, so this marker selects actual prefix fitting
after the new evaluator is deployed. The source retains the original coefficients;
the worker writes new fold fits to separate receipts.

Deploy a self-consistent evaluator snapshot containing:

- `experiment_tools/ifj.py` and the updated `experiment_tools/evaluation.py`.
- The updated `experiment.py` CLI recipe choice.
- Existing simulator, immutable store, cache and split modules from the same snapshot.

The adapter has no runtime dependency on this experiment archive. The worker captures
all `experiment_tools/*.py` as usual; training cache identity includes complete source,
parameters, seed, label contract, prefix, backend and environment. Existing frozen jobs
must retain their source. No service restart or new full replay is requested here.

Before any R2 economic pair, the operator must verify in the **actual deployed evaluator**:

1. Markerless control resolves to `fixed`; the marked source resolves to `ifj-ols-v1`.
2. The marked source still contains the original coefficients; only metadata changed.
3. Synthetic adapter and evaluator tests pass with the deployed Python 3.13 environment.
4. New workers actually copy the new module and evaluator. A health response showing
   only expanding/fold settings does not establish adapter availability.

After that confirmation, remeasure the fixed control and refit arm on identical five
R2 train expanding folds, init .375, data hash `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`,
5ms/20tick/±100/1000/10000 settings. The benchmark reference is IFJ171682 with s5 parity,
not the legacy HB5/VOL score. Require original request/source and all five fit receipts:
`mode=ifj-ols-v1`, strict information endpoints before each scored fold, finite 15-vector,
actual mask/row counts, source hash and initialization metadata. The control receipts
must say fixed. An old server can ignore the new marker and return fixed results; reject
that as an invalid refit experiment. Never work around it by baking future-fold weights.

No such remote economic pair has been run by this work. Current deployed availability
remains **unverified/unavailable**. Existing HTTP summaries without original worker fits
cannot prove server-side refitting. Full PnL remains unavailable/deferred; a fold sum is
only the sum of independently reset train sections.

The original v1 target remains `mid(t+500000)-recorded_mid(t)`, raw-unit OLS with intercept,
no demeaning, absolute 60s warm-up. A `t+5ms` origin requires a separate recipe/ablation.
Insertion EWMA history starts at the extraction prefix origin, while scoring retains the
existing fresh strategy state at each fold. This initialization difference is explicit.
