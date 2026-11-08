# Maximálně paralelní výzkum: DAG a rychlá zpětná vazba

**32 experimentů = až 32 samostatných pracovníků, kteří se uvolňují podle artefaktů.** Počet současně běžících agentů omezuje dostupná kapacita orchestrátoru, ne pevně zvolené tři role. Výpočetní procesy mají samostatný omezený pool. Nespouštět 32 plných replayů automaticky jen proto, že lze spustit 32 autorů kódu.

Toto je konkrétní **plánovací graf, nikoli hotový scheduler**. [Interaktivní přehled](graph.html) zobrazuje návaznosti. [dag.json](dag.json) má 32 experimentů × 4 fáze + 2 společné brány = **130 uzlů**. [Graf měření](measurement.mmd) je čitelný výřez; úplné závislosti fází jsou v JSON. [Generátor](build_dag.py) vytváří grafové artefakty z existujícího [backlogu](../backlog.json). Nové CSV stále není zadané a žádný ekonomický experiment tímto plánem neběžel.

## Proč oddělit fáze

Každý experiment má čtyři uzly:

```text
prepare: implementace + lokální ověření + commit
    ↓
measure: zmrazený kandidát → skutečný běh → raw evidence
    ↓
evaluate: výsledek + odpovídající baseline + závěr
    ↓
integrate: jeden koordinátor archivuje větev do main
```

**Měřit lze dřív, než baseline dostane finální report nebo merge.** Srovnání čeká na její měřený artefakt. Stejně tak se nečeká na všech 32 pokusů, aby byl první výsledek vyhodnocený a v main.

Příklad: T21 (imbalance maker) a T18 (základní maker) mohou po potřebných implementacích a příznacích měřit souběžně. R31 potom změří náhodný filtr s obdobnou aktivitou odvozenou z train T21. Závěr T21 počká na raw výsledek R31. **Není tu cyklus:** `T21.measure → R31.measure → T21.evaluate`; R31 nečeká na `T21.evaluate` ani na merge. Pracovník čekající na cizí artefakt nesmí držet výpočetní slot; předá checkpoint a může se vrátit až k připravené fázi.

Hrany prepare/measure vyžadují **technicky validní artefakt**. Hrany evaluate/integrate vyžadují pouze **terminální stav** včetně `failed` nebo `skipped`, aby šlo neúspěchy také vyhodnotit a archivovat. Chybějící vstup po technickém selhání přeskočí závislé měření s důvodem; nevytváří falešný outcome simulátoru. Ztrátový, ale správně dokončený backtest je validní vstup, nikoli technické selhání. R25.measure má navíc přímo `launchable=false`, dokud není ověřená podpora změny latence.

Některé původní závislosti backlogu byly celé výzkumné návaznosti, nikoli nutné překážky spuštění. V DAG jsme například odstranili čekání momentum analýzy na dokončení popisu režimů, čekání širší maker varianty na celý měřený výsledek základní strategie a čekání event study na hotovou režimovou tabulku. Skutečné vstupy a férová srovnání zůstávají zachované.

## Připravené práce a datové brány

- `G00.contract`: koordinátor zmrazí API/engine, názvy artefaktů, prostředí, vlastníky a způsob registrace. **Nečeká na nové CSV.** Potom může začít mnoho implementací současně; D08 připraví společné ověřené jádro správy příkazů. Každý výsledný submission kandidát bude samostatný soubor.
- `D01.measure`: po dropu určí identitu/původ dat a navrhne skutečné hranice bez prohlížení rezervy. Jeho prepare je implementace příjmu, ne tvrzení, že data už přišla.
- `G01.dataset`: koordinátor zaregistruje jediné dělení a sdílí přesný manifest. Před uvolněním každého measure navíc ověří registraci jeho reportu/hypotézy a případného kandidáta. G01 neznamená, že je automaticky registrovaných všech 32 hypotéz.
- `D02.measure`: validuje interpretaci pásky a poskytne ověřený kontrakt knihy/trades, nikoli veřejný přístup k ekonomickým výsledkům celého souboru. Analytika zůstává omezena na train.
- `T17.measure` + D08: nulový účet a správné příkazy otevírají obchodní běhy. Selhání správnosti zastaví závislé měření, ale nemusí zastavit ostatní implementace.

Přípravu kódu a řízené testy lze dělat teď na známých datech/syntetických scénářích. Nové ekonomické závěry vznikají až po skutečném měření nového datasetu.

## Vlastnictví: paralelně soubory, sériově main

