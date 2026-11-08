# Zamknutá data → hypotéza → kandidát → běh → interpretace

**Běžná práce agenta používá jeden krok `python experiment.py try <id> --variant …`** ([market-experiment](../skills/market-experiment/SKILL.md), [rychlá smyčka](ITERATION.cs.md)), který níže popsané kroky provede sám. Tento dokument je referencí nižší úrovně runneru: externí artefakty, fit recepty, rolling/purged diagnostiky, legacy replaye a final.

Volitelné [trénovací protokoly](TRAINING.cs.md) jsou nadstavbou stejného evaluátoru; `--plan-only` pouze ukáže plán a nic nespouští.

Nové experimenty používají [výchozí walk-forward](WALK_FORWARD.cs.md): `python experiment.py run --config <candidate.json>` bez `--split`. Níže uvedené explicitní `--split` příkazy zůstávají pro historické replaye a potvrzení konkrétního frozen modelu. Staré výsledky se s novým protokolem nemíchají.

[Katalog](README.md) a reporty vysvětlují výzkum. `experiment.py` k nim ukládá neměnné vstupy a výsledky. Je to jeden workflow: report odkazuje na záznamy runneru, nic ručně nekopíruj do druhého archivu. Existující ruční běhy zůstávají platné podle své doložené evidence.

**Aktuální Round 3:** [zamknuté hranice a pravidla](ROUND3_SPLITS.cs.md). Train `[0.001095,3600)`, validation `[3600,4800)`, rezervovaný test `[4800,5999.994334)` sekund. Registrace už existuje; obnov pouze cache. Dokud je test uzavřený, žádné celosouborové grafy, příznaky ani backtest Round 3. Round 1 a Round 2 jsou archivované (`data/archive/round{1,2}_ARCHIVED_DO_NOT_USE.csv.gz`) a pro nový výzkum se nepoužívají.

## Spuštění

Standardní prostředí: Python 3.13 a instalace ze zamknutých závislostí. Na tomto devboxu je nyní plné prostředí připravené včetně numpy/pandas/scipy/sklearn a exploreru:

```bash
uv sync --frozen
.venv/bin/python experiment.py doctor
.venv/bin/python experiment.py list
.venv/bin/python -m unittest discover -s tests -v
```

`doctor` nespouští backtest ani nic neinstaluje: zkontroluje Python, importy/verze požadované v pyproject a hashe lokálních kopií zamknutých dat. Chyba vrací exit code 1; volitelné `--dataset <hash>` omezí kontrolu na jednu pásku. V nové cloně/worktree nejprve proveď `uv sync --frozen` a obnov cache dat. `.venv` ani logy se nepřenášejí Gitem.

Runner zapisuje skutečně instalované verze všech distribucí. `--from` při jiném prostředí zaznamená chybu; prostředí sám neobnovuje. Původní smoke běhy z 11:33 UTC vznikly v menším prostředí s pydantic 2.14.1; jejich záznamy zůstaly beze změny. Číst a porovnávat je lze i nyní, opakovat přes `--from` pouze v původním prostředí. Nové kandidáty registruj a spouštěj v nynějším prostředí.

## Kdo a jakým modelem

`new`, `run`, `final` a `note` zaznamenají **člena týmu, model a reasoning effort** do `request.json` (mimo zmrazený bundle, takže `--from` je může mít jiné), do poznámek a do hlavičky reportu; `list` a `history` je vypíší u každého běhu. Zjištěné hodnoty příkaz vypíše na stderr (`attribution: …`).

Agent nemusí nic nastavovat. Pořadí pro každou hodnotu ([`attribution.py`](../experiment_tools/attribution.py)):

1. flagy `--member`, `--model`, `--effort`;
2. proměnné `QMINERS_MEMBER`, `QMINERS_MODEL`, `QMINERS_REASONING_EFFORT`;
3. živá session volajícího agenta: Claude Code (model a effort poslední odpovědi v transkriptu `CLAUDE_CODE_SESSION_ID`, jinak `CLAUDE_EFFORT`), Codex (model a effort posledního tahu v rollout souboru `CODEX_THREAD_ID`);
4. výchozí nastavení téhož agenta: `~/.claude/settings.json` (`model`, `effortLevel`), `~/.codex/config.toml` (`model`, `model_reasoning_effort`);
5. člen týmu nakonec z Git `user.name`.

