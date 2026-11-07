# r2-20261107-213200z-ifj-reachable-edge — Depth-priced reachable IOC edge

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-astra · high.

Stav práce přebíráme z [evidence kampaně](../../research/ifj_astra_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](IMPLEMENTATION.md) |
| Měření | Čeká |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [client-ifj-baseline](../runs/client-ifj-baseline/outcome.json) | baseline | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171682 | 3311 | 250 |
| [client-ifj-baseline_repeat](../runs/client-ifj-baseline_repeat/outcome.json) | baseline_repeat | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171682 | 3311 | 250 |
| [client-ifj-control_no_quotes](../runs/client-ifj-control_no_quotes/outcome.json) | control_no_quotes | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 105785 | 3311 | 0 |
| [client-ifj-control_no_takes](../runs/client-ifj-control_no_takes/outcome.json) | control_no_takes | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 91934 | 5100 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Attribution: Dominik Huml / gpt-6-astra / high. Branch: `experiments/r2-ifj-astra-20261107`.
Parent: [IFJ](../r2-20261107-205200z-insert-fair-jump-mm/README.md), base commit `4139a959b670905be7a3e971240eac216bfc7188`; submitted strategy SHA256 `e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`.

## Hypothesis (preregistered before measurement)

Price IOC limits by forecast surplus after the actual visible executable level, allowing bounded multi-level reach only when each marginal level clears a regime-specific safety margin. This differs from unconditional one-tick slip or capacity increases.

Compare to a fresh exact IFJ baseline (historical WF 171682, folds 31793/51006/40462/23242/25179, penalty 250). Success: aggregate >= 1.02 times fresh baseline, >=4/5 paired fold wins, total penalty <= baseline+250, maximum fold sampled drawdown <=1.15 times baseline. Smaller improvements remain development candidates, not qualified promotions. Report volume, ending inventory and inventory quantiles as well. Freeze and exactly repeat any qualifying source. All attempts, failures and negative families remain discoverable.

## Mechanism and protocol

Price IOC limits by forecast surplus after the actual visible executable level, allowing bounded multi-level reach only when each marginal level clears a regime-specific safety margin. This differs from unconditional one-tick slip or capacity increases.

Only remote upload runner, wrapping `experiment.py run --config ...`: expanding-walk-forward-v1, five folds, initial fraction .375, locked Round2 train [67,3600000000) us, dataset SHA256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Fresh account and online state per fold; book reconstructed from market-only prefix. Original fixed IFJ OLS coefficients trained on first 1350s, label horizon .5s, remain unchanged. No claim of per-prefix refit. Preserve fit source/label boundaries from parent; no new fit artifacts.

Shared campaign budget: at most 360 submitted evaluations, initial wave up to 216 diverse variants across A/B/C, then up to 120 adaptive variants/combinations and 24 baselines/controls/repeats. Specific parameter manifests and exact source hashes are frozen before each wave. Single client owns bounded inflight (max 30, reduced by live capacity); backoff 409/429. No local economic substitute.

Verification: disabled controls must reproduce baseline fold metrics; synthetic examples check marginal price/side symmetry, causal maturity and cooldown behavior; exact source hashes and native backend must be checked. Economic criteria require remote fold measurements, not unit tests.

User exception on 2026-11-07: now explicitly requests a continuous full-public-R2 replay for every candidate as well as WF results. Full-tape data are exposed development data, never independent holdout. Selection protocol remains train WF. The verified API currently exposes only five-fold evaluation; full-tape metrics stay unavailable with this reason unless compatible remote support becomes available. Never equate sum of folds to full-tape PnL. No competition submission.

## Actual results

Not run at registration. Exact uploaded source, client receipt, job/run IDs and complete returned JSON will be retained. Endpoint does not currently export original filesystem receipts; returned evidence is explicitly labelled client-received, never fabricated as an original request.

## Progress

- 2026-11-07 preregistration: Dominik Huml / gpt-6-astra / high; no new economic measurements yet.
