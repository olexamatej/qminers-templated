# r2-20261107-211600z-regime-switch — separate regular and volatile strategy states

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-211600z-regime-switch / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-211600z-regime-switch` (worktree `.worktrees/qminers-templated/regime-switch`) |
| Created | 2026-11-07 21:16 UTC |
| Parents | [R2 PnL max](../r2-20261107-210000z-pnl-max/README.md) (current best R2 candidate), [HB5 volatility gate](../r2-20261107-202500z-hb5-vol-extension/README.md), [HB8 volatility gate](../r2-20261107-204500z-hb8-vol-gate/README.md) (HB5 beat HB8 in all 53 pairings), [volatility-conditioned markouts](../r2-20261107-185500z-vol-regime-params/README.md) |
| Baseline | [strategies/hybrid_mm_r2_pnlmax.py](../../strategies/hybrid_mm_r2_pnlmax.py) SHA-256 `944fe1eb6d7f70ae79b70aef619bf1c57c63676fa18e18178751c6f5bf63a3a4`, runner expanding WF 107900; remeasured locally on every segment suite and the full tape used here |
| Experimental code | `experiments/r2-20261107-211600z-regime-switch/` on the experiment branch |
| Decision | pending |

Registration note: the main checkout was mid-merge by another session (unmerged `experiments/README.md`) at registration time, so this registration is committed first on the experiment branch and merged to `main` with `--no-ff` later, without touching that checkout.

## 1. Hypothesis

User request (2026-11-07 ~21:10 UTC): build a Round 2 strategy with separate model *states*: a regular state (best HB5/HB8 variant) and a volatile state for wild market movements, detect volatility as early as possible, switch to the volatile state, and return to the regular strategy once the market stabilises. Cut the R2 tape into fine and volatile pieces, give the regular strategy the fine pieces, and the volatile strategy the volatile pieces with fine padding so detection and transition are modelled.

**If** the regular HB5-pnlmax core is kept for calm markets and the existing "pull all passive quotes, keep regular-forecast takes" gate is replaced by a dedicated volatile-state policy (its own forecast/rules fitted on volatile data, explicit handling of inventory carried into the burst) plus faster entry detection and hysteretic exit, **then** PnL on padded volatile segments rises above pnlmax without lowering fine-segment PnL materially, and the combined strategy beats pnlmax on the standard runner walk-forward and the full continuous tape, **because**:

1. the regular forecast decorrelates in bursts (realised-on-predicted slope ≈ 0.1 in the [3600,4200) s crash vs 0.55–1.03 in calm train blocks), yet pnlmax still takes IOC on it while gated;
2. passive fills at trailing volatility ≥ 2.5 ticks/√s mark out at about −0.4 to −0.75 ticks/lot, and the strategy typically holds |inventory| near 100 when the gate fires — the inventory at gate entry is unmanaged (IOC flattening of *all* excess lost in the parent sweep, but direction-aware handling was not tested);
3. burst dynamics (continuation vs overshoot reversal, flow persistence) may be predictable with a regime-specific model even though blind momentum/reversal did not cover crossing costs in ordinary intervals.

- Prediction target / horizon: the volatile-state forecast (if used) predicts the market midpoint change over a horizon ≤ 1 s from the +5 ms activation, using causal book/flow/mid-change features; horizon and features are recorded per variant.
- What changes vs baseline: (a) volatile-state policy, (b) detector (entry triggers, exit hysteresis). Ablations separate (a) from (b).
- **Success criteria (promote as candidate), all required:**
  - (a) Runner expanding WF (default 5 folds, 0.375, train only): beats pnlmax 107900 by ≥ 3 % and ≥ 2000, ≥ 3/5 paired fold wins, total penalty ≤ pnlmax + 2000.
  - (b) Full continuous R2 tape (one cold-start account, standard CLI settings): beats pnlmax by ≥ 5 %, penalty ≤ 5000.
  - (c) Segment suites: volatile-segment sum higher than pnlmax; fine-segment sum not lower than pnlmax by more than 2 % of its value.
  - Failure of (a) or (b) → archive with the mechanism evidence. A gain only on segments (c) is reported but not promoted.
- Robustness diagnostic (reported, not a gate): split volatile episodes chronologically into early/late halves; select volatile-state settings on one half and report the other, both directions.

## Data and protocol

- Dataset: Round 2 public CSV SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, all 2193064 events, [67, 5999996014) µs.
- **Exposure / authorization:** on 2026-11-07 ~21:15 UTC the user explicitly chose **"Whole R2 tape"** for cutting fine/volatile segments, over the train-only option. This deviates from the repository default (train-only expanding WF for new research) at the user's request. The whole tape was already economically explored by parent experiments; no part of Round 2 is an untouched holdout, and nothing here is claimed as OOS. The runner WF remains the shared comparable benchmark, but volatile-state settings selected on whole-tape segments also saw the train folds, so WF numbers for them are in-sample with respect to that selection.
- **Market grid:** market-only replay (no user orders) recording every public callback: touch prices/queues, trades, signed aggressive flow.
- **Retrospective segmentation (labels only, never a strategy input):** an event is volatile when the centred 10 s realised RMS of midpoint changes exceeds L ticks/√s (initial L = 2.5, where passive markout flips sign in the parent study); merge episodes separated by < 30 s; drop episodes shorter than 3 s. Volatile segment = episode ± 60 s fine padding (overlapping segments merged). Fine segments = complement of padded volatile segments, minimum 60 s. Exact tables are stored with the code. L and padding sensitivities are reported, not selected on.
- **Segment runs:** each segment is one cold-start account (cash, inventory, strategy state zero) with market-only prefix replay to reconstruct the book (`ExchangeSimulator.run(start_us, end_us)`), native engine, 5 ms latency, depth 20, ±100 penalty-free, 1000 hard limit, 10000/s penalty. Segment PnL includes terminal markout valuation. The 60 s pre-padding warms features and lets inventory reach its typical calm-regime state before the burst.
- **Causal detector vs labels:** the strategy only sees its own causal state machine (e.g. trailing realised volatility, single-update jumps, sweep depth, aggressive-flow burst, spread/touch-depletion), with hysteretic exit. Any volatile-state forecast is fitted on rows where the *causal* detector is on.
- **Final evaluation:** (1) runner expanding WF of the frozen standalone combined file; (2) full continuous tape; (3) continuous [3600,6000) s window; pnlmax remeasured on (2)–(3) with identical settings.
- Budget: ≤ 400 local segment-suite evaluations, ≤ 40 runner WF uploads. All configurations and outcomes are recorded, including failures.
- No submission (user decision 2026-11-07 ~21:15 UTC: "Don't submit"). Promotion only updates `strategies/` and `active.json`.

## 2. Mechanism

Proposed, not yet verified at registration.

- Regular state: pnlmax unchanged (HB25 forecast, queue-aware spread-1 quoting, forecast IOC takes with calibration, ENTRY).
- Volatile state candidates (each behind a flag; all off reproduces pnlmax): regime-specific forecast for IOC takes/quotes; momentum IOC in the burst direction; deep passive quotes for overshoot reversal; direction-aware handling of inventory carried into the burst (reduce only the side that the burst moves against); no-take or reduced-take variants.
- Detector candidates: trailing realised volatility (current 10 s / 1.5), jump size, multi-level sweep, aggressive-flow burst; exit after volatility falls below a lower threshold for a minimum calm time.

## 3. Results

Not run at registration.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:16 / registration | LufyCZ / claude-opus-5-5 / xhigh | Read parents; user answered data scope (whole tape) and submission (none); register hypothesis, segmentation, criteria | not run |
