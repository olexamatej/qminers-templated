# r2-20261107-220800z-ifj-jumpk2-fk07-remeasure — IFJ jumpk2 with FAIR_K 0.7, local re-measurement and full tape

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · unknown; LufyCZ · claude-opus-5-5 · xhigh; Padi142 · claude-sonnet-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Original remote measurement, runner job 2ee0a7a42db24ecf841f598e492a1ba4 (lead-ifj-jumpk2-fairk jk2_fk07); the runner records member and model but not effort. This run is a local re-measurement by Padi142; Author of the base strategy final/ifj_jumpk2.py (r2-20261107-205200z-insert-fair-jump-mm).

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T220406129120Z-31d8909388c9](../runs/20261107T220406129120Z-31d8909388c9/outcome.json) | r2-20261107-220800z-ifj-jumpk2-fk07-remeasure-C001 | Padi142 · claude-sonnet-5-5 · high | 88ff641e / train | Dokončeno | 177456 | 3211 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35491.2 | 4732.16 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34091.0; F2: 53013.0; F3: 41812.0; F4: 23765.0; F5: 24775.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-220800z-ifj-jumpk2-fk07-remeasure / 2 |
| Original measurement | Padias / claude-opus-5-5 / effort not recorded, runner job `2ee0a7a42db24ecf841f598e492a1ba4`, run `20261107T215725971686Z-5d99cd4686b1` (`lead-ifj-jumpk2-fairk jk2_fk07`) |
| Base strategy author | LufyCZ / claude-opus-5-5 / xhigh, [final/ifj_jumpk2.py](../r2-20261107-205200z-insert-fair-jump-mm/final/ifj_jumpk2.py), SHA-256 `d38d11fc…df8d` |
| Re-measurement run by | Padi142 / claude-sonnet-5-5 / high |
| Parent | [Insert-fair jump MM](../r2-20261107-205200z-insert-fair-jump-mm/README.md) |
| Code | [strategy.py](strategy.py), SHA-256 `03a46317e4158b23f84b2a0737db89d08252359d8e38191bdf4463c9ea6b0b0c`; differs from the base by one line, `FAIR_K = 0.7` instead of `0.6` |

## 1. Hypothesis

**If** Lukas's frozen `ifj_jumpk2.py` is run with only `FAIR_K` changed from 0.6 to 0.7, **then** it reproduces the runner job's walk-forward PnL of 177456, **because** the plan and simulator are deterministic.

- Purpose: the remote API returns metrics but no run record or PnL curve, so the dashboard could not show this result. This is a reproduction, not a new idea, and changes nothing else.
- Provenance of the original upload: stated by the agent that ran it (base file plus `FAIR_K`). The runner does not expose the upload's hash, so identity is checked by matching every fold metric instead of bytes.
- Success criterion: per-fold PnL, penalty, fills and volume equal the runner job.
- Protocol: Round 2 train, default expanding walk-forward (5 folds, initial fraction 0.375), dataset `88ff641e…f9f4`. The full-tape replay below is a separate, user-requested measurement.

## 2. Mechanism

Unchanged from the [parent report](../r2-20261107-205200z-insert-fair-jump-mm/README.md): insert-price fair-value forecast, volatility gate and in-band jump-onset take. `FAIR_K` scales how far the forecast moves fair value away from the mid (`fair = mid + FAIR_K * pred`), so 0.7 skews quotes and takes slightly harder than 0.6.

## 3. Results

Runs are in the generated block above.

| Measure | Runner job (Padias) | Local, walk-forward | Local, full tape |
| --- | ---: | ---: | ---: |
| PnL | 177456 | 177456 | **481670.05** |
| Penalty | 250 | 250 | 666.95 |
| Fills | 4493 | 4493 | 11765 |
| Traded volume | 478667 | 478667 | 1239844 |

- **Reproduction holds.** All five folds are identical on PnL, penalty, fills, volume, inventory, drawdown and cash, so the local file behaves exactly like the upload.
- **Effect of `FAIR_K` 0.7.** Against the unmodified `ifj_jumpk2` the walk-forward gain is about +1.8k (175644 → 177456, about 1 %); on the full tape it is about +1.6k (480099 → 481670). A small gain from one tuned parameter on data already used for tuning, not evidence of a new mechanism.
- **Full tape.** Continuous replay of the whole 100-minute tape, requested by the user. It includes the explored [3600, 6000) window, so it is not holdout evidence; the whole tape was already economically exposed (see [ROUND2_SPLITS](../ROUND2_SPLITS.cs.md)). Raw result: [results/full-tape-result.json](results/full-tape-result.json); dashboard record: [whole-dataset-results.json](whole-dataset-results.json).

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:03 / registration | Padi142 / claude-sonnet-5-5 / high | Register hypothesis and candidate | not run |
| 2026-11-07 22:04 / walk-forward run | Padi142 / claude-sonnet-5-5 / high | Five-fold walk-forward, native simulator | 177456, identical to the runner job |
| 2026-11-07 22:06 / full tape | Padi142 / claude-sonnet-5-5 / high | Continuous full-tape replay, user-requested | 481670.05, penalty 666.95 |
