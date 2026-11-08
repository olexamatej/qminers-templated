# r1-20261107-160800z-native-port-glft-ofi — GLFT/AS + OFI

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · medium.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T153445868475Z-9d0dd03500ea](../runs/20261107T153445868475Z-9d0dd03500ea/outcome.json) | r1-20261107-160800z-native-port-glft-ofi-B000 | olexamatej · gpt-6.1-sol · medium | 362e8208 / train | Dokončeno | 0 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T153459949728Z-157a592631ca](../runs/20261107T153459949728Z-157a592631ca/request.json) | r1-20261107-160800z-native-port-glft-ofi-C001 | olexamatej · gpt-6.1-sol · medium | 362e8208 / train | Nedokončeno | — | — | — | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T153708407076Z-e271ab9c466a](../runs/20261107T153708407076Z-e271ab9c466a/outcome.json) | r1-20261107-160800z-native-port-glft-ofi-B000 | olexamatej · gpt-6.1-sol · medium | 362e8208 / validation | Dokončeno | 0 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T153927078972Z-fdb1b42acc39](../runs/20261107T153927078972Z-fdb1b42acc39/outcome.json) | r1-20261107-160800z-native-port-glft-ofi-C002 | olexamatej · gpt-6.1-sol · medium | 362e8208 / train | Dokončeno | 1027 | 16 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 8.55834 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T154314605361Z-c95b05f915e8](../runs/20261107T154314605361Z-c95b05f915e8/outcome.json) | r1-20261107-160800z-native-port-glft-ofi-C002 | olexamatej · gpt-6.1-sol · medium | 362e8208 / validation | Dokončeno | 382 | 11 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 9.55 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r1-20261107-160800z-native-port-glft-ofi / Round 1 |
| Člen tímu / model / reasoning effort | olexamatej / `kimi-k3` / `off` (initial import) |
| Vetva | `experiments/r1-20261107-160800z-native-port-glft-ofi` |
| Parent | [r0-20261107-123500z-glft-correctness-audit](../r0-20261107-123500z-glft-correctness-audit/README.md) |
| Baseline | [no-trade](../../strategies/archive/round1/no_trade.py), same frozen engine/settings/data and seed 0 |
| Experimentálny kód | [strategy.py](strategy.py); root port retained as user-requested research alternative, no promotion implied |

## 1. Hypotéza

Causal passive GLFT/AS quotes with aggregated market L2 OFI and intensity fitted from actual private fills will produce positive native development PnL versus no-trade.

Frozen candidate PnL > 0 versus matched no-trade on train and validation, zero breach penalty, absolute inventory <= 20, successful native execution within 900 seconds. Positive PnL alone is not signal attribution or promotion evidence.

Locked dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`: train `[8661,7200000000)` us, validation `[7200000000,9600000000)` us. Test remains closed. Prior team access prevents unseen-holdout claims. One fixed configuration, no parameter search; validation only through `--from` the frozen train run. Runner reconstructs market prefix, then cold strategy/account, and drains pending actions at EOF. Validation is development evaluation, not independent private scoring.

## 2. Čo funguje a ako to funguje

Microprice and bounded OFI shift the reservation price; gamma .02, rolling horizon 60 seconds, up to three one-lot passive levels per side, requote 100 ms. Private acceptance-to-terminal exposure fits Poisson arrivals. Corrected batch capacity reservations and individual-order to L2 aggregation before measurement.

Execution uses the standard simulator API, 5 ms send/cancel delay, public depth 20, engine penalty band ±100, potential-position cap 1000, penalty 10000/s. Fills and inventory follow private events; outstanding and retiring orders reserve capacity. No guaranteed fills. All imported source and prior variants are preserved under [original_sources](../../research/native_method_ports_20261107/original_sources/). Native loader/unit checks cover risk reservations, cancellation, ownership filtering and model inference; a synthetic GLFT engine probe checks position plus pending quantities after every callback. These tests establish integration, not an edge.

No-trade measures total policy PnL only. A signal-off ablation and comparison with the established maker would be needed to attribute signal benefit or justify promotion.

## 3. Výsledky po spustení

Not run at registration. Decision: `pending`. Runner-owned request/result/metadata/outcome records will supply actual metrics. No profitability claim from the original fitting diagnostic.

### Priebežné pokusy

| UTC / run | Člen / model / effort | Pokus a výsledok |
| --- | --- | --- |
| 2026-11-07 / handoff | olexamatej / kimi-k3 / off | Imported source and drafts; 16 tests OK, optional Torch skipped; no new Arena runs or research commit. |
| 2026-11-07 / continuation | olexamatej / gpt-6.1-sol / medium | Audit, complete registration, native risk probe and fixed candidate replay; results pending. Original attribution preserved. |

### Corrective attempt C002

C001 native train replay was interrupted after observing increasing fit cost: the arrival model assigned each continuous distance a new bin and rescanned its full history every second. Preserved incomplete interrupted runner attempt (process-group interruption left no outcome.json) `20261107T153459949728Z-157a592631ca`; no complete PnL claim. C002 uses fixed half-tick distance bins with a final >=40 tick bucket (81 maximum), shared by exposure and fills. This bounds memory/fit work. No PnL-based tuning. Same preregistered economic criterion; hypothesis revision 2 links the evidence.

### Completed native replay evidence

Baseline train [`20261107T153445868475Z-9d0dd03500ea`](../runs/20261107T153445868475Z-9d0dd03500ea/outcome.json), validation [`20261107T153708407076Z-e271ab9c466a`](../runs/20261107T153708407076Z-e271ab9c466a/outcome.json): PnL, fills, penalty and inventory all zero. Runner `compare` accepted identical data/windows, engine, environment and execution settings. Full requests, captured source, result, metadata and outcome are in each linked run directory. Runtime includes captured native build and replay; parallel runs make runtime a wall-clock observation, not a speed benchmark.

| Split / evidence | PnL = delta no-trade | DD sampled | Penalty | Fills / lots | Exact inventory min / max | Final I | Runtime s |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: |
| [train 20261107T153927078972Z-fdb1b42acc39](../runs/20261107T153927078972Z-fdb1b42acc39/outcome.json) | 1027 | 16 | 0 | 4274 / 4274 | -4 / 4 | 0 | 178.07 |
| [validation 20261107T154314605361Z-c95b05f915e8](../runs/20261107T154314605361Z-c95b05f915e8/outcome.json) | 382 | 11 | 0 | 1452 / 1452 | -3 / 3 | 0 | 100.55 |

Decision: `archive`. C002 PnL +1027 train / +382 validation, zero penalty, meets the narrow predeclared positive-versus-no-trade criterion. The bounded C002 replay completes the corrected policy evaluation; C001 is preserved as an interrupted incomplete attempt. No-trade establishes total policy PnL only. Arrival intensity depends on observed execution and is not an independently validated fill model; no signal-off or established-maker comparison supports promotion. Archive as a reusable alternative. Test was not opened and no submission was made.

| UTC / run | Člen / model / effort | Actual result |
| --- | --- | --- |
| 2026-11-07 / 20261107T153927078972Z-fdb1b42acc39 → 20261107T154314605361Z-c95b05f915e8 | olexamatej / gpt-6.1-sol / medium | Frozen native train → validation completed; metrics and exact extrema above. |
