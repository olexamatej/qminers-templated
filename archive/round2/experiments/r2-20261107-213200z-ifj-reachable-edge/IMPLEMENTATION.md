# Family A implementation

Implemented by Dominik Huml / `gpt-6-astra` / high on 2026-11-07.
Parent: `../r2-20261107-205200z-insert-fair-jump-mm/strategy.py`, verified SHA-256
`e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`.
Family source SHA-256: `3a6bbf3f4d8ee5cbca1680062deb4c411e7e014e8c1ffc185256ff3605b1d45c`.

Workspace preflight reported `observed`: exact requested root,
branch `experiments/r2-ifj-astra-20261107`, HEAD
`3d9571e85321382d0a409a6c682c45d5eaccd7e1`. Existing dirty index/report,
campaign state, another family and client receipts were preserved. Cached remote
refs may be stale; preflight did not fetch or verify runtime readiness.
Only the four implementation deliverables in this directory were written.
The preregistration README is unchanged by this implementation.

## Hypothesis and mechanism

The preregistered hypothesis is that marginal-price-aware IOC reach improves
execution of the existing forecast without increasing the position band.
No economic result is claimed here.

Original take eligibility remains unchanged: forecast threshold, regime-specific
margin (and optional reducing-side margin), spread, touch liquidity, cooldown and
unwind checks. On an eligible callback in an enabled regime:

1. Compute take fair value as current market midpoint plus the original take
   forecast. This is not the passive `FAIR_K`-scaled fair value.
2. Scan the opposite book, best first, ignoring user-owned orders. Count distinct
   market price levels, aggregating all individual market orders at each level.
3. Admit a price only if `sign * (fair - price) > original_effective_margin +
   REACH_HAIRCUT`. Equality fails. Stop at the first failing level or after
   `REACH_MAX_LEVELS` admitted levels. Gaps count as one observed level, not one
   tick; the price edge still constrains how far a gap can be crossed.
4. Send at the worst admitted visible price. With depth sizing enabled, cap the
   original quantity at `floor(REACH_DEPTH_FRACTION * admitted_visible_lots)`.
   A zero-lot result or no eligible price sends nothing and does not consume
   cooldown or cancel quotes through the take path.
5. The original `_take` retains pending-take/sniper exclusion, quote cancellation,
   same-side exposure subtraction, `MAX_POS`, `TAKE_MAX`, order tracking and
   cooldown updates. The optional quantity cap can only reduce its quantity.

`REACH_ENABLED=0` bypasses the mechanism and executes the exact original
three-argument `_take` calls, prices and sizing. Its new optional argument defaults
to `None`. Outside the selected regime the same original path is used, including
any existing `TAKE_SLIP_TH` behavior. Inside the selected regime, visible-price
selection replaces the slip heuristic; slip is not swept.

Forecast features, coefficients, online feature history, passive quoting,
volatility calculation, unwind, fill guard, private lifecycle and sniper remain
unchanged. `MAX_POS=100`, `TAKE_MAX=200`, `CAP_EXTRA=0`; there is no band shrink or
capacity sweep. Original handling of pending quote cancellations is inherited,
including its latency exposure; this change does not repair or strengthen that
risk policy. Passive order outcomes can change indirectly when changed IOC fills
change inventory, but the passive decision code is identical.

All inputs are available at the current public callback; there is no lookahead,
new fit, delayed label or future tape access. A 5 ms delayed fill is not guaranteed:
visible liquidity can disappear or change before arrival. The price limit bounds
execution price; the observed depth cap does not guarantee execution quantity.
The current public depth is 20 ticks per side, so hidden deeper liquidity is never
used to choose a limit. Runtime adds one bounded-visible-book scan per eligible
take and no retained state.

## Configuration manifest

`configs.json` is a list of `{name, params}` class-constant overrides, not
constructor kwargs. The coordinator should materialize constants into each
standalone uploaded source before hashing it, using its existing uploader.

There are 72 enabled combinations: haircuts `{0, 0.35}` ticks × maximum levels
`{1, 2, 4}` × depth fractions `{0, 0.25, 0.5, 1}` × regimes `{0, 1, 2}`.
Fraction `0` means no depth cap. Regimes mean both / calm only / gated only.
Names encode each coordinate and begin `A_`. The 73rd entry, `A_disabled`, sets
only `REACH_ENABLED=0`. No entry changes an original constant. Zero haircut still
requires the original calm/gated safety margin at every crossed price.

## Verification and measurement limits

Selected verification: L0 public callback examples and disabled-control differential
history; L1 finite exhaustive marginal-price, side-symmetry and quantity-cap cases.
The eight unittest cases pass, including 108 edge/depth combinations, both signs,
duplicate price orders, user-order exclusion, price gaps, empty/zero depth,
position endpoints, other exposure, pending takes, regime routing, cooldown,
100 public callbacks with private fills/cancels, and original constant/method AST
checks. These are synthetic behavior checks, not an economic simulator run or
formal proof. No tape was opened or PnL measured.

Reproduce from repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r2-20261107-213200z-ifj-reachable-edge -p test_family.py -v
```

Result: **8 tests passed**. The ordinary repository strategy loader also loads the
standalone file as `InsertFairMM`. Remote sandbox acceptance and disabled-control
fold-metric parity still require the coordinator's uploader; no jobs were submitted.
All economic measurement belongs exclusively to Lufy's remote runner. The
user-authorized full-tape result remains unavailable while that API exposes only
walk-forward; a fold sum is not continuous full-tape PnL. No source promotion,
competition submission, commit, catalog or campaign-state mutation was performed.
