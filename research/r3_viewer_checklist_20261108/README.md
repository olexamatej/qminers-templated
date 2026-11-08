# R3 incumbent: backtest viewer checklist

## Diagnostic plan, recorded before the observer replays

2026-11-08. LufyCZ / gpt-6.1-sol / high (detected by the repository attribution helper).
This applies the [checklist](../../experiments/FUTURE_STRATEGIES.md#backtest-viewer-checklist--questions-before-trusting-a-better-score)
to existing frozen strategies; it changes no trading policy and makes no promotion claim.

Target: active `r3-regime-fv`, C003, strategy SHA-256
`2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec`.
`experiment.py focus` identifies it as the top development score in its compatible
R3 fixed-fit cohort. Parent: C001 r2-regime. Original runs:
[C003](../../experiments/runs/20261108T010012657393Z-b7a8413552ad/outcome.json),
[C001](../../experiments/runs/20261108T005753577807Z-54b02ed91e21/outcome.json).
The original pair passes `experiment.py compare`: 217012 versus 206293, +10719,
winning 4/5 folds. These scores are reset-account fold sums, not a continuous replay.

Budget: exactly two native expanding walk-forward evaluations, one per frozen source,
with the existing `--observe-execution` observer. Five folds, initial train fraction
0.375, fixed coefficients; C003 model available at 1350000000 us, C001 at 0.
Both use the same locked R3 train schedule, 5 ms latency and competition risk settings.
No strategy edits, parameter search, new fitting, validation/test access or submission.
The current runner differs from the original in three captured files, so recapture both
candidates under the existing registered hypothesis and compare this new pair. Verify
source hashes and PnL/curve parity with the originals before carrying conclusions over.

Questions: aggregate maker/taker one-second fill markouts, time near the inventory band,
penalty-implied breach duration, block concentration, directional exposure, aligned
parent losses and terminal valuation. Use 60-second tape-aligned blocks split at fold
boundaries, with 300/900-second sensitivity checks. Reuse `dashboard.analysis` and the
train-only quant grid after reading its manifest. Preserve partial-block durations.
Do not infer cancellation-race causality from aggregate observer counters. Full event
traces, exact FIFO rank and per-fill regime attribution remain unknown if not recorded.

## Results

**C003 remains the strongest saved comparable development candidate, with better fill
selection but substantial inventory exposure and the parent's jump-loss pattern.**
This is a descriptive audit of train development evidence, not a new strategy or a
held-out confirmation. No trading code, parameters or fitted coefficients changed.

The two native observer runs completed:

- [C001 parent](../../experiments/runs/20261108T011526221891Z-25726a202727/outcome.json)
  (`20261108T011526221891Z-25726a202727`).
- [C003 incumbent](../../experiments/runs/20261108T011356276907Z-7a706947599c/outcome.json)
  (`20261108T011356276907Z-7a706947599c`).

Attribution for both: LufyCZ / gpt-6.1-sol / high. The strategy source hashes match
the originals; all ten saved fold PnL CSV hashes also match the originals exactly.
The new pair passes the runner's comparability checks ([comparison.json](comparison.json)).
Both scored the same 2249.999316 seconds of R3 train with separate flat accounts.
The current runner rejects zero availability for a fixed learned model, before allocating
a run. C001 therefore records availability at 1 us (before the first tape event at
1095 us); its coefficients already existed on R2. This metadata correction changes no
fitting, scored intervals or trading behavior. C003 records 1350000000 us as planned;
its saved FV fit's last label is at 1349983773 us.

### 1. Fill quality — positive aggregate evidence; tail attribution still unknown

Volume-weighted signed market-mid markout one second after the actual fill:

| Liquidity role | Parent | C003 | C003 mature lots |
| --- | ---: | ---: | ---: |
| Maker | +0.1671 ticks/lot | **+0.2423** | 176002 |
| Taker | +0.8169 ticks/lot | **+0.8746** | 184667 |

Both roles are positive in every C003 fold. Maker markout in F3 is only +0.0380,
versus +0.0806 in the parent: the aggregate improvement is not uniform.
C003 trades 361516 lots versus 398843 (**−9.4%**) and earns **+5.2%** more PnL.
Observed maker volume falls from 211104 to 176561 lots (including immature labels);
taker volume falls much less, from 187739 to 184955. **Inference:** improved selection
is a plausible contributor, rather than simply more turnover. These averages do not
prove the causal contribution or rule out costly individual stale fills.

Markouts use actual public maker/taker roles, not LIMIT/IOC submission types; they
already include the fill-price spread cost. They are horizon diagnostics, not realized
PnL attribution. C003 excludes 847 lots whose one-second endpoint is beyond a fold's
market end; no public-role fills are unobserved, and no matured labels lack a midpoint.
The observer uses the last valid market-only public midpoint. Per-fill calm/jump
splits and negative-tail distributions are not recorded and remain **unknown**.

### 2. Concentration — profitable beyond the best blocks, but the added edge is uneven

- All five folds are positive: **27010 / 41347 / 71905 / 29355 / 47395**.
- Deltas against the parent: **−176 / +34 / +6677 / +1760 / +2424**. F3 contributes
  **62.3% of the net improvement**. Excluding F3 leaves **+4042**.
- On the 60-second grid, the best slice contributes **8.6%** of C003 net PnL;
  the best five contribute **38.3%**. Removing those five leaves **+133966**.
- The largest paired 60-second improvement is **+4823**, at [2340,2400) s:
  **45.0% of the net improvement**, or 27.8% of all positive block deltas. Removing
  that block leaves a positive **+5896** gain over the parent.
- Worst sampled drawdown: **9624** (parent 9800), from about **2617 to 2619 s**.
  It has **not recovered by F3's end at 2700 s**; a fresh F4 account is not recovery.

Thus neither all profit nor all improvement comes from one block, but four winning
folds overstate how evenly the improvement is distributed: F2 is only +34.

### 3. Directional/regime exposure — high inventory utilization; no neutrality claim

C003 spends **79.4%** of observed time at |inventory| ≥80, **77.1%** at ≥90 and
**74.4%** at ≥100, versus the parent's **71.0%** at ≥100. These are exact private-fill
durations, not quantiles of sampled inventory. This exposes the strategy to sudden
adverse moves even though the penalty is small.

Across 35 approximately full minute blocks, correlation of block PnL with Δmid is
**−0.244**, with |Δmid| **+0.174**, and with signed aggressive flow **−0.377**.
The best minute earns +18714 while mid falls 88 ticks; the worst loses 6229 while mid
falls 85 ticks. Market direction alone does not explain the difference; inventory and
execution entering the move need inspection. These correlations do not establish
neutrality or prediction. Exposure immediately before individual jumps is **unknown**.

### 4. Execution timing — unresolved, with a specific loss to investigate

The priority trace is **[2617,2619] s**, inside **[2580,2640) s**. That minute loses
**6229**, versus the parent's **6346** loss, during an 85-tick midpoint decline.
The 9624 sampled drawdown occurs inside it, without an F3 inventory-breach penalty.

There are **9347 cancel calls** versus the parent's 9074. Calls do not establish that
orders were canceled before the adverse fills. Source inspection shows `OVERSUB=True`:
`_side` can ignore cancel-sent quote quantity when making replacement capacity, and
`_take` can replace same-side quotes before their cancellation is confirmed. `_guard`
and `_unwind` handle fills/excess afterward. This makes cancellation overlap a concrete
mechanism to inspect, **not a demonstrated cause of this loss**.

The observer does not retain cancel-request/confirmation/fill traces, pending-cancel
lots or exact FIFO rank. We cannot distinguish bad prediction, late detection and
fills during cancellation latency from this evidence. Do not mark this check passed.

### 5. Shared failures — same downside windows, not demonstrated diversification

Parent/C003 PnL correlation is **0.984** across the 35 full minute blocks. Both lose
in exactly the same two minute blocks:

| Tape interval | Parent PnL | C003 PnL | Market Δmid |
| --- | ---: | ---: | ---: |
| [2580,2640) s | −6346 | −6229 | −85 ticks |
| [3360,3420) s | −1163 | −447 | +21 ticks |

C003 reduces the losses but preserves these failure windows. This is a better variant
of the parent in this sample, not evidence that mixing the two diversifies jump risk.
Other compatible strategy families were not part of this two-run budget.

### 6. Inventory/liquidity accounting — bounded breach cost, usually nonflat at the end

| Fold | C003 end inventory | Cash | Executable inventory valuation | Penalty | PnL |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | −100 | 1037052 | −1009992 | 50 | 27010 |
| 2 | +26 | −217593 | +259090 | 150 | 41347 |
| 3 | +100 | −905795 | +977700 | 0 | 71905 |
| 4 | +100 | −948445 | +977900 | 100 | 29355 |
| 5 | +100 | −939955 | +987400 | 50 | 47395 |

Each row satisfies cash + inventory valuation − penalty = PnL. Valuation uses the
simulator's opposite-side liquidity sweep, not midpoint or a forced closing trade.
Four folds end at ±100, so the final result contains substantial open inventory;
one extra adverse tick on 100 lots changes valuation by about 100 tick-lots if the
relevant executable prices shift by a tick. The gross cash/valuation offsets are
normal inventory accounting and are not a separate profit source.

Penalty **350** implies **35 ms** outside ±100 across all folds, versus the parent's
40 ms. This is a small observed cost, not proof that pending-order exposure cannot
cause a larger breach on another tape. Per-order pending capacity and the PnL amount
attributable specifically to EOF drain remain **unknown**.

## Reproduction and limits

Run from the repository root:

```bash
.venv/bin/python -m research.r3_viewer_checklist_20261108.analyze \
  20261108T011526221891Z-25726a202727 \
  20261108T011356276907Z-7a706947599c > research/r3_viewer_checklist_20261108/results.json
```

[analyze.py](analyze.py) reuses `dashboard.analysis`; it asserts dataset scope, native
backend, frozen source identity, fold PnL hash parity, complete fold coverage and
block-to-fold reconciliation, with small synthetic timing/drawdown self-checks.
[results.json](results.json) retains all measurements and quant-pack hashes.
The quant manifest was read before use; its train-only grid supplies descriptive
market context, not strategy or predictive evidence. It excludes our market impact.

Block totals retain all fold fragments, including two sub-millisecond zero-PnL tails.
Correlations use only approximately full blocks (duration within 1 ms of nominal),
excluding reset-boundary fragments. There are 35 full 60-second blocks, only five full
300-second blocks, and no full 900-second blocks because folds are 450 seconds long.
Consequently the 300-second correlations are fragile and 900-second correlations are
unavailable; no reset boundaries are stitched to manufacture longer continuous blocks.
Top-block exclusions are descriptive sensitivity checks, not hypothetical tradable filters.

PnL is sampled at one second, so drawdowns can be larger between samples. The final
saved PnL point includes EOF action drain; it is not a purely causal state at its plotted
timestamp. Fixed historical coefficients, repeated development selection and the R3 FV
prefix fit limit generalization claims. No validation/test or private scoring was used.

**Next diagnostic:** capture the incumbent's complete quote/cancel/fill and inventory
trace around 2617–2619 s under the same train-only reset protocol, then determine whether
the loss originates in positioning, stale passive fills or cancellation latency. Do not
add a guard or widen a parameter grid merely from the aggregate correlations above.
