# Remote HTTP upload records — provenance bridge

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T203536990802Z-291173ca1b5b](../runs/20261107T203536990802Z-291173ca1b5b/outcome.json) | upload | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 9994.64 | 45488 | 1009.36 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

The deployed HTTP service assigns every uploaded hypothesis the literal ID `upload`
and candidate ID `upload`, independently inside each isolated job directory. Imported
immutable requests retain that original identity; this report makes those records
discoverable without rewriting their source, attribution or results.

## 1. Hypothesis

The service's infrastructure claim is completion of five locked Round 2 train folds,
not improvement of any strategy. Research hypotheses and decisions remain in their
own Zx reports. Importing evidence does not promote or submit a strategy.

## 2. Mechanism and provenance

[Zx1 remote continuation](../r2-20261107-202011z-zx1-baseline-audit/README.md)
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
