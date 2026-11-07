# r1-20261107-160800z-native-port-deeplob-lite — DeepLOB-lite frozen import

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · medium.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T153727043088Z-3260a3619388](../runs/20261107T153727043088Z-3260a3619388/outcome.json) | r1-20261107-160800z-native-port-deeplob-lite-C001 | olexamatej · gpt-6.1-sol · medium | 362e8208 / train | Dokončeno | -35 | 48 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | -0.291667 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T154310871029Z-91bd9380a205](../runs/20261107T154310871029Z-91bd9380a205/outcome.json) | r1-20261107-160800z-native-port-deeplob-lite-C001 | olexamatej · gpt-6.1-sol · medium | 362e8208 / validation | Dokončeno | -48 | 67 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | -1.2 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r1-20261107-160800z-native-port-deeplob-lite / Round 1 |
| Člen tímu / model / reasoning effort | olexamatej / `kimi-k3` / `off` (initial import) |
| Vetva | `experiments/r1-20261107-160800z-native-port-deeplob-lite` |
| Parent | [r0-20261107-120000z-deeplob-lite](../r0-20261107-120000z-deeplob-lite/README.md) |
| Baseline | [no-trade](../../strategies/archive/round1/no_trade.py), same frozen engine/settings/data and seed 0 |
| Experimentálny kód | [strategy.py](strategy.py); root port retained as user-requested research alternative, no promotion implied |

## 1. Hypotéza

The imported frozen DeepLOB-lite passive policy can execute on Round 1 without penalty and produce positive development PnL versus no-trade.

Frozen candidate PnL > 0 versus matched no-trade on train and validation, zero breach penalty, absolute inventory <= 8, successful native execution within 900 seconds. Positive PnL alone is not signal attribution or promotion evidence.