Konfigurace agenta se čte jen uvnitř jeho session, takže ruční běh z terminálu bez flagů skončí chybou a nic nezapíše. Člověk bez AI asistenta uvede `none`, nejpohodlněji jednou v profilu shellu (`export QMINERS_MODEL=none QMINERS_REASONING_EFFORT=none`). Jiný nástroj nebo neodhalený model nastaví hodnoty flagy či proměnnými. Starší záznamy se nepřepisují.

`catalog --write` zobrazí hodnoty v přehledu i v reportech, u běhů i souhrnně. Pokusy z doby před tímto záznamem mají hodnoty zpětně odvozené z commitů, delegací kampaně a lokálních session logů v [`attribution.json`](attribution.json); `confidence: guess` označuje odhad (v přehledu „odhad“). Opravu odhadu zapiš přímo tam a spusť `catalog --write`.

## Rychlé založení a porovnání

```bash
.venv/bin/python experiment.py new r3-20261108-010000z-example \
  --dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15
```

Vznikne adresář s reportem ze šablony, kopií starter strategie, `hypothesis.json` a `candidate.json`. Jde o **editovatelné drafty**, zatím nejsou registrované a nic neběželo. Vyplň hlavně tvrzení, důvod a číselné kritérium v `hypothesis.json`; prázdné hodnoty při registraci neprojdou. Volitelné `--baseline <run-id>` připojí existující vývojovou baseline ze stejného datasetu. `new` existující adresář nepřepíše.

Spusť `python experiment.py catalog --write` a na `main` commitni report a vygenerovaný katalog. Na vlastní experimentové větvi uprav strategii, publikuj hypotézu a kandidáta příkazy níže, pak měř. CLI samo nevytváří větve ani necommituje. Katalog mění pouze výslovné `catalog --write`.

```bash
.venv/bin/python experiment.py hypothesis --file experiments/<id>/hypothesis.json
.venv/bin/python experiment.py candidate --file experiments/<id>/candidate.json
# Po změření baseline i varianty na stejném splitu:
.venv/bin/python experiment.py compare <candidate-run-id> --baseline <baseline-run-id>
.venv/bin/python experiment.py compare <run-A> <run-B> --baseline <baseline-run-id> --json
```

`compare` vypíše tabulku PnL, rozdílu proti baseline, vzorkovaného propadu, penalty, fills/objemu, pozice/q95 a runtime; `--json` přidá kontext a parametry pro agenta. Zachová zadané pořadí, sám nevybírá vítěze. Odmítne nedokončené/selhané běhy, jiný dataset nebo split, prostředí, engine/účetní runner, nastavení simulátoru či jiný rozsah měřených eventů. Nastavení rizika uvnitř strategie se mohou lišit; z tabulky a reportu musíš posoudit, zda zlepšení není jen větší expozice. Final/test se tímto příkazem neporovnává a jeho výsledky se nečtou. Výstup tabulky můžeš přímo vložit do reportu; původní outcome se nezmění.

Pro diagnostiku lokálních plných logů:

```bash
uv run --no-sync backtest-explorer --log-dir logs/experiments/<run-id>
```

Explorer přizpůsobí i metadata starších runner běhů bez přepisování. Kniha, fills, klikání a PnL sdílejí čas 0 na začátku bloku. Graf ukazuje měřenou část; starší delty zůstávají pro rekonstrukci knihy. Běžné výstupy původního simulator CLI jsou nadále podporované. Plné logy musí být dostupné lokálně.

## 1. Dataset a splity jednou

Registrace spojuje původ a zamknuté hranice v **jednom souboru** `datasets/<sha256 CSV>.json`. Hash rozbalených bajtů zabrání druhé registraci stejné pásky přebalené do jiného gzipu. Pásku nepřerovnávej; pořadí řádků se stejným časem ovlivňuje FIFO. Nástroj nezjistí překryv mezi jinak vyexportovanými soubory: původ, překryvy a předchozí přístupy ověřuje tým.

Současná registrace je [Round 3 `1021586b…`](datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json), 2 412 805 eventů. Hranice, původ, počty eventů a omezení tvrzení „unseen“ jsou v [protokolu Round 3](ROUND3_SPLITS.cs.md). Posledních 20 minut patří do rezervovaného `test`, který běžné `run` nepovolí.

**Archivovaná registrace:** [Round 2 `88ff641e…`](datasets/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.json), 2 193 064 eventů, soubor `data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz`; celá páska včetně testu už byla prozkoumaná ([protokol Round 2](ROUND2_SPLITS.cs.md)). Jen pro reprodukci historických záznamů.

