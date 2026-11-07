# Bounded IFJ adapter design

## Grounding

Evaluator owns immutable run capture, cache materialization and fresh fold accounts. Existing adapter seam is prepare→fit→apply. Frozen IFJ owns feature semantics; live strategy.py now has a different FSET2 contract. Its original recorder already exposes sampled rows and mid-change history, while the fitter uses mid(t+H)-recorded mid(t), not the README's t+5ms target. Insert EWMA dependencies extend to prefix start.

## Alternatives and choice

A: a narrow source-recorder module (`experiment_tools/ifj.py`) validates all frozen strategy-method ASTs, records the captured source, constructs causal labels, fits plain OLS and applies only weights. B: an independent packed market-event extractor recreates ID visibility, insertion EWMA/window state and lag features before the same OLS fit. B could permit independent optimization but duplicates exactly the hardest ordering/state rules, requiring a second correspondence proof; no such optimization is needed for this task. A is selected for source fidelity and bounded interface. A general adapter-registry rewrite is rejected as unrelated scope.

A was independently sketched by gpt-6.1-sol/high in /tmp/ifj-adapter-design-a; B and the comparison were prepared by the lead. User pruning instruction prevents further helper coordination; no extra cross-family judge was spawned. Both designs were screened for duplicate feature ownership, cache-sharing and runtime archive dependencies.

## Usage and signatures

`experiment.py run --config <registered IFJ candidate> --fit ifj-ols-v1`. For the unchanged upload API, candidate source may declare `FIT_RECIPE='ifj-ols-v1'`; markerless e5e5fe control remains fixed. Explicit/marked unsupported source fails closed.

`ifj.resolve(source, requested_fit, protocol)` selects only the explicit/marked recipe. `ifj.prepare(data, cache, start_us, end_us, candidate)` runs source-owned features with order submission prohibited. `ifj.fit(fold, cache, directory)` uses strict information-interval containment and original warm-up/OLS. `ifj.apply(strategy, fitted)` assigns only finite 15-dimensional COEF and INTERCEPT. No transfer of recording state.

## Invariants and acceptance

Fixed feature parameters and all 15 method ASTs define the initial supported contract; policy constants are allowed, policy-body rewrites are conservatively rejected by callback hashing. Training cache includes full captured sources, params, seed, backend/environment and explicit label contract; fold cache also includes actual fold intervals. Source archive paths are test fixtures only, never runtime dependencies. Prefix perturbation/duplicate/availability tests distinguish a correct causal model from a matching implementation mistake. Deployment is distinct from local tests: no economic jobs until the real server proves the recipe in retained worker receipts.

Implementation tightened source validation from the five direct feature methods to all source methods. A modified policy/private helper could otherwise mutate feature state only during scored trading while disappearing in record-only extraction. Policy constants remain adjustable; callback/helper rewrites require separate correspondence review. This conservative bound avoids claiming generic support for arbitrary IFJ forks.
