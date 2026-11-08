# r3-20261108-013500z-stale-passive-exit — Realize stale-trade edge with a passive exit

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T014022087320Z-4bd8fe1ef97e](../runs/20261108T014022087320Z-4bd8fe1ef97e/outcome.json) | r3-stale-passive-exit-ioc | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 11898 | 1118 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2379.6 | 317.28 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 37.0; F2: 1525.0; F3: 7028.0; F4: 1113.0; F5: 2195.0 |
| [20261108T014022604939Z-3041c77d7ade](../runs/20261108T014022604939Z-3041c77d7ade/outcome.json) | r3-stale-passive-exit-passive | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 2490 | 1256 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 498 | 66.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 551.0; F2: 762.0; F3: 786.0; F4: -1176.0; F5: 1567.0 |
| [20261108T014022605477Z-ecbd7e63823a](../runs/20261108T014022605477Z-ecbd7e63823a/outcome.json) | r3-stale-passive-exit-flat | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 0 | 0 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 0 | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 0.0; F2: 0.0; F3: 0.0; F4: 0.0; F5: 0.0 |
| [20261108T014022606485Z-a464f96c6ea2](../runs/20261108T014022606485Z-a464f96c6ea2/outcome.json) | r3-stale-passive-exit-disabled | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 11898 | 1118 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2379.6 | 317.28 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 37.0; F2: 1525.0; F3: 7028.0; F4: 1113.0; F5: 2195.0 |
| [20261108T014022798835Z-67de216cfef0](../runs/20261108T014022798835Z-67de216cfef0/outcome.json) | r3-stale-passive-exit-mirror | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | -30104 | 11672 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -6020.8 | -802.774 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -1509.0; F2: -4786.0; F3: -11647.0; F4: -4329.0; F5: -7833.0 |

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

Keep the exact entry detector, one packet <=25 lots, 200ms detector warm-up and cold fold/packet state, 5ms execution latency, and one-second deadline from first actual fill. After entry completion place an opposite-side LIMIT at ceil(entry VWAP+1) for a long or floor(entry VWAP-1) for a short. Its size equals current packet inventory. Keep its queue priority. At the original 1s deadline cancel any remainder and wait for private confirmation before sending/retrying reduce-only IOC exits. A limit fill during cancel latency reduces the amount still needing an IOC. No overlapping packet, double fill accounting or sign flip.

Fixed budget: five default expanding-WF native runs with initial fraction .375, fixed inherited weights/model availability 1us and execution observation: exact 1s IOC-exit parent, augmented passive-exit disabled parity, passive-exit aged entries, passive-exit mirrored entries, and passive-exit flat/no-entry control. No target/horizon/size sweep. Same train-only book prefix, cold accounts and packet/detector state. Other sessions' existing full-tape exposure is acknowledged; no additional validation/test data are used.

Success before measurement: passive aged net PnL >=80% of fresh IOC-parent PnL, completed realized cash >=500, >=3/5 positive folds, penalty 0, sampled fold DD <= min(1000,0.8*parent DD), and higher PnL than mirrored and flat controls. Also report whether PnL actually exceeds the parent; risk-adjusted success alone is not called a PnL increase. Disabled must reproduce full metrics, PnL curve hashes and ordered action/private digests. Keep the higher-PnL measured candidate if the exit hurts profit; do not change the declared gate.

## 2. Execution and checks

Use the prior standalone source and the existing optional purpose observer. Add a separate profit-limit purpose; retain IOC exits and full per-packet cash. Entry VWAP is formed only from actual private fills, not the observed quote or future midpoint. No new model fitting or participant-ID claim. Pending entry and profit/IOC exits reserve all packet inventory. Partial entry/exit cancellations, cancel races, both signs and activation-time ties need synthetic and native checks. EOF-open packets remain separately marked at the simulator sweep valuation.

Any successful standalone policy still requires a separate combined-account allocation experiment before claiming it adds to the incumbent; the static 25-lot allocation already failed. No active strategy change or submission follows automatically.

## 3. Results

The passive target failed the predeclared profit-retention and drawdown gates. Retain the **one-second IOC exit** as the best measured standalone policy.

