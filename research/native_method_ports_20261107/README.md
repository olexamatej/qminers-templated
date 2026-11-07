# Native method imports — 2026-11-07

Initial import: olexamatej / kimi-k3 / off. Audit and completion: olexamatej / gpt-6.1-sol / medium (session detected by runner).

The handoff had no new Arena runs or commits. Three reports register fixed replay hypotheses before measurement. Original sources are preserved unchanged, including the untrained DeepLOB skeleton; `reexport/deeplob_lite.py` is the final frozen artifact. `original_sources/glft_ofi_before_port.py` preserves the existing GLFT root version before replacement. Original basket SHA-256: `68684fb23e1b31345fa5b0095a362d8fb88f2248d418ebebc7be50c1d9b40ec3`.

DeepLOB was fitted on an older dataset prefix, not the current Round 1 tape. At the user’s request it was subsequently retrained from scratch on Round 1 [8661,4800000000) us with an internal diagnostic on [4800000000,7200000000) us; no fit or tuning used locked validation/test. New weights and training provenance are in `round1_training/`. Basket replay evaluates only one-book execution, not the archived multi-instrument hypothesis. GLFT required a batch-reservation correction from the previous session and L2 aggregation correction during this audit. The original research and prior evidence remain intact. No submission is authorized.

GitHub read-only audit: repository private; antoninkriz has Write (includes Read). No access settings changed.

## Completed native measurements

| Policy | Train PnL | Validation PnL | Penalty (both) | Report |
| --- | ---: | ---: | ---: | --- |
| GLFT C002 (bounded bins) | 1027 | 382 | 0 | [Evidence](../../experiments/r1-20261107-160800z-native-port-glft-ofi/README.md) |
| DeepLOB-lite, Round 1 retrained | -35 | -48 | 0 | [Evidence](../../experiments/r1-20261107-160800z-native-port-deeplob-lite/README.md) |
| One-book basket execution control | 2189 | 418 | 0 | [Evidence](../../experiments/r1-20261107-160800z-native-port-basket-execution/README.md) |
| Matched no-trade | 0 | 0 | 0 | Baseline records linked from all reports |

All successful runs used `simulator._engine_native`, seed 0, identical locked splits and engine settings. Validation uses each frozen train run through `--from`. Exact inventory extrema, fills, drawdown, runtime and original runner evidence are in the reports and immutable run notes. These are reset-account development windows, not a continuous full-tape replay. No reserved test was opened; no submission was sent.

DeepLOB's fixed 60-epoch Round 1 refit has 3774 fit / 1612 internal diagnostic examples. Diagnostic accuracy .592432 vs majority .910670; return MSE .155287 vs mean .0683014. Prediction and trading evidence do not support promotion. GLFT and one-book execution are positive versus no-trade, but have no signal-off or established-maker comparison here; retained as archived research alternatives, not promoted contributions. Original multi-instrument basket cannot be measured from the single-instrument tape.

The original GLFT C001 runner attempt was interrupted after a growing continuous-distance fit cost was observed. Its request, captured sources and interruption note are preserved; it has no outcome.json and no completed PnL. C002 fixes the issue with 81 half-tick bins including a 40-tick overflow bucket. No failed attempt is hidden or counted as a completed result.
