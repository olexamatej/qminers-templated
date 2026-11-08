# Vyber další pokus z výsledků

Použij `focus` pro výběr práce a `idea` pro založení jedné odlišné hypotézy. Oba příkazy používají existující runner records. `focus` nic nespouští ani nezapisuje. `idea` vytváří pouze drafty.

## Najdi společnou baseline

```bash
uv run python experiment.py focus
```

Příkaz ukáže oddělené skupiny srovnatelných train běhů a jejich nejlepší vývojové skóre. Výsledky z různých řádků nejsou jeden žebříček. Pro konkrétní kolo přidej `--dataset <přesný-hash>`.

Vyber přesný run baseline a zobraz jeho okolí:

```bash
uv run python experiment.py focus --baseline <run-id>
```

Výstup rozdělí varianty na:

- `advance`: splnily vývojový screening. Další krok je kontrolní ablace nebo předem povolené potvrzení.
- `inspect`: zisk dosáhl minima, ale nesplnil rozložení přes foldy nebo risk budget. Patří sem také rozdílné výsledky stejných vstupů.
- `stop`: žádné zlepšení nebo příliš malý přírůstek. Nerozšiřuj stejný grid bez nového mechanismu.
- `repeat`: stejný měřený zdroj, parametry, seed a fit se stejnými výsledky. Není to nový nápad.

Výchozí screening požaduje přírůstek alespoň 2 % z absolutní hodnoty baseline PnL, kladnou deltu alespoň v 60 % foldů a nejvýše baseline penalty a sampled drawdown. Při nulové baseline požaduje kladný absolutní přírůstek. Je to nastavitelný filtr práce, nikoli test významnosti nebo pravidlo soutěžní promotion.

Kritéria zvol před měřením. Pro jiný předem dohodnutý budget použij například:

```bash
uv run python experiment.py focus --baseline <run-id> \
  --min-gain-pct 3 --min-gain 1000 --min-wins 3 \
  --max-penalty 250 --max-drawdown 3500
```

`--runs <id> <id>` omezí čtení na konkrétní dávku. `--limit` omezí pouze textovou tabulku. `--json` obsahuje všechny řádky, párové delty, podíl největšího ziskového foldu, návrhy dalších otázek a důvody vyloučení.

Neúplné, poškozené a nesrovnatelné train běhy zůstanou viditelné jako vyloučené. Validation, check a final/test outcomes se neotevírají. Samotné HTTP client receipts bez původního worker requestu se neřadí mezi ověřeně srovnatelné běhy. Použij jejich původní archiv nebo nejdřív zajisti jeho export. Součet foldů se nikdy nevydává za full-tape PnL. `fixed` fit sám nedokazuje kauzální původ naučených vah.

## Založ jeden mechanismus a kontrolu

```bash
uv run python experiment.py idea r3-<UTC>-<mechanismus> \
  --baseline <run-id> \
  --claim 'Pokud změním X, zlepší se Y proti baseline.' \
  --mechanism 'X využívá tuto dostupnou informaci tímto způsobem.' \
  --control 'Vypnutí pouze X musí přesně reprodukovat baseline.' \
  --min-gain-pct 2 --min-wins 3
```

Příkaz převezme přesný frozen source baseline, ověří jeho hash a zachová parametry, seed i evaluační plán. Vytvoří:

- `strategy.py` pro jednu změnu a `baseline.py`, který ponecháš nezměněný.
- `candidate.json` a `baseline.json` jako drafty pro existující registraci kandidátů.
- `hypothesis.json` s mechanismem, kritériem a vazbou na předchozí run.
- Krátký `README.md` s kontrolou, původem a příkazy zachovávajícími fit, časová okna a ostatní volby.

U staršího běhu bez `requested_spec` příkaz obnoví pouze standardní expanding plán, jehož všechna okna přesně reprodukuje. Chybějící nebo odlišný plán vyžaduje explicitní přípravu přes `new`.

Externí artefakty vyžadují explicitní přenos přes původní `new` workflow. `idea` je nepřesouvá pod jiné cesty. Existující adresář se nepřepisuje.

Zaregistruj report a katalog na main před měřením. Implementuj ve vlastním experimentálním checkoutu. Publikuj drafty pomocí existujících příkazů:

```bash
uv run python experiment.py hypothesis --file experiments/<id>/hypothesis.json
uv run python experiment.py candidate --file experiments/<id>/baseline.json
uv run python experiment.py candidate --file experiments/<id>/candidate.json
```

Dále použij společný vzdálený [runner](../runner/README.md) podle jeho podporovaného kontraktu. Lokální příkazy v draftu dokumentují požadovaný evaluační plán. HTTP upload vždy nemusí umět všechny volby lokálního CLI. Žádný z nových příkazů neposílá upload ani submission.

Pokud se změnil evaluátor, nejdřív přeměř připravenou baseline a používej nové run ID. Neuvolňuj kontrolu srovnatelnosti, aby prošlo staré skóre.

## Ukonči jednu otázku před rozšiřováním

Začni baseline, vypnutou kontrolou a malou dávkou odlišných nastavení. V případě neúspěchu zaznamenej mechanismus a výsledek, potom rodinu uzavři. `focus` nabídne otázku navázanou na aktuální důkazy: riziko, soustředění zisku do jediného období nebo chybějící kontrolu.

Pokud žádná varianta nepostoupí, hledej odlišný mechanismus pro konkrétní slabé období baseline. Nezaměňuj tuto otázku za důkaz existujícího signálu. Nejprve levně ověř dostupnost informace a její velikost po spreadu a latenci, potom implementuj obchodní použití.

Stav kampaně dál patří do jejího existujícího `runtime.json`. Výsledky patří runneru. `focus` nevytváří druhý stav ani neupravuje historická rozhodnutí. Po uzavření obnov katalog podle [market-experiment](../skills/market-experiment/SKILL.md).
