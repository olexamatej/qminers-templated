# r2-20261107-215000z-ifjm6701-inventory — IFJm6701: Forecast-target inventory skew, with optional IOC reserve

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · medium.

Stav práce přebíráme z [evidence kampaně](../../research/ifjm67xx_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../../research/ifjm67xx_20261107/checks.json) |
| Měření | [Hotovo](../../research/ifjm67xx_20261107/summary.json) |
| Vyhodnocení | [Hotovo](../../research/ifjm67xx_20261107/README.md) |
| Začlenění | [Začleněno](final/IFJm6701.py) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T215524316438Z-cbaecad2b2b6](../runs/20261107T215524316438Z-cbaecad2b2b6/outcome.json) | IFJm67xx-baseline | olexamatej · gpt-6.1-sol · medium | 88ff641e / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261107T215551538431Z-38eb06a87d0d](../runs/20261107T215551538431Z-38eb06a87d0d/outcome.json) | IFJm67xx-baseline | olexamatej · gpt-6.1-sol · medium | 88ff641e / train | Dokončeno | 173027 | 3311 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34605.4 | 4614.05 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 31808.0; F2: 52505.0; F3: 40641.0; F4: 23242.0; F5: 24831.0 |
| [20261107T215849076841Z-f75046c3a889](../runs/20261107T215849076841Z-f75046c3a889/outcome.json) | IFJm6701-selected | olexamatej · gpt-6.1-sol · medium | 88ff641e / train | Dokončeno | 172803 | 3311 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34560.6 | 4608.08 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 31622.0; F2: 52655.0; F3: 40601.0; F4: 23458.0; F5: 24467.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Attribution: olexamatej / gpt-6.1-sol / medium, detected by repository session resolver.
Parent: IFJ selected at commit `4667b12427990f33d39facfdae8a493093d2289d`, source SHA256 `425774f352041bdccbbad56e4ed122b02700483b8223ec4b03dc8d35bb097823`.
Branch: `experiments/ifjm67xx`. Baseline is a frozen byte copy, never modified.

## 1. Hypothesis (before measurement)

A bounded target q*=100*tanh(k*forecast) changes passive fair and optionally reserves same-side quote capacity for IOC; never forces a target IOC.
This improves executable signal use without adding a large ML model. Each track starts independently from IFJ, never from another track's winner.

Primary success: >=2% aggregate PnL improvement over fresh exact baseline, >=4/5 paired fold wins, 5/5 positive folds, penalty <= baseline+250, maximum fold sampled drawdown <=1.15*baseline. Improvements outside that rule remain development candidates, not qualified promotions.

Protocol: Round2 dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, five expanding folds, initial fraction .375, score [1350,3600)s, account/orders/online state reset per fold; market-only prefix reconstruction. Default runner `experiment.py run --config ...` without split. Original fixed IFJ coefficients fitted first 1350s; no per-fold refit claimed. Forward auxiliary offline fits use first [60,1350) seconds, labels fully before1350, extra embargo0, original EMA feature state starts at tape beginning. No label crosses a fit boundary.

Shared frozen budget: <=64 remote evaluations total, including controls/repeats and supplementary full-fit uploads. Initial wave is frozen in `research/ifjm67xx_20261107/manifest.json` before submitting. At most one adaptive wave of <=12 configurations, predeclared after initial results. Selection uses train WF only; full replay cannot select parameters. Per-track best WF candidate and exact baseline get continuous full-public-tape replay.

User explicitly requests full-tape training too: after freezing policies, refit the original 15-feature forecast on all available R2, with label mid(t+505ms)-mid(t+5ms), complete labels only. Full-fit continuous replay and remote WF are **in-sample / contaminated by fit**, never OOS or eligibility evidence. Frozen original and first-prefix execution-aligned refit controls distinguish training from policy changes. All R2 including former holdout already exposed; new private/unseen data unavailable. Remote upload means research runner, not organizer competition submission.

Metrics: PnL, per-fold PnL, PnL/lot, sampled max drawdown, penalty, fills/volume, terminal inventory; maker/taker 1s signed markouts and calm/gated + spread regimes through separate diagnostic replay if compact HTTP response cannot provide them. Report exact source/data hashes and failed attempts. Python/native parity and disabled controls must preserve baseline actions and outcomes.

## 2. Mechanism

A bounded target q*=100*tanh(k*forecast) changes passive fair and optionally reserves same-side quote capacity for IOC; never forces a target IOC.
Risk band remains +/-100, max order200, latency5ms, hard potential1000, penalty10000/s. Original IFJ cancel-replace behavior retained except explicit reserved quote capacity; it can exceed the band during cancel latency. No claim of strict cancel-confirmed sizing.

## 3. Actual results

Not run. Pending implementation and remote measurement.

## Progress

- 2026-11-07T21:48:47.802498+00:00: registration; olexamatej / gpt-6.1-sol / medium.

Implementation frozen: standalone strategy.py; generated exact uploads and parameter budget in [manifest](../../research/ifjm67xx_20261107/manifest.json). Synthetic disabled controls match original ordered actions/private events and results. IFJm6702 online mode is a ten-input normalized SGD markout regressor, labels mature 1s after private fill, target clipped +/-10 ticks, minimum50 labels, rule fallback; selective labels are a limitation. IFJm6703 auxiliary windows50/100/500ms; latency-aligned OLS uses first1350s only and has a matched refit control. Full tape feature recording was expressly authorized and is not an economic selection.

Wave1 completed: all36 remote batches completed including exact baseline/disabled controls. Wave2 frozen before submission (12 configs): smaller inventory skew; modest toxicity margins; soft momentum without hard reversal veto. Evidence and rationale in manifest-wave2.json; full track replays not used for selection.

Frozen finalist before check/full: `IFJm6701-w2-k2.0-s0.0005`, train WF 172803.0, paired wins 2/5. Decision by preregistration: archive-as-experimental-variant. Selected source: `experiments/r2-20261107-215000z-ifjm6701-inventory/final/IFJm6701.py`. Full-fit counterpart changes only original15 OLS coefficients, fit receipt in fits/full.json. Exact repeats and in-sample uploads frozen in manifest-final.json. No further policy tuning.

## Completed full-tape confirmation (2026-11-07T22:07:32.219297+00:00)

**Entire Round2, start to finish, one continuous account:** 470590.05 net PnL vs IFJ 470459.05; delta +131.00. Full penalty 766.95, volume 1299794, sampled DD 10428.00, PnL/lot 0.3620. Maker1s mark/lot 0.10; take1s mark/lot 0.77. All metrics and calm/gated regimes: [campaign report](../../research/ifjm67xx_20261107/README.md), [summary](../../research/ifjm67xx_20261107/summary.json).

Full-tape trained15-feature coefficients, same frozen policy: **363884.30 full PnL**, penalty 1231.70. This is in-sample, not OOS. [Full-fit source](final/IFJm6701_fullfit.py).

Forward WF: 172803.00; 2/5 paired wins; central run `20261107T215849076841Z-f75046c3a889`; exact remote repeat matches. Decision: **archive as experimental variant, keep IFJ baseline**; preregistered full improvement criterion fails. Selected source: [IFJm6701.py](final/IFJm6701.py). User authorized full-data confirmation and push to main. No organizer submission.