| Policy | Net PnL | Completed packet cash | Positive folds | Penalty | Max sampled fold DD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact IOC parent | **11898** | **11940** | **5/5** | **0** | **1118** |
| Augmented, target disabled | 11898 | 11940 | 5/5 | 0 | 1118 |
| Passive target | 2490 | 2532 | 4/5 | 0 | 1256 |
| Passive mirrored | -30104 | -30029 | 0/5 | 0 | 11672 |
| Flat | 0 | 0 | 0/5 | 0 | 0 |

Passive-exit fold PnLs: 551, 762, 786, -1176, 1567. The IOC parent repeats **37, 1525, 7028, 1113, 2195** exactly. The target retains only 20.9% of net PnL and increases sampled drawdown. It produces 970 completed packets versus 540 for IOC, with 972 profit limits and 188 limit cancels. This changes holding time and subsequent entry selection; do not interpret the aggregate difference as an isolated per-trade spread saving or causal decomposition.

The IOC policy is profitable on these public development folds, but its 1118 drawdown still misses the original capacity-study limit 1000. That gate remains failed. It is **not promoted into the incumbent**. The static capital reserve in the preceding study reduced combined PnL by 10827, so 11898 is not an additive gain on top of joint6.

## Frozen standalone deliverable

Use [frozen/stale_round_trip.py](frozen/stale_round_trip.py). It is one independent strategy file and defaults to isolated mode: no inherited market making, forecast takes, jump takes or snipers. It takes at most 25 lots on the unchanged aged-touch detector, holds one packet at a time, and closes after one second using real IOC execution. Both entry and exit incur the simulator's 5ms delay. No file/model/network access or helper imports are needed.

Loading the exported file without constructor arguments reproduces the selected parent configured with CB_ISOLATED=1. [frozen/export.json](frozen/export.json) proves AST equivalence except that constructor default. [frozen/parity.json](frozen/parity.json) verifies an additional **technical export reproduction**, with identical full economic metrics, curves, ordered actions and private-event digests across all five folds. This is the same effective policy, not a sixth economic setting or independent evidence.

The export verification candidate is r3-stale-round-trip-frozen under the capacity-study hypothesis. Its default benchmark command is python experiment.py run --config experiments/configs/r3-stale-round-trip-frozen.json --fit fixed --model-available-us 1 --observe-execution. Original run/source/command records are retained; future source changes require recapturing a candidate as usual.

[summary.json](summary.json) contains original run IDs, per-fold metrics, packet ledgers, the failed exit screen and verified export run. [audit.py](audit.py) checks captured source/output hashes, native backend, exact plan/train boundaries, accounting residuals and both parity comparisons. [comparison.json](comparison.json) retains the runner's accepted compatibility checks.

The IOC account closes 540 packets for 11940 realized cash. Folds 1 and 2 still end short 25 and long 25 respectively, valued against their separate terminal books; their marks explain net PnL 11898 versus completed cash. Do not net positions across reset folds. The largest fold supplies 59% of profit. No independent robustness, identified-bot or combined-account profit claim is made.

Thirty-two synthetic/native and prior execution checks pass. Cases include both entry directions, actual-fill VWAP, queue retention, partial fills, no double exits, private cancel confirmation, a complete passive +25 profit fill, a timeout -25 round trip, full profit fill during a pending cancel, old-IOC disabled parity and frozen-default parity. All five planned measurements and the export replay used the native backend, Round 3 train only, default five expanding folds, fixed inherited model provenance, and one fold worker.

Decision: **archive passive target; retain frozen IOC policy as a profitable experimental standalone component**. Its risk gate and combined-account integration remain unresolved. No competition submission, active-incumbent replacement or additional validation/test access.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:48 | LufyCZ / gpt-6.1-sol / high | Five exit comparisons and exact export replay | IOC +11898 / cash11940, 5/5 positive; passive +2490 with worse DD; selected IOC, no promotion |

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:35 | LufyCZ / gpt-6.1-sol / high | Register one fixed passive exit and cancel-confirmed fallback | Not run |