**Archivovaná registrace:** [Round 1 `362e8208…`](datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), 4 411 336 eventů, soubor `data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz`; celá páska včetně testu už byla prozkoumaná ([protokol Round 1](ROUND1_SPLITS.cs.md)). Jen pro reprodukci historických záznamů.

**Historická registrace:** [`dd4e00…`](datasets/dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08.json), 2 000 000 eventů, gzip hash `adc91a0e…`. Soubor nahradil původní syntetický starter v commitu `13bf260`; zdroj/round a skutečný či generovaný původ nejsou doložené. Celý obsah již prošel výzkumem. Následující tabulka se vztahuje pouze k této staré pásce:

| Část | Absolutní sekundy CSV, `[od, do)` | Použití |
| --- | --- | --- |
| train | `[0.027441, 2874.961923)` | Vývoj a případný fit |
| validation | `[2874.961923, 4312.429164)` | Omezené porovnání kandidátů |
| check | `[4312.429164, 5749.896406)` | Kontrola vybrané varianty, **již prozkoumaná** |

Hranice přebírají [existující audit](../research/data_recheck_20261107/frozen_plan.json). Poměr není obecné doporučení; zachováváme již provedenou volbu. **Zde není unseen test.** Staré manifesty 53tisícového syntetického starteru mají jiný hash. Syntetická data používej pro účetnictví, chyby a řízené scénáře; jejich PnL neprokazuje výhodu na round datech.

Budoucí, dosud nezaregistrovaný dataset před grafy a tuningem (pro současný Round 3 tento příkaz neopakuj):

```bash
.venv/bin/python experiment.py dataset --file data/round.csv.gz \
  --splits /tmp/round-splits.json --name round-N-public \
  --provenance 'Ověřený zdroj, čas stažení, round a dosavadní přístupy týmu'
```

Vstup splitů je `{"segments":[{"name":"train","start_us":0,"end_us":1000000,"initial_exposure":"explored"}, ...]}`. Jsou právě tři navazující bloky přes celou pásku, poslední končí `last_us + 1`. Poslední je buď `check`, nebo `test` s `initial_exposure: "uninspected"`. Registrace čte schéma a časy, nekreslí ceny ani nevyhodnocuje strategii. Příznak neprozkoumání je prohlášení týmu, nikoli automatické zjištění.

Délky zvol před výsledky podle délky historie, různých období trhu, horizontu a odhadu samostatných obchodních cyklů z train. Miliony překrývajících se řádků nejsou miliony nezávislých pokusů. Krátká páska nemusí vystačit na věrohodný holdout; pak to přiznej a vyčkej dalších dat. Univerzální 60/20/20 nepoužívej.

V novém checkoutu obnovíš ignorovanou kopii dat, **bez nové registrace**:

```bash
.venv/bin/python experiment.py cache \
  --dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15 \
  --file data/round3.csv.gz
```

## 2. Hypotéza před výsledkem

Zaregistruj report v katalogu na `main`, kód strategie vyvíjej na `experiments/<id>` podle [market-experiment](../skills/market-experiment/SKILL.md). Použij experiment ID i jako ID hypotézy, ať je vazba přímá. Draft JSON piš mimo registry, například `/tmp/hypothesis.json`:

```json
{
  "id": "r1-20261107-130000z-example",
  "revision": 1,
  "claim": "Konkrétní změna zlepší předem zvolenou metriku oproti uvedené baseline.",
  "rationale": "Mechanismus, zdroj a odkaz na parent report, pokud existuje.",
  "success_criterion": "Před během doplnit číselnou metriku, risk limit a baseline."
}
```

```bash
.venv/bin/python experiment.py hypothesis --file /tmp/hypothesis.json
```

Toto je tvar, nikoli dostatečná výzkumná hypotéza. Při změně vysvětlení přidej revizi 2 s `parent: "<id>-r1"`, `change_reason` a `based_on_runs: ["<run-id>"]`. Podstatně jiná hypotéza má nový experiment ID s odkazem na předchozí report. Původní tvrzení nepřepisuj podle výsledku.

## 3. Konkrétní kandidát a průchod splity

Draft `/tmp/candidate.json`:

```json
{
  "candidate": "r1-example-C001",
  "hypothesis_revision": "r1-20261107-130000z-example-r1",
  "dataset": "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940",
  "strategy": "experiments/r1-20261107-130000z-example/strategy.py",
  "params": {},
  "seed": 0,
  "artifacts": []
}
```

