# r2-20261107-221200z-ifj-info-sources — New information sources for the insert-fair forecast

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
| ID / round | r2-20261107-221200z-ifj-info-sources / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-221200z-ifj-info-sources` |
| Created | 2026-11-07 22:12 UTC |
| Parent | [insert-fair maker-taker](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ). Its 33-feature extension of the *same* families gained only +0.012 OOS corr and no runner PnL |
| Baseline | `final/ifj_jumpk2.py` of the parent (SHA-256 `d38d11fc…df8d`): runner WF 175644, full tape 480099, arena public 1152577.58 |
| Not duplicated | Team IFJ follow-ups already cover shrunk/volume-weighted inserts, explicit cancel counts and improving/joining inserts (ifj-reload-and-mbo-v2), online fill toxicity, forecast confidence, 50 ms insert momentum, inventory reload, take sizing and regime parameters |

## 1. Hypothesis

**If** the IFJ short-horizon forecast also receives genuinely new information sources, **then** its out-of-sample forecast improves enough to raise walk-forward PnL. **Because** each source carries information absent from the current features (insert-price centre, L1/L2 static imbalance, signed trade flow, mid lags). The sources, motivated by the research wiki:

- **(F1) Event-based OFI** at L1 and over levels 1–5 (MLOFI). Cont–Kukanov–Stoikov / Xu et al., wiki `order-flow-imbalance`. This measures queue *changes* including cancels, not static size.
- **(F2) Queue freshness**:
  - order age of the visible touch queues,
  - share of fresh volume (< 200 ms) per side,
  - age of the touch price level.
  Fresh liquidity reflects updated beliefs, while stale queues are the ones pulled before jumps (parent jump analysis).
- **(F3) Trade structure**:
  - signed multi-level sweeps,
  - signed large prints (≥ 200 lots) versus small ones,
  - time since the last buy and sell print.
- **(F4) Event intensity asymmetry**: per-side insert, cancel and trade counts over 50/200 ms (Hawkes-style activity).
- **(F5) Nonlinear microprice**: imbalance buckets × spread state (Stoikov), replacing linear imbalance terms.
- **(F6) Jump-regime state**: decayed time since the last ≥ 10-tick move within 100 ms, signed by its direction; trailing realized volatility.

**Protocol (fixed now):**

- **Stage A, offline screen.**
  - Features are computed causally from the market-only tape on a 50 ms grid.
  - Target: mid change over H = 0.5 s (also report 0.25 s).
  - OLS is fit on [60, 1350 − H) s with the parent's 14 base features plus one family at a time.
  - Evaluation: OOS correlation and tradable edge (sum of sign(pred)·move for |pred| > 1) on [1350, 3600) and [3600, 6000).
  - **Pass gate:** a family must add ≥ +0.02 OOS corr at H = 0.5 on *both* windows, or ≥ +10 % tradable edge on both. Families that fail are recorded and not implemented.
- **Stage B, strategy.**
  - Passing families are implemented in a copy of the parent strategy as a new switchable feature set, preserving exact parity when off.
  - Features are recorded by the strategy itself (record mode), fit on [0, 1350) s, and tested on the remote runner with the parent's selected policy plus a small re-tune of FAIR_K / TAKE_TH / TAKE_TH_G / PULL_TH (≤ 200 configurations).
- **Success criterion:**
  - Runner WF ≥ 1.03 × 175644 (= 180913), with 5/5 positive folds, ≥ 4/5 paired fold wins and penalty ≤ 1000.
  - Then a continuous full-tape run (user-authorized exposure, as in the parent) above 480099.
  - Failing the Stage A gate for all families, or the Stage B criterion, refutes the hypothesis for these sources.
- **Exposure:** the whole public R2 tape is already explored. [3600, 6000) is only excluded from fitting and selection.

## 2. Mechanism

Proposed, not verified. Each family enters the same linear forecast. The fair-value skew, pulls, takes and gates are unchanged from the parent.

## 3. Results

Not run at registration.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:12 / registration | LufyCZ / claude-opus-5-5 / xhigh | Register six information families, offline screen gate and runner criterion | not run |
