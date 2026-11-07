# Frozen R2 train candidates

Prepared by Dominik Huml / gpt-6.1-sol / low on 2026-11-07.
This is user-authorized artifact preparation, not a new hypothesis search,
validation, promotion, final selection, or submission. No validation/test replay
or submit_strategy.py was run. The source worktree was used read-only.

The requested mechanism is one HB25 OLS refit over R2 train [67, 3600000000) µs,
shared by K1, vol21, tsl0 and HB5. The expected artifact is unchanged execution
logic with literal COEF and INTERCEPT. The success criterion is contained fit
information intervals, exact two-constant diffs, runnable K1 and static compliance;
PnL improvement is not a success criterion.

## Fit

`fit.json` contains all 25 coefficients and the intercept, with the original
hb25.fit metadata. OLS includes an intercept and removes the training target
mean before fitting, exactly as in the supplied recipe. No scaling or search.
The synthetic fold validation interval [3600000000, 3600000001) is only the
fit adapter's overlap guard; it was never replayed.

- Training rows: 1290711; rank: 26.
- First/last training timestamps: 60000857 / 3598990512 µs.
- Intercept: 0.034226161340865514.
- Removed target mean: 0.003825798339054986.
- Packed mask SHA-256: 95b1af98824c5b965db3cc37212af05825755bfecd10b96aa1c0247c3a9ea7ce.
- Maximum selected information_end: 3599995512 µs < 3600000000.
- Minimum selected information_start: 857 µs >= 67.
- Last market observation: 3599997532 µs < 3600000000.

`prepare` received end_us=3600000000. The mask requires feature dependency
start >=67, label end <3600000000 and label_available. The label includes
1.005 seconds. Data at or beyond the cutoff did not enter replay or fitting.
The complete CSV was read for its required identity hash only, without economic
analysis outside train. Temporary market/features/label caches were deleted.
See `containment.json` for the retained boundary assertions.

## Sources and diffs

`sources.json` records source paths and exact SHA-256 identities. Each `.diff`
changes only the COEF and INTERCEPT literal values. Normalizing these two AST
values gives identical source and frozen ASTs. All other bytes are preserved,
including the inherited R1 coefficient comment, which no longer describes the
new literals. `fit.json` is authoritative for their provenance.

## F5 execution sanity

Both strategies ran once on [3150000008, 3600000000) µs using the native engine,
market-only prefix reconstruction, a cold strategy/account and no full logs.
Settings and complete result objects are in `sanity.json`.

| K1 coefficients | PnL | Penalty | Filled order IDs | Traded volume |
| --- | ---: | ---: | ---: | ---: |
| Full R2 train frozen fit | 21290 | 0 | 875 | 87466 |
| Supplied original fold 5 fit | 20508 | 0 | 844 | 84406 |

PnL difference is +782. Full-train fitting includes F5 information, so this is
an in-sample execution sanity only, not OOS or candidate confirmation.
`k1_fold5_sanity.py` and `fold5_fit.json` preserve the exact sanity control.

## Static checks and reproduction

`static_checks.json` reports all four candidate files passing the requested AST
name/attribute/import checks and the 1 MiB limit (29666–32315 bytes). Imports are
only math, simulator.models and simulator.strategy. This is local static evidence,
not organizer sandbox acceptance, runtime budget verification, or validation.

The one-shot `build.py` checks the native backend and input SHA, prepares and fits,
checks containment, freezes and diffs sources, scans candidates, then runs sanity.
It refuses to overwrite an existing fit. Reproduction requires a fresh output
directory with a copy of build.py and the supplied L checkout/environment:

```bash
PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first \
/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/.venv/bin/python build.py
```

`provenance.json` records recipe/environment identities. `manifest.json` hashes
all other files in this directory; it excludes itself to avoid a recursive hash.
