# Rychlá smyčka: od výsledku k dalšímu pokusu

Celý postup pro agenty je v [market-experiment](../skills/market-experiment/SKILL.md); přehled příkazů v [briefingu](../CORE-KNOWLEDGE-AGENTIC.md#toolbox). Zde jen stručně.

```bash
uv run python experiment.py focus                      # srovnatelné kohorty a jejich baseline
uv run python experiment.py focus --baseline <run>     # všechny uložené varianty proti baseline
uv run python experiment.py explain <run>              # odkud se bere PnL: spread, inventář, místa odeslání
uv run python tools/signal_lab.py --feature ofi_1s     # predikuje příznak po spreadu a 5 ms latenci?
uv run python experiment.py idea <id> --baseline <run> --claim ... --mechanism ... --control ...
uv run python experiment.py try <id> --variant off --variant on:FLAG=1
uv run python experiment.py explain <run> --baseline <run>
```

## Jak číst screening

- `advance`: zisk alespoň 2 % z |baseline|, **párové t ≥ 2** a pokuta i propad v rozpočtu. Je to vývojový důkaz, nikoli promotion ani validace.
- `inspect`: zisk dosáhl minima, ale párové t < 2, nebo překročil rizikový rozpočet.
- `stop`: žádné nebo příliš malé zlepšení. Nerozšiřuj stejný grid.
- `repeat`: stejný zdroj, parametry, seed a fit se stejným výsledkem.

Párové t počítá [`experiment_tools/paired.py`](../experiment_tools/paired.py) z uložených sekundových PnL křivek obou běhů: rozdíl sečte do 30/60/150 s bloků uvnitř foldů a použije největší chybu. Pět foldů samo o sobě nemá sílu rozlišit šum; dřívější pravidlo „60 % foldů kladných“ platí jen při explicitním `--min-wins` nebo u záznamů bez křivek. `paired` navíc ukazuje nejmenší rozlišitelný rozdíl, klidný a volatilní režim a podíl zisku v několika blocích.

Kritéria (`--min-gain-pct`, `--min-t`, `--min-wins`, `--max-penalty`, `--max-drawdown`) zvol před měřením. Validation, check a final/test se nikdy neotevírají. Součet foldů není full-tape PnL.

## Co dělá `try`

Zveřejní `hypothesis.json` (časová značka záznamu je předregistrace), zaregistruje varianty jako `<id>-<jméno>`, znovu použije změřenou baseline, pokud se evaluátor nezměnil (jinak změří `baseline.py`), spustí nové varianty souběžně na stejném walk-forward plánu, ověří, že kontrola `off` přesně reprodukuje baseline, zapíše `screens/<id>.md` a obnoví katalog. Shodné varianty se nespouštějí znovu; upravený `strategy.py` dostane nové ID `-v2`. Parametry musí být argumenty konstruktoru strategie.

Výsledek a rozhodnutí zapiš do `## Results` reportu a commitni příkazem, který `try` vypíše (`tools/commit_paths.py`). Nižší úroveň runneru (`new`, `hypothesis`, `candidate`, `run`, `batch`, `compare`) popisuje [WORKFLOW.cs.md](WORKFLOW.cs.md).
