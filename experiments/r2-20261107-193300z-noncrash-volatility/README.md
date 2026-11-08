# Round 2 ordinary volatility and execution capture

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
| ID / round | r2-20261107-193300z-noncrash-volatility / 2 |
| Member / AI model / reasoning effort | LufyCZ / gpt-6.1-sol / xhigh |
| Branch | experiments/r2-20261107-193300z-noncrash-volatility |
| Created | 2026-11-07 19:33 UTC |
| Parent / baseline | [Original HB5/G diagnosis](../r2-20261107-183000z-top-three/DIAGNOSIS.md), [parameter/volatility study](../r2-20261107-185500z-vol-regime-params/README.md), historical R1 train market grid |
| Decision | pending; descriptive analysis only, no new policy or tuning |

## Hypothesis registered before measurement

The user asks whether non-crash volatility is larger than Round 1, whether the carried-over strategies exploit it, and how they could. A large untrimmed standard deviation does not establish larger ordinary fluctuations. Test the hypothesis that Round 2's ordinary one-second midpoint volatility exceeds Round 1 by at least 25%, after applying identical large-move exclusions. Report the measured ratio even if this hypothesis fails.

Economic mechanism: increased ordinary price motion may create more spread-capture or directional opportunities, but unfavorable conditional fill returns can outweigh that. Volatility itself does not imply predictable or executable profit. Check ordinary quote and IOC markouts, forecast-conditioned fill returns, spread/depth, temporal continuation/reversal and PnL of existing accounts outside excluded intervals. Distinguish signed post-fill returns from realized PnL and keep positions/accounts continuous.

## Locked descriptive protocol

Reuse existing committed market-only 1 s grids with matching sampling and source identities: R1 train [0,7200) and R2 train [0,3600). Verify their manifests and CSV hashes; compare the full historical grid plus a duration-matched first 60 min sensitivity. This reuses historical R1 observations without replaying the archived tape or selecting new parameters on it. Use ticks and simple-return basis points to remove the small price-level difference.

Predeclare exclusions before inspecting new volatility statistics:
1. Raw grid, reported transparently.
2. Identical ordinary-move screen on both rounds: a one-second absolute midpoint change strictly greater than 5 ticks is a large move; exclude that interval and 5 seconds on either side. Repeat at 3 and 10 ticks as sensitivity, without selecting one based on outcomes.
3. Distribution checks: median absolute change, mean absolute change, p90/p95/p99, centered SD, and fraction of squared changes attributable to large moves.
4. For prior full Round 2 replay observations, exclude the previously identified crash block [3600,4200) s as a separate sensitivity; also apply the identical large-move screens on a regular grid. Never concatenate retained pieces or create returns across removed gaps.

For execution, reuse the existing full HB5/G observation-only npz at /tmp/r2diag, with original results checked against recorded full-run evidence. These are strategy-interacted books, not the no-trade grid; compare their train subset against the market-only grid and disclose differences. Resample valid market-only touch snapshots as-of onto a regular 100 ms grid, excluding missing/stale observations. Never backfill initial missing prices. Distinguish retrospective crash exclusions (descriptive only) from causal trailing 30 s RMS of one-second returns, sampled strictly before each fill.

Use predeclared trailing-volatility bins [0,1.5), [1.5,2.5), [2.5,3.5), [3.5,5), [5,8), [8,infinity), inherited from the parent study, plus forecast-alignment bins side*prediction <-0.1, [-0.1,0.1], >0.1. Report regular quote orders excluding IOC kind 8 and emergency unwind 9 separately from IOC. Compute quantity-weighted post-fill midpoint marks at 0.1/1/5/30 s with complete valid endpoints and no excluded time anywhere in the marked interval. Show sample counts/quantity. Outcome-conditioned filtering is not a tradable gate or a counterfactual PnL improvement.

No new backtests, models, coefficient fitting, strategy changes, parameter sweep, promotion or submission. This is descriptive evidence over existing records, so there is no training/evaluation fit recipe to run. Any future trading variant must use the required Round 2 train-only expanding walk-forward benchmark. Original Round 2 validation/test are already exposed; this task does not claim fresh holdout evidence.

## Results

Not measured at registration. Save script, input identities, self-checks, machine-readable metrics and figures, then interpret hypothesis -> mechanism -> actual result. Include limitations, failed checks and attribution for all attempts.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 19:33 | LufyCZ / gpt-6.1-sol / xhigh | Register fixed comparison, exclusion definitions and execution diagnostics | not run |

## Completed result, 2026-11-07 19:38 UTC

[Full findings, figures, definitions and proposed tests](REPORT.md). Primary ordinary one-second SD is 0.927 ticks in R1 vs 1.113 in R2 (+20.0%). The registered >=25% hypothesis fails under that screen, although everyday volatility is moderately higher. Large moves >5 ticks account for 81.4% of squared R2 train returns. On screened ordinary intervals both quote and IOC five-second marks are positive. Opposing-forecast quotes remain weak; blind reversal/momentum do not cover crossing costs. Proposed policy improvements are untested. Decision: archive descriptive evidence, no promotion/submission.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 19:35–19:38 | LufyCZ / gpt-6.1-sol / xhigh | Existing verified market grids and two reconciled replay records; fixed 3/5/10-tick screens, forward marks and serial diagnostics | Completed without new backtests; results/ retains statistics, provenance and self-checks; archive |