| Co | Vlastník | Pravidlo |
| --- | --- | --- |
| Jedna hypotéza / implementace | Vlastní agent + experimentální větev/worktree | Žádné přepínání společného checkoutu ani editace strategie souseda |
| Report před měřením, katalog, centrální rozpočet | Koordinátor | Jeden zapisovatel; nové registrace průběžně |
| Strategie, vlastní kandidáti a lokální evidence | Pracovník | Jen přidělené cesty a nové neměnné ID |
| Integrace hotového pokusu | Koordinátor | `--no-ff`, žádný squash/rebase/force-push |
| Přepočet porovnání a rozhodnutí | Koordinátor nad zachycenou evidencí | Čtení skutečných outcome, ne pouze shrnutí agenta |
| Otevření final testu | Koordinátor v kanonickém checkoutu | Nikdy samostatně v jednotlivých worktrees |
| Soutěžní upload / volba final na serveru | Oddělený autorizovaný postup | Tento DAG uploady nepovoluje |

Samostatné worktrees mají **samostatné registry/logy/cache**. Git sdílí historii, ne jejich ignorovaná data. Koordinátor publikuje dataset manifest a registrace na main, pracovník začne z tohoto commitu a obnoví ignorovanou kopii přes existující `cache`. Zdrojové artefakty z jiné větve se předají jako přesný commit/hash nebo unikátní immutable soubor, ne kopírováním měnícího se pracovního adresáře. Parent soubor, který strategie importuje, musí být v zachycených `artifacts`; soutěžní výstup je pak samostatný.

Pracovníci nesmějí současně upravovat `experiments/README.md`, `AGENTS.md`, runner ani engine. Potřeba změnit společný kontrakt je samostatný infrastrukturní pokus koordinátora; nesmí být skrytým rozdílem mezi srovnávanými strategiemi. Checkpoint commit nejpozději po 30 minutách platí i pro rozpracované či neúspěšné práce.

## Smyčka koordinátora: průběžně, bez bariér celé várky

1. Z ready fronty přidělit každou fázi, jejíž konkrétní vstupní artefakty už prošly kontrolou. V rámci volných agentů preferovat úlohy, které odemykají nejvíc dalších: G00, D08, D01/G01, D02, T17, T18.prepare, S09/S11.
2. Po dokončení fáze přijmout **handoff** z pracovní větve. Ověřit commit a vlastní změněné cesty; přečíst request/outcome a dohledat skutečný kód, dataset/split, engine/account mode/prostředí. Neúplný nebo chybový běh je viditelný neúspěch, nikoli nula v žebříčku.
3. Uvolnit všechny nově dostupné potomky. Dokončené měření může odemknout další měření dřív než jeho vlastní lidský závěr.
4. Po splnění vstupů evaluate srovnat s přesnou baseline a vyplnit krátký závěr: **co jsme změnili → co bylo změřeno → co to podporuje → jeden další test**. Důležité jsou i nulové/ztrátové výsledky.
5. Ihned archivovat dokončený pokus včetně neúspěchu do main, pokud je integrační zapisovatel volný. U katalogu zachovat všechny řádky. Originální `experiments/runs/<run-id>` neměnit ani znovu nevyrábět. Rozpracovaný pokus má průběžné commity a registrovaný report.
6. Pokud je změněná finální strategie oproti otestovanému snapshotu, ověřit právě změněný artefakt. Samotný merge datové evidence nebo dokumentace nevyžaduje nový plný backtest. Sloučení dvou strategií do jedné je **nový kandidát**, součet jejich PnL nic nedokazuje.
7. Reagovat dalším pokusem pouze na povoleném vývojovém úseku. Nová hypotéza má nové ID, parent a odkazy na motivující run ID. Přidá se dopředu do nové revize DAG; nepřepisovat už hotový uzel, nevracet hranu do předků.

Pro operativu sledovat stavy `planned → ready → running → measured → evaluated → integrated`; zvlášť `failed`, `blocked` a rozhodnutí `pending/promote/archive`. Není správné vydávat doporučení pracovníka za automaticky ověřené povýšení strategie.

## Jak předávat výsledek bez dlouhého čtení

[handoff.example.json](handoff.example.json) je **neaktivovaný vzor**, nikoli další registr výsledků. Po aktivaci musí obsahovat:

- experiment ID, uzel DAG a skutečný commit větve;
- dataset hash, split, kandidáta, parent a baseline run ID;
- odkazy na původní request/outcome/source, provedené ověření a malé podpůrné soubory;
- číselné výsledky jen jako odvozený přehled; pravda je v trackeru;
- závěr supported/refuted/inconclusive, jeho limit a jednu doporučenou změnu;
- výčet změněných cest a konkrétní chybu, když běh selhal.

Koordinátor si z těchto záznamů skládá přehled: experiment, kandidát, datový/simulační kontext, split, baseline, PnL, delta, drawdown, penalizace, fills, pozice, runtime a stav. **Jeden žebříček pouze pro srovnatelné kontexty.** Train a validation ani různé latence/enginy se nemíchají.

