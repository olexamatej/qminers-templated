# Archiv modelů Round 1

Sem byly z pracovního adresáře přesunuty modely mimo aktivní výběr. Soubory jsou byte-identické s původními verzemi. [Manifest](manifest.json) zaznamenává původní cestu, současnou cestu a SHA-256 každého souboru.

Aktivní výběr není pořadí všech historických strategií. C001 je zde zachovaný jako jednoduchá historická kontrola, ostatní soubory jako původní baseline, alternativy nebo neúspěšné pokusy. Oracle replay je diagnostika vázaná na konkrétní pásku, nikoli přenositelný kandidát.

Archivované standalone soubory lze načíst přímo, například:

```bash
uv run exchange-simulator --strategy strategies/archive/round1/market_maker.py \
  --backtest <povolené CSV> --log-dir logs/<novy-run> --no-logs
```

Staré immutable requesty, source snapshoty a původní organizátorské materiály se nepřepisují. Jejich původní cesty lze dohledat v tagu `round1-before-cleanup-20261107`:

```bash
git show round1-before-cleanup-20261107:strategies/market_maker.py
```

Pro úplnou reprodukci starších pomocných skriptů s původními cestami použij samostatný checkout tohoto tagu. Neměň kvůli tomu aktuální pracovní strom. Tag obsahuje verzované soubory; neobsahuje ignorovaná data, logy ani lokální necommitnuté změny.

Výzkumné reporty a výsledky zůstávají v [historickém katalogu](../../../experiments/README.md). Shrnutí pro nové pokusy je v [key findings](../../../experiments/KEY_FINDINGS.cs.md).
