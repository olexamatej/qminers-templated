# r3-20261108-013500z-stale-passive-exit — Realize stale-trade edge with a passive exit

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Member / model / effort | LufyCZ / gpt-6.1-sol / high (session detected) |
| Branch | experiments/r3-20261108-013500z-stale-passive-exit |
| Parent | [isolated-aged](../runs/20261108T012837874600Z-49eff28b8bdf/request.json), [capacity study](../r3-20261108-012500z-stale-capacity/README.md) |
| Data | Current Round 3 train [1095,3600000000)us only |

## 1. Hypothesis

A passive one-tick profit target can realize the frozen stale-entry edge sooner and avoid an exit spread, reducing drawdown while retaining most of the isolated policy's measured profit. This is an exit mechanism, not a continuation of the failed age/price grid or static reserve. The previous isolated policy earned 11898 with five positive folds and zero penalty but DD1118 missed its fixed 1000 budget.

Keep the exact entry detector, one packet <=25 lots, two-second/fold state conventions inherited from the parent (detector warm-up is 200ms), 5ms execution latency, and one-second deadline from first actual fill. After entry completion place an opposite-side LIMIT at ceil(entry VWAP+1) for a long or floor(entry VWAP-1) for a short. Its size equals current packet inventory. Keep its queue priority. At the original 1s deadline cancel any remainder and wait for private confirmation before sending/retrying reduce-only IOC exits. A limit fill during cancel latency reduces the amount still needing an IOC. No overlapping packet, double fill accounting or sign flip.

Fixed budget: five default expanding-WF native runs with initial fraction .375, fixed inherited weights/model availability 1us and execution observation: exact 1s IOC-exit parent, augmented passive-exit disabled parity, passive-exit aged entries, passive-exit mirrored entries, and passive-exit flat/no-entry control. No target/horizon/size sweep. Same train-only book prefix, cold accounts and packet/detector state. Other sessions' existing full-tape exposure is acknowledged; no additional validation/test data are used.

Success before measurement: passive aged net PnL >=80% of fresh IOC-parent PnL, completed realized cash >=500, >=3/5 positive folds, penalty 0, sampled fold DD <= min(1000,0.8*parent DD), and higher PnL than mirrored and flat controls. Also report whether PnL actually exceeds the parent; risk-adjusted success alone is not called a PnL increase. Disabled must reproduce full metrics, PnL curve hashes and ordered action/private digests. Keep the higher-PnL measured candidate if the exit hurts profit; do not change the declared gate.

## 2. Execution and checks

Use the prior standalone source and the existing optional purpose observer. Add a separate profit-limit purpose; retain IOC exits and full per-packet cash. Entry VWAP is formed only from actual private fills, not the observed quote or future midpoint. No new model fitting or participant-ID claim. Pending entry and profit/IOC exits reserve all packet inventory. Partial entry/exit cancellations, cancel races, both signs and activation-time ties need synthetic and native checks. EOF-open packets remain separately marked at the simulator sweep valuation.

Any successful standalone policy still requires a separate combined-account allocation experiment before claiming it adds to the incumbent; the static 25-lot allocation already failed. No active strategy change or submission follows automatically.

## 3. Results

Not run. Decision pending.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:35 | LufyCZ / gpt-6.1-sol / high | Register one fixed passive exit and cancel-confirmed fallback | Not run |
