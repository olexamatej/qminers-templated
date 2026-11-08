# Remote HTTP upload records — provenance bridge

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T203536990802Z-291173ca1b5b](../runs/20261107T203536990802Z-291173ca1b5b/outcome.json) | upload | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9994.64 | 45488 | 1009.36 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1998.93 | 266.524 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18840.0; F2: -32968.0; F3: -8679.36; F4: 13766.0; F5: 19036.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

The deployed HTTP service assigns every uploaded hypothesis the literal ID `upload`
and candidate ID `upload`, independently inside each isolated job directory. Imported
immutable requests retain that original identity; this report makes those records
discoverable without rewriting their source, attribution or results.

## 1. Hypothesis

The service's infrastructure claim is completion of five locked current-round train folds (Round 3 since 8 November; earlier rows are Round 2),
not improvement of any strategy. Research hypotheses and decisions remain in their
own Zx reports. Importing evidence does not promote or submit a strategy.

## 2. Mechanism and provenance

[Zx1 remote continuation](../../archive/round2/experiments/r2-20261107-202011z-zx1-baseline-audit/README.md)
registered the unchanged HB8/HB5 uploads before execution. HTTP job IDs and failed
pre-run receipts live there. Successful records are imported intact under
`experiments/runs/`; this bridge holds no second archive. A pre-run failure without
a runner ID is not presented as a completed run. Later direct remote CLI executions
retain their original Zx-specific hypotheses and do not belong to this bridge.

## 3. Results and limits

Use the generated record links and originating research report. The imported HB5
HTTP control used automatic HB25 fitting; fixed controls require a compatible
comparison. Public development evidence is not an untouched holdout or private
profit estimate. No new measurement was run to create this provenance bridge.