Locked dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`: train `[8661,7200000000)` us, validation `[7200000000,9600000000)` us. Test remains closed. Prior team access prevents unseen-holdout claims. One fixed configuration, no parameter search; validation only through `--from` the frozen train run. Runner reconstructs market prefix, then cold strategy/account, and drains pending actions at EOF. Validation is development evaluation, not independent private scoring.

## 2. Čo funguje a ako to funguje

Embedded 2211-parameter spatial and temporal 1/3/5 convolution model; 4 channels x 16 frames x 3 genuine L2 levels; 100 ms horizon, confidence .40, passive one-lot quotes, cap 8. Missing depth clears history. Normalization and weights remain frozen; no Round 1 fitting or validation tuning.

The imported model was fitted on **the older development-prefix.csv**, SHA-256 `adeba4cb98f6e577b56c579a0eee0d25ecc6a63bd0250d0a40f5c648b5bebd22`, not Round 1. Rows 1–60000 fit, 60001–80000 diagnostic validation, labels purged by resolved row. Only 74 fit / 68 diagnostic examples. Original diagnostic accuracy .720588 versus majority .941176; return MSE .0640930 versus mean .0265141. These are negative prediction diagnostics, not Arena trading measurements. Seed 1729, 60 fixed epochs; replay seed 0. No claim of Round 1 train fitting. Frozen strategy SHA-256 `95b2a6148e2d26c9f30241974271fe7dafe0b83414fa3f5a78696ed4e3145da7`; weights `a037aa7b87f38fa63165384339b0358b58fc28779e95b254ad51ef7864eb85aa`. Original skeleton remains intact; final export is separately preserved in `research/native_method_ports_20261107/reexport/deeplob_lite.py`.

Execution uses the standard simulator API, 5 ms send/cancel delay, public depth 20, engine penalty band ±100, potential-position cap 1000, penalty 10000/s. Fills and inventory follow private events; outstanding and retiring orders reserve capacity. No guaranteed fills. All imported source and prior variants are preserved under [original_sources](../../research/native_method_ports_20261107/original_sources/). Native loader/unit checks cover risk reservations, cancellation, ownership filtering and model inference; a synthetic GLFT engine probe checks position plus pending quantities after every callback. These tests establish integration, not an edge.

No-trade measures total policy PnL only. A signal-off ablation and comparison with the established maker would be needed to attribute signal benefit or justify promotion.

## 3. Výsledky po spustení

Not run at registration. Decision: `pending`. Runner-owned request/result/metadata/outcome records will supply actual metrics. No profitability claim from the original fitting diagnostic.

### Priebežné pokusy

| UTC / run | Člen / model / effort | Pokus a výsledok |
| --- | --- | --- |
| 2026-11-07 / handoff | olexamatej / kimi-k3 / off | Imported source and drafts; 16 tests OK, optional Torch skipped; no new Arena runs or research commit. |
| 2026-11-07 / continuation | olexamatej / gpt-6.1-sol / medium | Audit, complete registration, native risk probe and fixed candidate replay; results pending. Original attribution preserved. |

### User-requested protocol amendment before measurement

The user requested retraining after the import audit. Supersedes the planned old-weight replay: fit the same 2211-parameter architecture on Round 1 `[8661,4800000000)` us, internal diagnostic `[4800000000,7200000000)` us. Labels must resolve strictly inside each interval; history may include causal prefix observations. Fit normalization, deadband and class weights only on the fit prefix. Seed 1729, 60 fixed epochs, AdamW lr .003, batch 128, weight decay .0001, no checkpoint/parameter selection from the diagnostic. No refit after the diagnostic. Train PnL therefore mixes fit and internal diagnostic periods and is descriptive; runner validation `[7200,9600)` seconds scores the frozen model. Old weights/export and diagnostics stay preserved. Candidate C001 will contain the newly trained weights; none has been registered or measured yet.

Round 1 refit completed: 3774 fit / 1612 internal diagnostic examples; accuracy .592432 versus majority .910670, return MSE .155287 versus mean .0683014. Weights `62d00ea315c63ed9dba4e0147954d900ee6ad62c3f5a3bce312f9af4cf2f4da4`. [Training metrics](../../research/native_method_ports_20261107/round1_training/metrics.json), [provenance](../../research/native_method_ports_20261107/round1_training/provenance.json). No changes selected from these diagnostics.

### Completed native replay evidence

Baseline train [`20261107T153445868475Z-9d0dd03500ea`](../runs/20261107T153445868475Z-9d0dd03500ea/outcome.json), validation [`20261107T153708407076Z-e271ab9c466a`](../runs/20261107T153708407076Z-e271ab9c466a/outcome.json): PnL, fills, penalty and inventory all zero. Runner `compare` accepted identical data/windows, engine, environment and execution settings. Full requests, captured source, result, metadata and outcome are in each linked run directory. Runtime includes captured native build and replay; parallel runs make runtime a wall-clock observation, not a speed benchmark.

| Split / evidence | PnL = delta no-trade | DD sampled | Penalty | Fills / lots | Exact inventory min / max | Final I | Runtime s |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: |
| [train 20261107T153727043088Z-3260a3619388](../runs/20261107T153727043088Z-3260a3619388/outcome.json) | -35 | 48 | 0 | 90 / 90 | -2 / 2 | 0 | 195.30 |
| [validation 20261107T154310871029Z-91bd9380a205](../runs/20261107T154310871029Z-91bd9380a205/outcome.json) | -48 | 67 | 0 | 40 / 40 | -2 / 2 | 2 | 96.77 |

Decision: `archive`. Round 1 fitting and frozen execution are complete. Prediction diagnostics remain worse than majority/mean controls. Both trading splits are negative (train -35, validation -48), so the preregistered positive-PnL criterion is refuted. No further tuning on validation. Archive the frozen trained alternative; no promotion. Test was not opened and no submission was made.

| UTC / run | Člen / model / effort | Actual result |
| --- | --- | --- |
| 2026-11-07 / 20261107T153727043088Z-3260a3619388 → 20261107T154310871029Z-91bd9380a205 | olexamatej / gpt-6.1-sol / medium | Frozen native train → validation completed; metrics and exact extrema above. |
