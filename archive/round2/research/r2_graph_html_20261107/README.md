# R2 hypothesis graph · offline dashboard

Jeden HTML soubor zobrazuje graf hypotéz, rozhodovací tabulku osmi aktuálních R2-refit běhů, omezení interpretace a oddělenou historii s fixed R1 vahami.

## Soubory

- `graph.html` — samostatné HTML; CSS, JavaScript i SVG jsou vložené, bez CDN a bez síťového načítání.
- `build_graph_html.py` — generátor z read-only zdrojového checkoutu.

## Obnovení po nových výsledcích

Ve výchozím nastavení skript čte zdroje z checkoutu `research-r2-information-first`. Spusť jej interpreterem z L:

```bash
/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/.venv/bin/python \
  research/r2_graph_html_20261107/build_graph_html.py
```

Jiný zdrojový checkout lze zadat přes `--source-root`; výstup přes `--output`:

```bash
L=/absolute/path/to/research-r2-information-first
"$L/.venv/bin/python" research/r2_graph_html_20261107/build_graph_html.py \
  --source-root "$L" \
  --output research/r2_graph_html_20261107/graph.html
```

Generátor načte `graph.json`, experimentální `README.md` a `experiments/runs/<id>/folds/<k>/outcome.json`. Aktuální HB5, TSL0 a TSL0+VOL21 odkazy bere z `graph.json`. RAND20 a side-only varianty vybírá z výsledkové části README po scope změně v 20:25 UTC. VOL18 a VOL36.5 mají své refit běhy zapsané v řádku citlivosti prahu před touto změnou; skript z dvojice fixed/refit záměrně vybere pouze `refit`. Před sestavením ověří, že každý aktuální běh má pět dokončených foldů a že součty HB5, TSL0 a TSL0+VOL21 souhlasí s benchmarkem v grafu.

Nové varianty přidávej do `CURRENT_ORDER`, `get_current_run_refs` a `DECISION_NOTES` v generátoru, pokud se nedrží některého z již rozpoznávaných řádků reportu. Tím zůstávají popisky a rozhodovací výklad výslovné; PnL a foldy se vždy načítají z run záznamů. Historické fixed-R1 řádky jsou samostatně uvedené v `HISTORY_RUNS` a nikdy se nepřimíchávají do aktuální tabulky.

## Interakce

- Kliknutí na uzel otevře jeho pozorování, evidenční cesty a další krok.
- Tvar značky odpovídá druhu uzlu; barva odpovídá sjednocenému statusu. Nejednoznačné zdrojové stavy (`mixed`, `refined` a volný text bez jednoznačného statusu) se zobrazují jako `inconclusive`, respektive `done` u `refined`.
- Hledání a tlačítka filtrují uzly grafu. Přepínač mění světlé/tmavé téma.
- Historie fixed R1 vah je v samostatné rozbalovací sekci.

## Ověření vytvoření

Při vytvoření byl generátor spuštěn interpreterem L. Běh ověřil 8 aktuálních runů, 29 uzlů a 6 historických fixed-R1 runů; výsledná čísla jsou sestavena z pěti foldových `outcome.json` souborů každého běhu. Attribution: **Dominik Huml / gpt-6-luna / xhigh**.


## Aktualizace po auditu (gpt-6.1-sol / high)

Aktuální generátor ověřil 13 R2 refit expanding runů, 30 uzlů a 6 historických fixed-R1 runů. Opraven stav TSL0+CAL0 na nesplněné refit kritérium, doplněna revize 14 a omezení K1 podle auditu F (koncentrace zisku a PK prefix použitý při výběru). Změny jsou pouze v evidenci a výkladu, obchodní politika se nemění.

Sestavení bylo deterministické. Výsledný HTML payload byl zkontrolován na opravené stavy R1/K1/V14 a absenci capability URL. Kontrola katalogu prošla bez zastaralých výstupů; 12 testů `test_experiment_catalog.py` prošlo.

Publikace po opravách: [graf](https://r2-research-audited.infra.dev.lab), [správa a životnost](https://dev.lab/p/6d99b169d92690c0dad515ac913755aa). Devshare ověřil HTTP 200 a `edge_ok: true`; výchozí expirace **2026-11-14 21:13:41 UTC**. Předchozí statická publikace zachovává předchozí verzi; toto je samostatná aktualizovaná verze.


## Konečná aktualizace s placebem E

Graf má 31 uzlů. K1 je nyní `inconclusive`: rozhodující placebo je `MATCHING_INVALID`, protože redukční objem byl +13.07 % nad cílem. MAX_IMPROVE má PASS vůči deseti seedům při matching pouze přes součet pěti foldů; NOFLIP má neplatný matching. A1 není dokončeno (100/150 kalibračních foldů, testovací seedy neběžely). Nové buckety remote API neposkytuje a jejich obcházení nebylo zavedeno.

Aktuální publikace: [graf s finálním placebem](https://r2-k1-placebo-evidence.infra.dev.lab), [správa a životnost](https://dev.lab/p/7a156e55a490b906e9d632aad4bb0bb6). Ověřeno HTTP 200, `edge_ok: true`; výchozí expirace **2026-11-14 21:20:13 UTC**. Předchozí odkazy jsou historické statické verze.