`params` jsou explicitní argumenty konstruktoru s defaults; neznámý parametr je chyba. Kód, parametry či modelový artefakt se změnil → nové candidate ID. Runner zachytí engine, runner, strategii, pyproject/lockfile a soubory v `artifacts`; další lokální importy musíš uvést také. Model/scaler musí strategie umět načíst; nástroj je sám neučí ani automaticky nenačítá. Soutěžní soubor musí dál fungovat samostatně bez povinných argumentů.

```bash
.venv/bin/python experiment.py candidate --file /tmp/candidate.json
.venv/bin/python experiment.py run --config experiments/configs/r1-example-C001.json --split train --legacy-replay
# Z výstupu vezmi nové run ID:
.venv/bin/python experiment.py run --from <train-run-id> --split validation
.venv/bin/python experiment.py note --run <run-id> --conclusion inconclusive \
  --text 'Co ukázal výsledek, omezení a proč následuje další pokus.'
.venv/bin/python experiment.py history r1-20261107-130000z-example
```

`--from` používá uložený kód a parametry, nikoli aktuální pracovní soubory. Přenáší definici pokusu; účet ani stav strategie nepřenáší. Každé opakování má nové run ID. Změna pracovních zdrojů od registrace kandidáta je při novém `--config` odmítnuta jako zaznamenané selhání.

Před tuningem stanov hlavní metriku, velikost pozic a limit propadu. Pro Round 1 platil [týmový plán](../research/next_round_campaign_20261107/PLAN.cs.md): **nejvýše 12 unikátních konfigurací celkem na validation**; pro Round 2 a Round 3 drž stejný strop, dokud tým neurčí jiný, nikoli limit vynucovaný CLI nebo statistická záruka. Každá ruční změna pravidla je pokus i bez ML tréninku. Uchovej všechny výsledky včetně chyb; reportuj baseline na stejném splitu, risku a účetním režimu. Vybraný zmrazený kandidát projde zvláštním `final` popsaným níže. `run --split check` patří pouze ke staré historické registraci, která takový blok má.

Nový vývoj i baseline vždy měř přes expanding walk-forward na aktuálním Round 3 train. Výše uvedený single-window příklad je pouze historická reprodukce; `--legacy-replay` není alternativa pro nový výzkum. Před samostatnou validation zmraz konkrétní model — walk-forward batch nelze přímo použít jako `--from`.

## Účet a čas

Náhodné řádky míchají minulost s budoucností a rozbijí rekonstrukci knihy. Zde jsou časové bloky. Před jejich začátkem engine přehraje starší market historii pro správnou knihu a FIFO, bez callbacků strategie a obchodování. Strategie i účet začínají znovu: cash 0, inventory 0, žádné vlastní objednávky. Příznaky se zahřívají až uvnitř měřeného úseku; čekání se počítá do výsledku.

Za koncem bloku se nepoužijí další market eventy. Zachovává se původní EOF doběh čekajících vlastních příkazů a ocenění zbylé pozice proti dostupné knize. Proto ukládáme poslední market čas i skutečný konec doběhu, který může být pozdější než hranice. Pokud poslední event i doběh skončí před hranicí, čas se uměle neprodlužuje až do ní; PnL a penalizace odpovídají uloženému skutečnému konci. Ztráta ani penalizace nezmizí resetem. Součet resetovaných bloků není výsledek souvislého provozu. Přenos inventory/cash/pending orders a interního stavu by vyžadoval jiný explicitní protokol a společné účtování, v této verzi není.

Pro ML patří scaler, výběr příznaků i fit modelu **jen na train**. Např. label „cena za 5 s“ u příkladu z času 99 s nesmí do train končícího v 100 s: potřebuje budoucnost do 104 s. Vyřaď každý příklad, jehož skutečný konec labelu dosáhne dalšího bloku; u proměnlivých horizontů kontroluj skutečný konec každého labelu. Runner labely nezná a purge za tebe neprovede.

Walk-forward lze předem naplánovat **uvnitř train**: fit na starším prefixu → skóre na následujícím bloku → posunout čas vpřed, znovu fit pouze na tehdejší minulosti. Předchozí bloky mohou později vstoupit do fitu. Počet kroků a horizonty zapiš před výsledky, na každé hranici purge; validation a test tím nevyčerpej. Centrální evaluátor nyní podporuje expanding, rolling a purged K-fold; volby a omezení fit adaptérů jsou v [návodu k trénování](TRAINING.cs.md). Výchozí walk-forward je dostupný bez `--split`; historická train/check reprodukce vyžaduje explicitní `--split` a `--legacy-replay`.

