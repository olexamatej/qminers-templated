# Úklid po Round 1

Pracovní adresář `strategies/` obsahuje pět aktivních modelů a template. G, V a queue-mm mají vlastní kanonické standalone soubory vedle HB1 a HB5. Jejich obsah a SHA-256 odpovídají již změřeným zdrojům. Výběr určuje [active.json](../strategies/active.json); katalog odmítne další nezařazený model přímo v tomto adresáři.

Jedenáct starších modelů je fyzicky přesunutých do [archivu](../strategies/archive/round1/README.md). [Manifest](../strategies/archive/round1/manifest.json) uchovává staré i nové cesty a hashe. Obsah každého souboru byl porovnán s tagem `round1-before-cleanup-20261107`. Historické reporty, původní materiály, candidate records a captured source snapshoty se nepřepisují; živé odkazy a testy používají nové cesty.

Nejdůležitější závěry jsou v [key findings](../experiments/KEY_FINDINGS.cs.md). Plné experimentální reporty a výsledky zůstávají dostupné. Defaultní hledání pomocí `rg` vynechává jejich duplicitní source snapshoty a archivované kopie; přímé otevření souboru funguje dál. Pro cílené prohledání archivu použij například:

```bash
rg --no-ignore 'ENTRY_U' strategies/archive/round1
rg --no-ignore --files experiments/runs/<run-id>/source
```

## Odstraněné lokální výstupy

Z pěti dokončených walk-forward batchů bylo odstraněno 116 generovaných souborů, celkem 3 260 871 094 bajtů, přibližně 3,04 GiB. Šlo o compiler outputs, nezachycené odvozené native extensions a čtyři trénovací array cache. Druhé spuštění už nevybralo nic.

Zůstaly původní CSV/gzip data, plné obchodní logy, všech 25 výsledků a křivek, 20 fit receipts, zachycené vstupy a native binárky uvedené v původních source manifestech. Pracovní native backend zůstal aktivní. Velká část starých logů proto záměrně zůstává; nejsou to automaticky postradatelné cache.

Úklid je opakovatelný a standardně jen vypisuje plán:

```bash
uv run python tools/clean_generated_research.py
uv run python tools/clean_generated_research.py --apply
```

Nástroj vybírá pouze ignorované výstupy dokončených běhů, kontroluje zachycený rebuild/fit kód a existenci fit receipts. Odmítá verzované soubory, zachycené vstupy, symlinky, nedokončené běhy a cache s neznámým obsahem. Nečte výsledky rezervovaného testu. Změněné nebo chybějící zdroje znamenají ponechání výstupů.

Compiler výstupy znovu vytvoří zachycený `build_native.py`. Trénovací arrays se znovu vytvoří při novém walk-forward běhu ze zachycené metody a identických registrovaných dat. Pro nový běh zaregistruj nový candidate/run ID; nepřepisuj původní evidence ani batch adresáře. Vymazání cache nemění uložené váhy a výsledky.

Tag chrání pouze verzované soubory. Lokální logy, cache a necommitnuté změny v něm nejsou. Úklid nezměnil dvě původní lokální úpravy `AGENTS.md` a odstranění CI workflow.
