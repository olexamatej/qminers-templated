# r1-20261107-131000z-maker-validation-pair — Ověření C001 a A2 na validation

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-131000z-maker-validation-pair / Round 1 / Matyas + Claude agent (na pokyn Matyase) |
| Vetva | `experiments/r1-20261107-131000z-maker-validation-pair` |
| Stav / rozhodnutie | `planned` / `pending` |
| Vytvorené | 2026-11-07 13:10 UTC |
| Parent | Zmrazené train běhy C001 [`…e23134dc6c55`](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json) a A2 [`…0f40e9192f74`](../runs/20261107T125746134776Z-0f40e9192f74/outcome.json) |
| Baseline | C001 na stejném validation bloku |

## 1. Hypotéza

**Pokud A2 (stažení ohrožené strany při |pred| > 0.5) skutečně přidává hodnotu, pak na validation `[7200, 9600) s` vydělá víc než C001, obě bez penalizace a s kladným PnL.**

- Spuštění: `experiment.py run --from <train-run> --split validation` – přesně uložený kód, parametry a prostředí, bez úprav.
- Validation rozpočet: tyto 2 konfigurace jsou první 2 z týmových 12. Jiné Round 1 validation běhy přes runner zatím neexistují.
- Pravidlo výběru (předem): obě penalty 0 a PnL > 0; vyšší validation PnL vyhrává, při rozdílu < 2 % se volí jednodušší C001.
- Omezení předem: validation není týmově neprohlédnutá – [mm-capacity](../r1-20261107-123500z-mm-capacity/README.md) dříve vyhodnotil 75 % tohoto bloku (jiná strategie) a archivovaná větev analyzovala celý soubor. Výběr C001/A2 ale validation nepoužil. Test se neotevírá.

## 2. Čo funguje a ako to funguje

Beze změny kódu; viz parent reporty.

## 3. Výsledky po spustení

not run