## Final a soutěžní skóre

Na dosud neprozkoumaných datech: vývoj train → omezený výběr validation → zmrazení jednoho kandidáta → zvláštní `experiment.py final --from <validation-run-id>`. Běžné `run` test nepovolí. První otevření atomicky zamkne dataset na přesný balík kandidáta a prostředí; souběžný/jiný kandidát neprojde. Technické selhání lze opakovat přes `--retry <failed-final-id>` se stejným balíkem, jednou pro každý skutečně autorizovaný selhaný pokus. Úspěšný test se k výběru znovu nepoužívá. Změna po přečtení testu potřebuje nová neprozkoumaná data.

Ochrana je lokální pravidlo našich příkazů, nikoli ochrana proti ručnímu čtení/mazání nebo jinému checkoutu bez sdílených záznamů. Final otevírá jeden určený člen týmu na společně aktualizované historii; nezávislé clony nejsou globální zámek.

Public soutěžní evaluace znovu měří známá public data a sandbox; není nezávislý test výhody. Soutěž rozhodují private data po uzávěrce. Lokální final je metodické označení úseku, neposílá submission. Limit 10 soutěžních uploadů na kolo platí odděleně.

## Co zůstává dohledatelné

- `datasets/`: neměnný původ, hash a jediné splity; `hypotheses/<id>/rN.json`: původní tvrzení a důvod revize; `configs/`: konkrétní kandidáti a hashe zdrojů.
- `runs/<id>/request.json`: vstupy, parent, prostředí, Git HEAD a skutečný worker command; `source/`: skutečný kód; `result.json`, `metadata.json`, `outcome.json`: malý důkaz nebo chyba; `notes/`: nové interpretace. Běžný runner sem automaticky ukládá také `pnl.csv` a `fills.csv`; celé `runs/<id>/` patří do commitu. Walk-forward ukládá oddělené účty do `folds/<n>/pnl.csv` a nové běhy zaznamenávají SHA-256 každé křivky ve výsledku foldu. Dashboard je čte bez lokálních logů a zobrazuje po foldech; starší řady bez dobového hashe takto označí.
- `logs/experiments/<id>/`: plné eventy, obchody, fills s cash/inventory, sekundová PnL řada a stdout/stderr; ignorované Gitem. `data/snapshots/<hash>.csv`: ignorovaná kopie dat ověřovaná před i po běhu.

`list` ukáže i chyby a pokusy bez outcome jako nedokončené. Timeout je nejvýše 900 s; neúplný běh se nepřepisuje, založíš nový. U selhání uchováváme také posledních 8 KiB stderr ve verzovaném outcome. Výsledky a hypotézy se příkazy nepřepisují, katalog/report se průběžně aktualizuje s historií v Gitu. Runner nic automaticky necommituje; zachovej 30min cadence a merge `--no-ff`.

`drawdown_sampled` je propad ze sekundových vzorků, nemusí zachytit propad mezi nimi. `closed_position_cycles` počítá návraty/přechody pozice přes nulu, ne statisticky nezávislé obchody. `fills` enginu jsou unikátní vyplněná order ID, `own_fill_events` jednotlivé matche. Seedy a zaznamenané verze pomáhají opakování, nejsou zárukou determinismu libovolné strategie ani binární reprodukce závislostí.

## Aktuální přehled bez ručního opisování

```bash
python experiment.py catalog --write
python experiment.py catalog --check
```

První příkaz obnoví označené části katalogu a reportů. Druhý nic nezapisuje a vrátí chybu, pokud se uložený přehled liší od zdrojových záznamů. Stejná kontrola běží v CI při pushi a pull requestu.

Stav fází patří do existujícího `research/<campaign>/runtime.json`, výsledky do neměnných záznamů runneru. Report se objeví v přehledu automaticky podle `experiments/<id>/README.md`. Katalog nevytváří další registr ani nevybírá nejlepší pokus. Zachová neúspěšné i nedokončené běhy a nečte výsledky testovací rezervy. Pokud k dokončené fázi chybí převzatý soubor s důkazem, ukáže „Čeká na převzetí důkazu“.

Po založení reportu, změně stavu kampaně nebo převzetí běhu spusť `catalog --write` před commitem. Označené části neupravuj ručně. Do textu reportu patří hypotéza, mechanismus, interpretace výsledků a rozhodnutí, nikoli další živá kopie stavu. Staré závěry zachovej jako historii s odkazem na příslušné důkazy.
