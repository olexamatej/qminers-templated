# r0-20261107-120000z-offline-basket — Native multi-leg offline basket adapter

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
| ID / round / author | r0-20261107-120000z-offline-basket / playground / coding agent |
| Branch | `experiments/r0-20261107-120000z-offline-basket` |
| State / decision | planned / pending; implementation delegated but not yet delivered |
| Created / updated | 2026-11-07T12:00:00Z |
| Parent and sources | `/home/metju/my-quant/training/basket.py` and `tests/test_basket.py` (previous lab, different simulator); official native `simulator/`, one-instrument contract; no official bundle support assumed. |
| Baseline | No-trade and residual/target-only execution on identical synchronized multi-leg tapes. |
| Experiment / promoted code | `offline_basket.py` on branch / none; not a standalone official submission |

## 1. Hypothesis

If target residuals are predicted from other legs using **train-only** linear regression and AR(1), then target-plus-hedge trading should improve aggregate native-execution PnL versus no-trade and residual-only on aligned synthetic development validation paths, while retaining more balanced exposures and no inventory penalty.

- The experiment tests whether basket hedging helps under the **actual native** price-time queue, 5 ms action latency, markout and private-fill accounting, not whether the older lab's instantaneous/own execution assumptions were profitable.
- Labels: next aligned mid/residual outcomes; all regression standardization, ridge and AR estimation train only. Positive residual implies SELL target and BUY positive beta hedge (sign must be unit-tested).
- Fixed protocol before new runs: synthetic development train 0–7, validation 100–103, fixed model parameters/seed before reading validation; a separate frozen final seed range is explicitly withheld and not evaluated here. Old public basket adapter's `NameError: Path` means no confirmed public-basket evidence. Earlier my-quant synthetic validation values are not independent fresh evidence and are not copied as native results.
- Success: positive aggregate delta against no-trade and residual-only across validation, zero inventory penalty in each leg, actual order/fill ledger parity and bounded deterministic runtime. If thin fills or execution cost negates the theoretical residual edge, archive rather than invent fills/fees.
- Official constraint: one file / one instrument / no-arg strategy. This experiment **must not** call a coordinated multi-instrument object an official valid submission. A separate explicit offline adapter and runnable example are required.

## 2. Mechanism

**Proposed, not delivered/verified yet in the native repository.**

One `ExchangeSimulator` per leg. A coordinator supplies the same-side leg with public snapshot/trades and collects returns of outbound ORDER/cancel actions; other legs are not silently allowed to offset each other's inventory. Orders are kept pending until the actual native private callbacks; stale desired orders must be canceled. End-of-tape skips known stale actions explicitly while still processing actual private outcomes, and reports whether the tape/drain fully flushed pending work before forming conclusions.

- Train-only ridge predicts target mid from neighboring centered/scaled legs; AR(1) predicts its residual. Entry threshold/fixed maximum target size/hedge lot conversion are recorded before measuring. Integer lots only; no fractional hedge quantity.
- Metrics: aggregate actual cash + each leg's native inventory markout (not naïve last-mid liquidation and not cancel-before-liquidation cancellation of losses), native penalties, per-leg fills/volume/remaining orders, positions, cash, exposures and drawdown; no fees invented where native has zero fees.
- Controls: exact coordinated skeleton but desired quantity 0; residual/target-only execution; aligned synthetic tapes labeled development only. The negative-price or queue-priority case must throw/test as unsupported/incorrect, not silently pass.
- Unit tests must check ledger parity/order reservation, signed hedge direction, fresh-stage data fit, input sorting/malformed alignment, zero-fill handling and final-exposure accounting. Native replay remains authoritative; an analytic residual-PnL calculator is not enough.

## 3. Results after running

**not run. No native implementation/output has yet been accepted from the worker.**

| Dataset/run | No-trade | Residual-only | Basket candidate | Δ no-trade | Δ residual-only | Penalty | Native legs / fills |
| --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic validation 100–103 | not run | not run | not run | — | — | — | — |
| reserved final | not run | not run | not run | — | — | — | — |

- Reproduction: model data hash/source, synchronized tapes, exact per-leg simulator settings, native source snapshots and training dependencies in `runs/<id>/`.
- Conclusion: **pending**. A prior lab's synthetic PnL does not prove a native trading edge. Official submission compatibility remains unavailable unless restricted to one instrument and separately validated.
