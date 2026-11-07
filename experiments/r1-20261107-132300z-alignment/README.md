# Jednotná reprodukce a audit experimentů

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Existující politiky lze reprodukovat na jediném Round 1 train se stejným enginem, účetnictvím a metrikami. Kritérium: všechny proveditelné politiky mají zachycené vstupy, dokončený běh a strict compare se stejnou cohort. Změny risku jsou explicitní, nikoli signal-only srovnání. Nejde o novou hypotézu ziskovosti.

## 2. Mechanismus

[Protokol](../../research/experiment_alignment_20261107/PROTOCOL.cs.md): nové neměnné kandidáty odvodit z původních konfigurací, deduplikovat identické zdroje/parametry/seedy, přehrát pouze zamčený train nativním enginem. Původní evidence zůstává v archivu. Analytické a technické pokusy mají odpovídající metriky.

## 3. Výsledky

Před během: not run. [Aktuální audit](../../research/experiment_alignment_20261107/REPORT.cs.md), [strojové výsledky](../../research/experiment_alignment_20261107/results.json). Žádné submission/final/validation.
