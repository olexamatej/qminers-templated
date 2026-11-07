# Příští CSV: plán 32 experimentů napojený na týmový tracker

Stav: **plán, nic z tohoto backlogu nebylo spuštěno**. Nový soubor, kolo a jeho časové hranice nejsou známé. [Čitelný seznam úloh](BACKLOG.cs.md) a [strojový backlog](backlog.json) obsahují 32 otázek, priority, závislosti, potřebnou evidenci a stav podpory v trackeru. Prázdné identifikátory nejsou registrace.

**Paralelní provedení:** [fázový DAG a provozní postup](parallel/README.cs.md), [interaktivní graf](parallel/graph.html). Pro dispatch používat konkrétní fázové závislosti v `parallel/dag.json`; původní backlog zachovává výzkumné návaznosti a není sám o sobě spouštěcí frontou.

Navazuje na [audit náhradního souboru](../data_recheck_20261107/REPORT.cs.md), [eval protokol](../evaluation_protocol_20261107/PROTOCOL.cs.md), [týmový workflow](../../experiments/WORKFLOW.cs.md) a [market-experiment](../../skills/market-experiment/SKILL.md). Tracker byl čten ve vlákně [Qminers: časové splity a unseen evaluace](t3-thread://v1/mcp:1586d907-a569-4f68-8bf2-143036ed720b); rozhraní ověřeno proti zdrojům na `6f16c12`. Novější dokončovaný smoke experiment je důkaz integračního průchodu, nikoli tržní výhody.

## Co přesně zapadá do trackeru

| Naše věc | Existující záznam / krok | Kdy vzniká |
| --- | --- | --- |
| Nové CSV a jediné časové dělení | `experiment.py dataset`, `experiments/datasets/<CSV SHA>.json` | Před grafy, analýzou a laděním |
| Samostatná obchodní hypotéza | Report v katalogu, vlastní `experiments/<id>` větev, `hypothesis` | Před měřením; konkrétní round a UTC ID až při aktivaci |
| Nastavení nebo změna kódu | `candidate`, `experiments/configs/<candidate>.json` | Po zachycení přesného kódu/parametrů; nová změna = nový kandidát |
| Skutečný běh | `run --config … --split train`, potom `run --from … --split validation` | Vždy nové run ID; další split používá uložený kód |
| Vysvětlení výsledku | `note`, report s odkazy do společného `experiments/runs/` | Po výsledku; původní tvrzení se nepřepisuje |
| Závěrečná rezerva | `final --from <validation-run-id>` | Jednou pro předem vybraného a zmrazeného kandidáta |

32 položek neznamená 32 náhodně laděných strategií. D01–D08 jsou datové a systémové kontroly, S09–S16 analýzy signálů, T17–T24 obchodní varianty a R25–R32 testy vysvětlení/odolnosti. Parametry jedné hypotézy mohou sdílet report s různými kandidáty a běhy. Podstatně jiná hypotéza dostane vlastní report a větev. Nedělat 32 větví předem bez konkrétních dat.

Katalog/report/hypotéza/kandidát/běh mají různé úlohy. Backlog je plán práce, **není druhý archiv výsledků**. Do něj se později doplní pouze ID a odkazy; originální request/source/outcome zůstane ve společném trackeru. Reporty obchodních experimentů registrovat podle skillu před jejich spuštěním; tento dokument registrace nenahrazuje.

## Co zatím tracker neumí a jak s tím počítat

- **D01 částečně podporuje:** registrace čte schéma/čas, vytvoří kanonický CSV hash a zamkne tři navazující segmenty. Není to plný audit eventů ani automatické odhalení překryvu dvou různých exportů.
- **D02–D07 a S09–S16 jsou externí analýza.** Dnešní CLI přijímá strategie, ne obecné analytické úlohy. Analýzu a její malé výstupy uchovat v příslušném reportu s hashi vstupů/kódu a intervalem; nevyrábět falešné `run`/PnL záznamy. Obecný analytický worker je případný další úkol, nikoli podmínka zahájení výzkumu.
- **T17–T24, R26–R28, R31–R32 lze měřit přes strategy runner**, jakmile jsou jejich strategie skutečně implementované. Podpora replaye není hotová implementace těchto strategií. `params` jdou do konstruktoru strategie, ne do konfigurace enginu.
- **R25 vyžaduje rozšíření:** dnešní worker má napevno 5 ms a public depth 20. Neexistuje `--latency` pro `experiment.py run`. Změny nastavení simulátoru musí být explicitní součástí zachyceného balíku, ověřené a použité i pro baseline; nepropašovat je do parametrů strategie.
- **R29/R30 jsou odvozené výpočty z uloženého replaye**, ne nové obchodní běhy. Dnešní runner ukládá fill ledger a PnL do ignorovaných logů. Malou křivku/ledger nebo potřebný výřez a hash uložit jako podpůrnou evidenci do reportu, pokud na něm stojí závěr. Samotný hash bez souboru reprodukci nenahradí.
- Fit modelu, scaleru, label purge, walk-forward a rozpočet pokusů jsou odpovědnost experimentu. Runner je automaticky nedělá. Modelové soubory uvést v `artifacts`; finální soutěžní strategie musí dál být samostatný soubor.

## Co připravit hned, než přijde CSV

1. **Správce objednávek a základ T18:** implementace v samostatném experimentu, řízené scénáře D08, porovnání s no-trade. Na již prozkoumaném souboru `dd4e00…` lze ověřovat správnost, sběr fillů a integraci, bez tvrzení o unseen přínosu. Existující dataset znovu neregistrovat ani nedělit.
2. **Analytický vstup s povinným intervalem:** příprava D02–D07/S09/S11 tak, aby uměly explicitní začátek/konec z manifestu, rekonstruovaly prefix a nečetly ekonomické výsledky rezervy. Ověřit, že změna budoucího suffixu nemění minulý výstup. Dnešní celosouborový audit k tomu není automaticky bezpečný.
3. **Malé odvozené metriky:** vlastní fill markouty, čas s kotací, cancel churn, expozice a blokové příspěvky PnL; připojit je ke skutečnému run ID. Doplnit pro ně uchování potřebných souborů, protože velké logy nejsou v Gitu.

To jsou přípravné práce. D01 nového souboru zůstává nevyplněný; existující páska má vlastní registraci a nové kandidáty pro ni nelze později vydávat za kandidáty jiného datasetu. Při dropu se založí nové skutečné ID/kolo a znovu změří baseline.

## Příjem nového souboru: první brána

1. Ověřit Git root/branch/HEAD a cizí změny, nechat autorovi trackeru jeho checkout. Použít nakonfigurovanou Git identitu. Po celou dobu checkpoint commit nejpozději po 30 minutách; žádný squash/rebase/force-push.
2. Zapsat původ, čas stažení, round/instrument/epizodu, komprimovaný i rozbalený hash, počet a rozsah časů a dosavadní přístupy týmu. Název `sample` ani nové round číslo neprokazují nezávislá data.
3. Zvolit skutečné hranice train → validation → test/check podle délky a potřebného počtu cyklů. Před registrací lze zpracovat train prefix pro hrubý odhad četnosti; délky rezervy se nesmí vybírat podle jejího budoucího PnL. Po registraci už hranice neměnit. Jsou právě tři segmenty přes celý soubor, poslední konec `last_us + 1`; knihy rekonstruovat z prefixu.
4. Výzkumné skripty musí ekonomická data omezit na train. Původní audit/recheck zpracovává celý soubor; **na novém souboru jej nelze bez úpravy pustit před zamčením rezervy**. Žádné celosouborové grafy, kvantily cen, markouty ani globální normalizace. Přístup odděluje tým, ne pouze filtr strategie.
5. Použít `test` pouze při doložitelně neprozkoumané rezervě, jinak `check`. Současný soubor `dd4e00…` je celý prozkoumaný a nemá unseen část. Je vhodný pro vývoj systému před příchodem dalšího CSV.

Při nejistém původu pokračovat s explicitním označením unknown; netvrdit round/playground/reálný původ. Málo samostatných cyklů znamená slabou evidenci, i když jsou miliony eventů. Shortlist lze zkoumat i bez věrohodného unseen úseku, ale závěr musí být vývojový.

## Pořadí a rozhodovací brány

| Etapa | Úlohy | Hotovo znamená | Co potom |
| --- | --- | --- | --- |
| A: správnost | D01, D02, D03, D05, D08, T17 | Identita a dělení zapsané; účet/matching konzistentní; no-trade nula; skutečná latence známá | Teprve potom věřit obchodnímu PnL |
| B: základ trhu | D04, D06, D07, T18 a diagnostika jeho fillů | Víme, zda základní maker vydělává, kdy dostává fills a co se děje po nich | Vybrat problém, který mají filtry řešit |
| C: informace | S09, S11 jako první; S10/S12–S16 podle času | Velikost i nejistota signálu na train časových blocích, bez budoucích dat | Slabý signál použít nejvýše jako hypotézu pro maker filtr |
| D: obchodní srovnání | T19–T24 podle výsledků vývoje | Každá změna má baseline, neměnný kandidát a správnou exekuci | Omezený shortlist do validation |
| E: vysvětlení a odolnost | R30/R31 nejdřív, potom R26/R28/R32/R29; R25/R27 podle času | Víme, zda pomáhá signál, menší aktivita, inventář nebo konkrétní období | Zmrazit jednoho kandidáta nebo přiznat neúspěch |
| F: závěr | explicitní `final`, report a `--no-ff` uzavření větví | Jednorázový výsledek i případná ztráta uchované | Test nepoužít k výběru jiného vítěze |

Neodvozovat pořadí z předpokladu, že maker určitě vyhraje. Na složitějším novém trhu mohou být relevantní i T23/T24, nebo žádná obchodní varianta. Ztrátový výsledek se archivuje včetně důvodu a použitelných mechanismů.

## Rozpočet variant a volba vítěze

- Číslo 32 není cíl maximalizovat počet běhů. Počet hypotéz, kandidátů a běhů se počítá odděleně. Stejný kandidát na dalším splitu je nový běh, nikoli nová konfigurace.
- Na validation nejvýše **12 unikátních konfigurací celkem**: až osm T17–T24 včetně baseline, čtyři sloty pro předem odůvodněné kontroly/změny. Pokud se nejdřív použijí rezervní sloty na R31 se třemi seedy, zbývá jeden. Ruční úprava po výsledku, změna prahu nebo risku se počítá také. Opakování deterministického běhu nepřidává nezávislou evidenci.
- Široké rozpracování a zátěžové varianty nejdřív pouze na train, s časovými podbloky a celým logem pokusů. S09–S16 na třech horizontech jsou vícenásobné hledání; neprezentovat jejich jednotlivý interval jako očištěný důkaz edge. Dosáhnutí rozpočtu znamená přestat ladit podle validation, ne přejmenovat další běh.
- Před otevřením validation zmrazit všechny její kandidáty, numerický drawdown budget `D_max`, limit pozice a pravidlo výběru. Pracovní postup: začít s 1 lotem a strategy cap 2 loty, včetně nejhoršího možného fillu živých i pending orders; risk varianty mají cap výslovně jiný. Z train určit `D_max` podle týmové tolerance a výsledek zapsat, ne měnit po propadu validation. Tyto malé pracovní velikosti nejsou optimum ani soutěžní požadavek.
- Vyřadit kandidáty s porušením správnosti, penalizací nebo překročením deklarovaného risk budgetu. Ze zbytku vybrat nejvyšší engine PnL na stejném validačním intervalu, včetně koncového ocenění. Reportovat deltu proti předem zvolené baseline, proti no-trade, nejhorší časový blok, expozici a nejistotu. Při shodě preferovat jednodušší strategii, potom menší propad. Zisk vůči ztrátové baseline není sám o sobě zisk vůči neobchodování.
- Pokud filtr jen sníží počet fillů, nestačí jeho vyšší PnL k tvrzení, že predikce přidává hodnotu. R31 pomáhá tento mechanismus odlišit. Pokud je výsledek řízen jediným krátkým obdobím nebo má málo cyklů, označit ho za neprůkazný.
- Test otevřít pro **jednoho předem vybraného kandidáta**. Dnešní final lock váže dataset na jeden přesný balík a neumožňuje po něm pustit jinou baseline; další baseline na testu tento plán nevyžaduje. Po výsledku nepřepínat na jinou strategii. V případě neúspěchu přiznat nepotvrzený přínos; další úprava potřebuje novou neprozkoumanou rezervu.

## Společné definice měření

Signály: horizonty 100 ms / 1 s / 5 s, target `mid(t+h)-mid(t)` s posledním dostupným stavem, žádný budoucí backfill. Feature timestamp nejvýše čas rozhodnutí. Label na hranici vyřadit podle skutečného posledního zdroje cíle. Příznaky ani model se neučí na validation/test. Imbalance agregovat podle cen, market a vlastní orders odlišit. Sampled OFI není plný event OFI.

Obchodní běhy: stejný dataset/hash, interval, engine, prostředí a risk, pokud právě risk není předmětem experimentu. Default skutečného enginu: 5 ms, žádné explicitní fees, public depth 20 ticků, FIFO; crossing/markout zůstávají nákladem. Strategie může mít mnohem přísnější cap než engine ±100 bez penalizace. Sledovat pozici z privátních fillů přesně jednou; cancel začne účinkovat až po potvrzení, pending příkazy rezervují kapacitu.

Dnešní account mode je `flat-cold-start-market-history-eof-drain-v1`: před segmentem se přehraje market kniha, **callbacky strategie se nevolají**. Účet a strategie začínají čisté; vlastní feature warm-up probíhá až uvnitř měřeného segmentu a jeho čekání patří do výsledku. Na konci se aktivují pending příkazy podle EOF konvence; vykázat `last_market_event_us` i `actual_end_us`. Terminální markout je ocenění proti market hloubce, nikoli skutečný uzavírací fill. Součet samostatných flat segmentů není jeden souvislý obchodní běh.

Povinné metriky: PnL/cash/inventory/penalty, delta baseline, objem, `own_fill_events`, `closed_position_cycles`, čas/velikost expozice, terminal markout, runtime a chyby. `fills` enginu jsou unikátní vyplněná order ID; cykly nejsou automaticky nezávislé obchody. `drawdown_sampled` je ze sekundových vzorků, může minout intrasekundový propad; jemnější risk metriky/markouty vyžadují vlastní výpočet z uchovaných logů. `pnl_se` není test významnosti.

## Praktická aktivace jedné hypotézy

Příklad T21 je schéma postupu, **ne hotová strategie ani registrovaný kandidát**. Nejprve doplnit skutečné ID, zdroj, timestampy, baseline, threshold z train a numerický risk budget. Drafty psát mimo registry. `params` musí přesně odpovídat konstruktoru implementované strategie; parametry nastavení enginu se sem nevkládají.

```bash
# Z rootu experimentálního worktree se správným prostředím Python 3.13.
# Dataset už registrován a jeho ignorovaná snapshot kopie dostupná.
# <...> jsou povinné náhrady za skutečná ID/cesty.
uv run python experiment.py hypothesis --file /tmp/<hypothesis-draft>.json
uv run python experiment.py candidate --file /tmp/<candidate-draft>.json
uv run python experiment.py run --config experiments/configs/<candidate>.json --split train
# Po schválení přidělení validačního slotu; stejné zmrazené vstupy:
uv run python experiment.py run --from <train-run-id> --split validation
uv run python experiment.py note --run <validation-run-id> --conclusion inconclusive \
  --text 'Skutečný výsledek, baseline run ID, omezení a důvod dalšího postupu.'
uv run python experiment.py history <hypothesis-id>
# Jen pro jednoho vybraného kandidáta, až po zmrazení a s neprozkoumaným testem:
uv run python experiment.py final --from <selected-validation-run-id>
```

Baseline se měří vlastním kandidátem na stejných podmínkách. Všechny experimentální větve i neúspěchy se vracejí do katalogu na main přes `--no-ff`; strategie se povyšuje jen s doloženým přínosem v odpovídajícím rozsahu dat. Nic z tohoto postupu nepovoluje soutěžní submission ani externí sdílení. Žádní další agenti nebyli spuštěni.

## Ověření tohoto plánu

Podle feature-verification je tato změna dokumentační: přiměřené kontroly jsou úplnost 32 úloh, unikátní ID, acyklické závislosti, konzistence rozpočtu a stavu `not run`, existence odkazů a shoda příkladů/omezení se skutečným CLI a modely. Není potřeba spouštět obchodní výzkum ani znovu dokazovat správnost kolegova trackeru. [Výsledek kontrol](verification.txt) výslovně neprohlašuje plánované strategie ani analytické workery za implementované.
