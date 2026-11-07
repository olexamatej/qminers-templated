# R2 perfect-foresight capacity: executable oracle and certified ceiling

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · medium. Zpětně doplněno v [attribution.json](../attribution.json): Active T3/Codex runtime and configured Git identity; registration c9093485.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Attribution: Dominik Huml / gpt-6.1-sol / medium. User explicitly requested profit with ideal future market knowledge, not asset capitalization. This is a noncausal hindsight diagnostic, not a deployable strategy, forecast experiment, promotion or submission.

## Hypothesis and fixed scope before measurement

Measure an achievable perfect-foresight PnL on locked R2 train only, and a separately certified relaxed upper bound. Exact global simulator optimum is unknown unless bounds meet. Never label a heuristic planner or its planning value the exact maximum.

Source dataset SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Make a byte-preserved prefix containing only timestamps in `[67,3600000000)` microseconds; verify its 1,313,720 rows and last timestamp. Read boundary timestamp before parsing any excluded economic fields. No validation/test. Prior train exposure: complete market anatomy and earlier registered trading experiments.

Use existing `max_gain.py` DP maker+taker planner with exactly two plan/replay iterations, position band 100, and existing `hindsight_pnl.py` fixed 1s IOC oracle with position 100. Actual native simulator PnL is the feasible lower bound; preserve both attempts. Use `maximum_pnl.py` lifetime-accounting certificate, fixed 10s buckets, 30s solver budget, baseline fixed HB5, including hard cap/penalty/terminal bound. Compare only continuous accounts on this same train prefix. DP planning values are not upper-bound certificates; relaxed certificates are not achievable PnL.

Verification: existing focused tests for oracle planner, IOC replay and certificate, native-backend assertion, prefix identity/cutoff, actual simulator results, exact arithmetic certificate re-evaluation and lower<=upper. Record original script hashes and every result, including failures. No parameter search; no new causal policy is tested or promoted. Expanding walk-forward remains required for a later deployable candidate, but does not estimate the single-account clairvoyant ceiling requested here.

## Results

Not run at registration. Evidence will be retained in `research/r2_oracle_capacity_20261107/`; decision pending.

## Measured outcome

Decision: archive completed noncausal diagnostic, no strategy promotion. Native maker/taker oracle after two preregistered iterations achieved **903223.07**, including **5185.93** penalty, ending flat. Fixed 1s IOC oracle achieved **263904**, zero penalty and flat ending. Same-prefix continuous native HB5 achieved **55423.52**; do not compare directly with reset-account walk-forward totals.

The general maximum is unresolved. The strict lifetime certificate failed closed because its terminal proof requires an uncancelled final G buy, whereas this train prefix ends with G sell. The separate flat-ending-only static upper bound is 866079636 and is too loose to estimate attainable PnL. No unsupported proof guard was changed.

[Full report](../../research/r2_oracle_capacity_20261107/REPORT.cs.md), [verified summary](../../research/r2_oracle_capacity_20261107/results/verified-summary.json), [reproduction](../../research/r2_oracle_capacity_20261107/REPRODUCE.md). Existing targeted tests: 3 planner + 6 certificate + 5 IOC tests passed. Artifact checks verify native source, prefix/config equality and actual result accounting. Initial Python-reference baseline is retained separately; native rerun has identical result values. All attempts: Dominik Huml / gpt-6.1-sol / medium. No reserve data, submission or live strategy change.