## Rychlost a kapacita

- **Agent pool:** jeden vlastník na experiment; spouštět připravené práce do všech dostupných slotů. Je-li slotů méně než 32, zbytek zůstane v ready frontě. V tomto nativním stromu jsou k dispozici čtyři souběžné sloty včetně koordinátora; žádný plán neslibuje, že dokáže spustit 32 nativních agentů najednou. Jiný backend může mít jiný limit.
- **Replay pool:** zvlášť limitovaný. V okamžiku inspekce bylo vidět 14 logických CPU a přibližně 42,5 GiB dostupné RAM; to není změřená propustnost. Worker zapisuje plné logy. Počet současných replayů zvyšovat podle skutečné CPU/RAM/I/O spotřeby, průběžného místa na disku a ostatních týmových úloh. Nenechat knihovny každého procesu obsadit všechna CPU; vláknová nastavení zapsat do evidence.
- **Výstupní latence:** závěr z hotového běhu zpracovat hned, ne až po celé vlně. Pro orientaci lze plánovat kontrolní bod po 10–15 minutách práce, ale není to měřený runtime ani garance dokončení simulace.
- **Drahé opakování:** shodnou baseline převzít z existujícího run pouze po shodě hashů, splitu, prostředí, nastavení a účetního režimu. Všechny modely mohou číst stejná předpočítaná kauzální train data, pokud mají stejný kontrakt; vlastní exekuci a fills nelze sdílet mezi odlišnými strategiemi.
- **Logy:** staré smoke běhy zde zabírají kolem 318 MiB. Nespouštět velký grid s plnými logy bez odhadu místa. Případný rychlejší logovací režim musí zachovat účetnictví a potřebné fills a mít ověřenou shodu; tento dokument ho neimplementuje.

## Validation a final zůstávají centrální

Široká paralelizace platí především pro **train**. Před otevřením validation koordinátor zmrazí cohort kandidátů a jejich pravidlo výběru. Limit je 12 unikátních konfigurací včetně baseline a kontrol; každý pracovník nemá vlastních 12 slotů. Validaci lze přehrát souběžně pro již zmrazené kandidáty, ale její výsledky nepoužít k průběžnému přidávání nových variant. Výběr uzavřít až po dokončení cohortu nebo předem daném timeout pravidle, ne podle toho, kdo doběhne první.

**Final/test je mimo tento train DAG.** Otevře ho jeden koordinátor pro jednoho vybraného kandidáta přes `final`; workerům se nepředává finální výsledek jako vývojový vstup. Trackerový final lock je lokální konkrétnímu rootu: ve 32 worktrees by bylo 32 různých zámků. Jeho ochranu nezaručí pouhé použití stejného datového hashe. Ponechat kanonický zámek a jeden určený bod otevření; žádné lokální `final` v pracovních worktrees.

„Předat do main“ zde znamená integraci kódu a důkazů v týmovém Git workflow. Není to soutěžní submission. Organizátoři dovolují jednu probíhající evaluaci a 10 uploadů na round; tento plán nic neuploaduje.

## Co je hotové a co se teprve implementuje

Hotové v této změně: phase DAG, generátor, textový graf, pravidla kapacity/vlastnictví a předávací formát. Existující runner umí neměnné běhy; **nemá tento DAG scheduler, automatické přidělování agentů ani integračního robota**. R25 má navíc nerealizovanou změnu latence. D01 čeká na skutečný nový vstup. Automatická cesta `ready → dispatch → collect → compare → integrate` je další implementace, nikoli něco, co už tato dokumentace spouští.

Ve [vlákně trackeru](t3-thread://v1/mcp:1586d907-a569-4f68-8bf2-143036ed720b) se při inspekci současně doplňovaly `doctor`, `new` a `compare`; během přípravy tohoto grafu byly začleněny do main v `d2591bd`. Existenci jejich CLI jsme ověřili přes `--help`, netvrdíme nové nezávislé ověření jejich celého chování. Jejich kód se zde nepřebírá ani neupravuje. Koordinátor má používat existující `compare` místo druhého vlastního porovnávače. Automatický dispatcher může být malá vrstva nad runnerem, nikoli nový simulátor.

První minimální automatizace má pouze: číst připravené uzly a kapacitu, přidělit vlastníka, zaznamenat handoff a vytvořit porovnání. Git integraci nechá jedinému koordinátorovi. Před jejím spuštěním je nutné ověřit dvojí claim uzlu, pád pracovníka, duplicitní doručení výsledku, nesrovnatelnou baseline, vyčerpání validačního rozpočtu a zákaz final/submission. Testovat na malých řízených scénářích, nikoli rovnou na 32 drahých simulacích.
