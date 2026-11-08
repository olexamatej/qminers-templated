# r1-20261107-131000z-maker-validation-pair — Ověření C001 a A2 na validation

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-131000z-maker-validation-pair / Round 1 / Matyas + Claude agent (na pokyn Matyase) |
| Vetva | `experiments/r1-20261107-131000z-maker-validation-pair` |
| Vytvorené | 2026-11-07 13:10 UTC |
| Parent | Zmrazené train běhy C001 [`…e23134dc6c55`](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json) a A2 [`…0f40e9192f74`](../runs/20261107T125746134776Z-0f40e9192f74/outcome.json) |
| Baseline | C001 na stejném validation bloku |

## 1. Hypotéza

**Pokud A2 (stažení ohrožené strany při |pred| > 0.5) skutečně přidává hodnotu, pak na validation `[7200, 9600) s` vydělá víc než C001, obě bez penalizace a s kladným PnL.**

- Spuštění: `experiment.py run --from <train-run> --split validation` – přesně uložený kód, parametry a prostředí, bez úprav.
- Validation rozpočet: tyto 2 konfigurace jsou první 2 z týmových 12. Jiné Round 1 validation běhy přes runner zatím neexistují.
- Pravidlo výběru (předem): obě penalty 0 a PnL > 0; vyšší validation PnL vyhrává, při rozdílu < 2 % se volí jednodušší C001.
- **Doplněno po běhu (13:20 UTC):** souběžně koordinátor kampaně zmrazil vlastní validační kohortu tří konfigurací (T17-C002, T20-C002, inventory-mm-audit-C004 = cap 20); ještě neběžela. S našimi dvěma běhy jde o 5 z 12 konfigurací. Pokus queue-mm mezitím mimo runner spustil InventoryMarketMaker i na testu, takže test už pro tuto strategii není neviděný.
- Omezení předem: validation není týmově neprohlédnutá – [mm-capacity](../r1-20261107-123500z-mm-capacity/README.md) dříve vyhodnotil 75 % tohoto bloku (jiná strategie) a archivovaná větev analyzovala celý soubor. Výběr C001/A2 ale validation nepoužil. Test se neotevírá.

## 2. Čo funguje a ako to funguje

Beze změny kódu; viz parent reporty.

## 3. Výsledky po spustení

Spuštěno 13:12 UTC přes `experiment.py run --from <train-run> --split validation`: uložený kód/parametry/prostředí parentů, flat cold start s knihou z prefixu, EOF drain. Python 3.13.9, Python reference engine (zachycený zdroj parentů). [compare-validation.md](compare-validation.md), [diagnostics-validation.json](diagnostics-validation.json).

| Run | Kandidát (parent) | PnL | Δ vs C001 | DD | Penalty | Fills / objem | Konc. inventory | Bloky 20 min | Markout 1 s / 10 s | Runtime |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | --- | --- | ---: |
| [`…ca3f34244fe9`](../runs/20261107T131215916157Z-ca3f34244fe9/outcome.json) | C001 (`…e23134dc6c55`) | **88 384** | — | 697 | 0 | 5 956 / 528 506 | −100 | 43 908 · 44 476 | 0.153 / 0.165 | 17 s |
| [`…8d575f266205`](../runs/20261107T131215916157Z-8d575f266205/outcome.json) | A2 (`…0f40e9192f74`) | 88 123 | −261 (−0.3 %) | 678 | 0 | 5 289 / 483 182 | −100 | 42 722 · 45 401 | 0.172 / 0.194 | 27 s |

### Záver a rozhodnutie

- Obě podmínky splněny (penalty 0, PnL > 0). A2 nevydělal víc než C001 → hypotéza o přínosu A2 **vyvrácena** na validation; rozdíl < 2 % → pravidlo vybírá jednodušší C001.
- C001 drží tempo z train (train ~41 k / 20 min, validation ~44 k / 20 min). A2 má lepší markout na lot, ale menší objem; čistý efekt nulový.
- Rozhodnutí: C001 (`strategies/inventory_market_maker.py`) je vybraný kandidát Round 1 podle validation; A2 archivovat. Použity 2 z 12 validačních konfigurací. Test neotevřen; jeho otevření (`final`) je samostatné rozhodnutí týmu a validation/test nejsou týmově neprohlédnuté.
