# r1-20261107-160800z-native-port-basket-execution — Basket one-book execution control

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · medium.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T153510535225Z-3750272f9472](../runs/20261107T153510535225Z-3750272f9472/outcome.json) | r1-20261107-160800z-native-port-basket-execution-C001 | olexamatej · gpt-6.1-sol · medium | 362e8208 / train | Dokončeno | 2189 | 353 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 18.2417 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T153748844374Z-bf2cd0e00cdd](../runs/20261107T153748844374Z-bf2cd0e00cdd/outcome.json) | r1-20261107-160800z-native-port-basket-execution-C001 | olexamatej · gpt-6.1-sol · medium | 362e8208 / validation | Dokončeno | 418 | 335 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 10.45 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r1-20261107-160800z-native-port-basket-execution / Round 1 |
| Člen tímu / model / reasoning effort | olexamatej / `kimi-k3` / `off` (initial import) |
| Vetva | `experiments/r1-20261107-160800z-native-port-basket-execution` |
| Parent | [r0-20261107-120000z-offline-basket](../r0-20261107-120000z-offline-basket/README.md) |
| Baseline | [no-trade](../../strategies/archive/round1/no_trade.py), same frozen engine/settings/data and seed 0 |
| Experimentálny kód | [strategy.py](strategy.py); root port retained as user-requested research alternative, no promotion implied |

## 1. Hypotéza

The explicitly limited one-book passive execution control can produce positive native development PnL versus no-trade without penalty. This does not test basket arbitrage.

Frozen candidate PnL > 0 versus matched no-trade on train and validation, zero breach penalty, absolute inventory <= 12, successful native execution within 900 seconds. Positive PnL alone is not signal attribution or promotion evidence.

Locked dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`: train `[8661,7200000000)` us, validation `[7200000000,9600000000)` us. Test remains closed. Prior team access prevents unseen-holdout claims. One fixed configuration, no parameter search; validation only through `--from` the frozen train run. Runner reconstructs market prefix, then cold strategy/account, and drains pending actions at EOF. Validation is development evaluation, not independent private scoring.

## 2. Čo funguje a ako to funguje

No cross-instrument forecast, hedge ratio or synthetic leg. Midpoint without offset, passive one-lot LIMIT per side, requote 100 ms, cap 12 including pending cancels. The exact original multi-simulator coordinator is archived; synchronized independent leg tapes are unavailable.

Execution uses the standard simulator API, 5 ms send/cancel delay, public depth 20, engine penalty band ±100, potential-position cap 1000, penalty 10000/s. Fills and inventory follow private events; outstanding and retiring orders reserve capacity. No guaranteed fills. All imported source and prior variants are preserved under [original_sources](../../research/native_method_ports_20261107/original_sources/). Native loader/unit checks cover risk reservations, cancellation, ownership filtering and model inference; a synthetic GLFT engine probe checks position plus pending quantities after every callback. These tests establish integration, not an edge.

No-trade measures total policy PnL only. A signal-off ablation and comparison with the established maker would be needed to attribute signal benefit or justify promotion.

## 3. Výsledky po spustení

Not run at registration. Decision: `pending`. Runner-owned request/result/metadata/outcome records will supply actual metrics. No profitability claim from the original fitting diagnostic.

### Priebežné pokusy

| UTC / run | Člen / model / effort | Pokus a výsledok |
| --- | --- | --- |
| 2026-11-07 / handoff | olexamatej / kimi-k3 / off | Imported source and drafts; 16 tests OK, optional Torch skipped; no new Arena runs or research commit. |
| 2026-11-07 / continuation | olexamatej / gpt-6.1-sol / medium | Audit, complete registration, native risk probe and fixed candidate replay; results pending. Original attribution preserved. |

### Completed native replay evidence

Baseline train [`20261107T153445868475Z-9d0dd03500ea`](../runs/20261107T153445868475Z-9d0dd03500ea/outcome.json), validation [`20261107T153708407076Z-e271ab9c466a`](../runs/20261107T153708407076Z-e271ab9c466a/outcome.json): PnL, fills, penalty and inventory all zero. Runner `compare` accepted identical data/windows, engine, environment and execution settings. Full requests, captured source, result, metadata and outcome are in each linked run directory. Runtime includes captured native build and replay; parallel runs make runtime a wall-clock observation, not a speed benchmark.

| Split / evidence | PnL = delta no-trade | DD sampled | Penalty | Fills / lots | Exact inventory min / max | Final I | Runtime s |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: |
| [train 20261107T153510535225Z-3750272f9472](../runs/20261107T153510535225Z-3750272f9472/outcome.json) | 2189 | 353 | 0 | 3265 / 3265 | -12 / 12 | -1 | 117.41 |
| [validation 20261107T153748844374Z-bf2cd0e00cdd](../runs/20261107T153748844374Z-bf2cd0e00cdd/outcome.json) | 418 | 335 | 0 | 1071 / 1071 | -12 / 12 | -1 | 109.54 |

Decision: `archive`. The one-book execution control is positive on both splits and meets its narrow execution criterion. This is not the original basket method: no hedge legs, fitted residual or cross-instrument PnL were measured. Archive as a reusable execution control; original basket research remains dependent on synchronized independent leg data. Test was not opened and no submission was made.

| UTC / run | Člen / model / effort | Actual result |
| --- | --- | --- |
| 2026-11-07 / 20261107T153510535225Z-3750272f9472 → 20261107T153748844374Z-bf2cd0e00cdd | olexamatej / gpt-6.1-sol / medium | Frozen native train → validation completed; metrics and exact extrema above. |
