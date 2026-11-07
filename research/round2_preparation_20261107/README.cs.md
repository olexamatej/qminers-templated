# Příprava druhého kola po HB5

Aktualizace: implementace výchozí evaluace a společné baseline nyní navazují v [novém workflow](../../experiments/WALK_FORWARD.cs.md). Mezitím dokončená [HB5 CV studie](../../experiments/r1-20261107-165500z-hb5-cross-validation/COMPARISON.md) rozšiřuje původní níže uvedený stav auditu.

HB5 ponecháváme jako neměnnou referenci. Pro další kolo zúžíme aktivní výzkum na několik doložených mechanismů a sjednotíme hodnocení nad existujícím walk-forward nástrojem. Historické pokusy zůstávají dohledatelné.

Toto je audit a návrh dalšího postupu. Nemění strategii, simulátor, zamčené splity ani výsledky původních experimentů. Pravidla a data druhého kola zatím v tomto zadání nejsou.

## Co je doložené o submission

Uživatel v [K-fold: HB5 vs G vs HB1-3](t3-thread://v1/mcp:fd876004-045a-49a2-bdeb-7c8fd4415fdf) nejprve napsal HB6, následně opravil výběr na HB5. Aktuální zadání potvrzuje HB5. Původní statistiky jsou uživatelský výpis, nikoli nově ověřená odpověď dashboardu. Nemáme zde ID finální evaluace ani serverový hash uploadu.

Lokálně povýšený HB5 má SHA-256 `f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58`. Hash byl při tomto auditu znovu ověřen proti Git objektu. [Zdroj a receipt promotion](https://github.com/olexamatej/qminers-templated/tree/1707f3404d7908e8e18246f1e5e8653051fdcab0/experiments/r1-20261107-164500z-hb5-promotion).

| Metrika | Public, souvislý lokální replay | Private, výpis uživatele |
| --- | ---: | ---: |
| PnL po pokutách | 696 155,20 | přibližně 701 373,62 |
| Objem v lotech | 2 325 572 | 2 336 278 |
| PnL na lot | 0,29935 | 0,30021 |
| Vyplněné order ID | 22 572 | 22 322 |
| Pokuta | 896,80 | 1 583,38 |
| Konečná pozice | +100 | +100 |

Private PnL rekonstruujeme ze zaokrouhleného výpisu: `-290944 + 100 × 9939.01 - 1583.38 = 701373.62`. Rozdíl proti public je +0,75 %. Přenos celého výsledku HB5 v tomto běhu je dobrá zpráva. Samostatný přínos ENTRY, kalibrace nebo forecastu na private tím není izolovaný, protože nemáme jejich serverové ablace.

Z jednoho výsledku nelze určit generátor private dat ani potvrdit odolnost vůči libovolnému dalšímu trhu. Pole `pnl_se` nepoužíváme jako test významnosti rozdílu dvou pásek. Starší odpovědi ve vlákně byly v těchto závěrech příliš jisté. Kvantily absolutní pozice rovné 100 také neznamenají, že strategie strávila celý čas na hraně.

## Malý aktivní výběr

Pro běžný výzkum stačí čtyři reference. Jejich obchodní přínosy se porovnávají na shodných datech a nastaveních. Nejde o čtyři nové kandidáty k submission.

| Reference | Úloha v dalším kole | Proč ji zachovat |
| --- | --- | --- |
| HB5, přesný frozen soubor | Hlavní baseline a první kontrola přenosu | Doložený public výsledek a uživatelsky hlášený private přenos. |
| queue-mm | Jednodušší fallback bez naučeného HB forecastu | Na původní staré pásce 277 124 proti HB5 272 607; oddělí hodnotu market makingu od hodnoty forecastu. |
| HB1 | Pasivní forecast baseline | Oddělí posun kotací podle predikce od aktivních takes. |
| G / HB4-take | Ablace politiky HB5 | Oddělí základní take-replace od dalších bran, kalibrace a ENTRY. |

No-trade ponechat jako technickou nulovou kontrolu, C001 jako historickou jednoduchou referenci. Není nutné je pouštět v každém sweepu. HB2/HB3 zůstávají v archivu pro cílené srovnání; nebudou automaticky v každé nové kohortě.

Pozor na názvy: push-kampaň HB2 mění sílu reakce na původní forecast, zatímco LufyCZ HB2 přidává kubický člen. LufyCZ HB3 na tuto druhou větev navazuje. Nové kandidáty identifikovat experimentem, cestou a hashem, ne samotným názvem HB2.

## Co skutečně posouvalo výsledek

| Mechanismus | Doložený výsledek | Omezení a další použití |
| --- | --- | --- |
| Základní maker a využití pásma | C001 full 422 391; queue-mm full 455 359 | Stejný public trh. Zachovat lifecycle, FIFO, pending-capacity a fill guard. |
| Predikce z počtu objednávek a toku, posun fair value | HB1 full 559 974; na původní validation +26,2 % proti queue-mm | Posun ohrožené kotace o tick zpět fungoval lépe než její úplné stažení. Přenos pevných koeficientů na jiný trh není samozřejmý. |
| Spread-1 take-replace | G full 660 744; validation 133 310; přesná native/reference parita | Silný signál, zrušení kotací blokujících kapacitu, IOC a cooldown tvoří jeden mechanismus. Obecné IOC bez této integrace dříve selhaly. |
| Brány, kalibrace takes a ENTRY | HB5 full 696 155; validation 141 107 | Proti G asi +5,8 % na resetované validation. Nelze přičíst celý rozdíl jediné komponentě. |
| Konzervativnější takes | G-calm train bloky asi −0,6 % proti G, validation −3,7 %; menší ztráta při nadhodnocené predikci | Riziková alternativa, nikoli vyšší nominální PnL. Některé stresy byly pouze na okně c. |

Souvislý full replay a součet resetovaných bloků nejsou stejné účetnictví. Čísla v této tabulce dokládají vývoj rodiny, nikoli nový společný leaderboard.

Zdroje: [hybrid-mm](https://github.com/olexamatej/qminers-templated/blob/1707f3404d7908e8e18246f1e5e8653051fdcab0/experiments/r1-20261107-135000z-hybrid-mm/README.md), [take-replace](https://github.com/olexamatej/qminers-templated/blob/1707f3404d7908e8e18246f1e5e8653051fdcab0/experiments/r1-20261107-151500z-take-replace/README.md), [Pareto report](https://github.com/olexamatej/qminers-templated/blob/1707f3404d7908e8e18246f1e5e8653051fdcab0/experiments/r1-20261107-164500z-take-replace-pareto/README.md).

## Co ponechat jako výzkumné možnosti

HB6 přidává forecast-skill gate. V kampani měl na R1 stejné výsledky jako HB5 a na staré pásce 281 479 místo 272 607. Je to vhodný challenger pro změnu režimu, ale práh gate vznikal po pohledu na starou pásku. Nemá doložený private výsledek. Nejprve z něj otestovat samostatnou ablaci proti HB5.

Stopa R měřila kauzální výběr forecast expertů podle již dozrálých výsledků a spread režimu. Na staré pásce uvádí 296 626 proti queue-mm 277 124, v druhé polovině 150 175. Část old-tape výsledku zahrnuje fit prefix; druhá polovina je časově čistší, ale byla použita při následném výběru. Zajímavý mechanismus pro nové období, nikoli čistý nový holdout.

Stopy U/Z kombinují forecasty se stávající politikou. Z má nadějné blokové výsledky, ale v okamžiku auditu chybí dokončená evidence parity a finální handoff. U některých pokusů se měnil fit prefix. Nezařazovat automaticky před submitted HB5 a neporovnávat jejich fit na a+b s baseline fitnutou jen na a jako čistý přínos nové metody.

Ceiling-probes uvádí size-split flow a return hysteresis s CV 588 073, asi +1,7 % proti tehdejšímu HB3. Nebyla dokončena freeze/parita/runtime kontrola a nejde o vítězství nad HB5. Nízká priorita.

Tyto možnosti čerpat z původních ledgers a zpráv. Zachovat přesné fit artefakty, nikoli jen soubor jménem `best_strategy.py`. Zdroj kampaně je zatím i na větvi `experiments/r1-20261107-144000z-push-1m`, její pracovní strom je `/home/dev/projects/personal/qm-mmpush`. Scratch `/tmp/push1m/` není trvalý archiv.

## Co vyřadit z aktivního hledání

- Přímá optimalizace mnoha policy koeficientů na PnL. Stopa F zkusila 176 kandidátů, zlepšila tuning okna, ale na c přidala přibližně 0,008 % a na staré pásce výrazně ztratila. Opakovat jen s konkrétní změnou mechanismu a novým výběrovým protokolem.
- Bezpodmínečné inventory skew, agresivní škrcení objemu, hlubší vrstvy blokující kapacitu a kotování nad bezpečné pásmo. Dosavadní varianty ztrácely nebo vytvářely velké pokuty. To není obecný zákaz řízení rizika v jiném trhu.
- Další QI/OFI/flow withdrawal filtry ve stejné podobě. Selhání filtru ale nevyvrací stejné informace jako vstup forecastu.
- Větší model jen kvůli vyššímu R². Bohatší forecasty často nepřidaly obchodní PnL a některé se hůř přenášely na starou pásku.
- Oracle replay navázaný na konkrétní pásku. Zachovat jako označený hindsight diagnostický nástroj, vyřadit z kauzálního leaderboardu a submission shortlistu.
- Basket/multinstrument prototypy mimo oficiální single-instrument úlohu a nedoložené DeepLOB/GLFT alternativy. Pozitivní PnL proti no-trade neprokazuje přínos proti stávajícímu makeru.

Neúspěšné reporty, větve ani immutable runner records se nemažou. Pro orientaci stačí tento aktivní výběr a původní katalog. Mazání historie by odstranilo důvody, proč se ke slepým cestám nevracet.

Dokončení úklidu má odstranit i rozpory v navigaci: některé reporty mají původní „not run“ nad pozdějšími výsledky nebo „no submission“ po starším submission dodatku. Generovaný počet runner běhů někdy vynechává doložený ruční harness. Aktualizovat čitelný aktuální závěr s odkazy na původní dodatky, neopravovat historii přepsáním starých výsledků. Celý push-1m report se zatím do připnutého origin/main nedostal, přestože samostatný HB5 soubor ano.

Souběžné úlohy musí mít společný limit workerů podle volné kapacity stroje. Počet výzkumných vláken není důvod spouštět stejný počet dlouhých replayů. Záměrně odstraněné nákladné CI neobnovovat jako vedlejší efekt úklidu.

## Jak sjednotit evaluaci

Primární metoda pro další data bude expanding walk-forward. Model a všechny transformace se fitují pouze na minulosti. Rolling walk-forward je předem zvolená alternativa při podezření na drift. Purged leave-block-out k-fold ponechat jako doplňkovou diagnostiku napříč režimy, protože učí i z budoucích bloků. Náhodný k-fold nad jednotlivými eventy nepoužívat. [Dokumentace scikit-learn vysvětluje problém běžných splitů u časových řad](https://scikit-learn.org/stable/modules/cross_validation.html#time-series-split).

Existující implementace už je v experimentu `r1-20261107-155700z-walkforward-top3` na stejnojmenné větvi a v `/tmp/qminers-walkforward-top3-20261107`. Má prefix fity, causal cutoff, numericky kontrolované OLS a přepnutí koeficientů bez resetu účtu. Není potřeba začínat znovu.

| Kandidát v dokončeném experimentu | Jeden minulostní fit | Průběžný refit | Změna |
| --- | ---: | ---: | ---: |
| HB1 | 112 708 | 112 911 | +0,18 % |
| HB2, LufyCZ | 112 373 | 113 161 | +0,70 % |
| HB3 | 115 400 | 116 165 | +0,66 % |

Všech 21 replayů podle existujících records doběhlo, HB3 zůstal první. Přefitování nepřekročilo předregistrovanou hranici 1 %. Zachovat evaluator jako způsob poctivého měření; nepovažovat automatický retraining za prokázanou velkou obchodní výhodu. Tento audit znovu spustil jeho pět cílených unit testů a všechny prošly. Nových 21 replayů neběželo.

HB5/G kontrola z k-fold vlákna dokončila pouze B4 a B5. S leave-fold-out forecastem vyšlo HB5 139 277 / 134 788 proti G 132 290 / 127 294. Plánovaných 60 kombinací není dokončený audit. Záznam byl ad hoc a necommitnutý; nepřepisovat podle něj stav experimentu na hotovo.

### Kontrakt společného evaluátoru

| Část | Požadované chování |
| --- | --- |
| Vstup | Hash dat, původ/epizoda, explicitní časové hranice, hash strategie, fit recipe, parametry, engine settings, warm-up a policy stavu. |
| Fit | Tréninkové labely musí být plně dozrálé před dostupností modelu. Train-only scaler, selekce features a všechny další fitované transformace. |
| Purge | Podle skutečného intervalu závislosti feature a labelu. Stávající 60s pravidlo nepřenášet naslepo na nové features; některé last-change závislosti mohou být delší. |
| Kniha | Obnovit market-only prefix a FIFO historii. Samotný řez CSV s prázdnou knihou nestačí. |
| Stav | Oddělené epizody mají nový účet. Uvnitř souvislého replaye při refitu zachovat inventory, cash, pending příkazy, frontu a povolenou online historii. |
| Online adaptace | Součást hodnoceného algoritmu. Zpřístupnit jen dozrálé targety, dokumentovat prior, reset a případné zahřátí. |
| EOF | Shodný drain pending akcí a sweep markout jako v soutěžním enginu. Nesčítat mezilehlé liquidation endpointy souvislého účtu. |
| Výběr | Hyperparametry ladit uvnitř development části; vnější budoucí blok používat k hodnocení zmrazeného postupu. Pokud podle něj znovu vybíráme, přiznat jeho spotřebování. |
| Baseline | Přesný frozen HB5 a queue-mm na stejném okně; u nového forecastu navíc srovnání se stejným fit prefixem a pravidlem refitu. |
| Výstup | Immutable request/source/outcome a fit receipt. Výsledky do runner records, vysvětlení do reportu, campaign state do existujícího runtime.json. |

Tento kontrakt není v tomto auditu nově implementovaný. Části existují v runneru a samostatných harnesses, integrace je první technická práce pro další kolo. Původní dataset manifesty se nemění, nový evaluator nesmí obcházet jejich omezení.

### Co reportovat a podle čeho vybírat

Primární cíl zůstává soutěžní PnL po pokutách. PnL na lot je vysvětlující metrika; jeho samotné maximalizování může odmítnout ziskový objem. Pro nestejně dlouhá okna uvést také PnL za sekundu.

Každý report ukáže párový rozdíl proti HB5 po časových blocích, medián a nejhorší blok, objem, maker/taker rozklad, drawdown s uvedenou frekvencí vzorkování, maximální pozici a dobu mimo pásmo. Přidá fill markouty po 0,1 / 1 / 5 s zvlášť pro maker a taker a pro zvětšování či zmenšování pozice. Čas na hraně pásma a přetočení pozice pomohou vysvětlit, jak změna funguje.

Počet eventů ani fills není počet nezávislých pozorování. S jedním dnem reportovat především párové blokové rozdíly a omezenou evidenci. Až bude více epizod, přidat resampling celých epizod nebo vhodných časových bloků. Neodvozovat významnost z iid bootstrapu jednotlivých fillů.

Před prvním hledáním nastavit malý společný rozpočet, například nejvýš 12 konfigurací pro první mechanismus a jen 1–2 finalisty do potvrzovacího kroku. Jde o návrh pracovního rozpočtu, nikoli nově zjištěný soutěžní limit. Všechny pokusy se počítají, i neúspěšné a souběžné. Pro každý mechanismus předem určit minimální praktický přínos a přijatelné zhoršení rizika.

## Stress testy a další trhy

U finalisty měřit latenci, změnu objemu toku, zhoršenou kalibraci forecastu, prázdnou stranu knihy a warm-up. Měnit vždy stejný engine scénář i baseline. Poplatky přidat, pokud jsou ve druhém kole nebo jako jasně označenou citlivost; nepřepisovat jimi oficiální skóre.

Stará sample páska je stress scénář jiného prostředí. Po mnoha předchozích pokusech je vývojová, ne nový holdout. Nedávat jí automatické veto nad kandidátem pro konkrétní round a zároveň ji nezahazovat, pokud ukazuje drift forecastu. Nové round data rozhodnou o relevantnosti.

Syntetické snapshoty z `data/generate_snapshots.py` jsou ML vzorky, nikoli event tape pro replay execution. Stopa AC připravuje jiný syntetický event generátor; dostupné session záznamy uvádějí nevyhovující kalibraci a scratch summary zatím nemá výsledky. Žádný z těchto nástrojů zatím neprokazuje budoucí generalizaci. Syntetiku použít pro integrační scénáře, adversní podmínky a případně trénink; finální výběr musí stát na reálných chronologických replayích.

## Pořadí přípravy

1. Zachytit finální serverový evaluation ID a hash skutečně odeslaného HB5, pokud jsou dostupné. Do evidence uložit uživatelský private výpis s původem; neprezentovat jej jako nově stažený dashboard receipt.
2. Sladit pracovní základ s novější historií bez ztráty lokálních změn. Zdejší main `4244321` je proti uloženému origin/main `1707f34` o 275 commitů pozadu. Lokální změny AGENTS.md a odstranění workflow zachovat. Fetch ani přepnutí tento audit neprovedl.
3. Integrovat a zachovat použitelný walk-forward harness, rychlé HB5/G records a potřebné artefakty R/U/Z. Zjistit, co je pouze v /tmp nebo na větvi, před jakýmkoliv odstraňováním worktrees.
4. Sjednotit dva režimy hodnocení: frozen policy na oddělených epizodách a souvislou adaptaci bez resetů uvnitř epizody. Rozšířit stávající runner o explicitní fold/fit metadata místo dalšího paralelního archivu výsledků.
5. Při příchodu Round 2 nejdřív ověřit pravidla, hash, původ, překryv s R1 a délku dat. Před ekonomickou analýzou rezervy zamknout nové development a potvrzovací úseky. Pokud jsou dostupné samostatné dny nebo seeds, rozdělovat primárně po nich.
6. Spustit nezměněný HB5 a queue-mm. Potom samostatně přeměřit refit HB5 forecastu, skill gate a případně kauzální výběr expertů. Každý krok potřebuje matched control; první dvě změny neslučovat do jednoho neprůhledného vítěze.
7. Freeze finalisty, potvrzovací replay, native/reference kontrola změněné execution cesty a kontrola standalone omezení. Submission a finální volba na dashboardu se řeší jako samostatně autorizovaný krok.

Původní [plán 32 experimentů](https://github.com/olexamatej/qminers-templated/blob/1707f3404d7908e8e18246f1e5e8653051fdcab0/research/next_round_campaign_20261107/PLAN.cs.md) vznikl před velkou částí R1 výzkumu. Zachovat ho jako historický backlog; pro druhé kolo neaktivovat automaticky celý DAG. Začít výše uvedenou úzkou kohortou a konkrétním zjištěným problémem.

## Rozsah a ověření auditu

Bylo inventarizováno všech 25 předchozích top-level a fork vláken dostupných v tomto T3 projektu, s paginací zpráv: 1 222 zpráv a plánů, bez zkrácených položek. Forky mohou opakovat zděděnou historii. Nejde o kompletní nové přečtení každého tool výstupu nebo všech subagent vláken. Lokální corpus obsahoval 19 odpovídajících Codex JSONL souborů včetně worktrees a servisních kopií; relevantní části byly odděleny od approval-review a aktuálního vlákna. Odpovídající lokální Claude corpus nebyl nalezen. Všechny nalezené lokální session byly z 7. listopadu.

Git audit používá uložený origin/main `1707f3404d7908e8e18246f1e5e8653051fdcab0`, který obsahuje 93 top-level experiment README reportů, a navazující pracovní větve. Vzdálená čerstvost nebyla ověřena. Počty pokusů nejsou počty nezávislých hypotéz: některé reporty jsou aliasy, technické porty nebo sdílejí měření.

Podrobné pracovní soupisy tohoto auditu jsou mimo repozitář: [pokrytí vláken](/tmp/qminers-round2-thread-audit.md), [pokrytí experimentů](/tmp/qminers-round2-experiment-audit.md) a [kontrola hashů a přepočtů](/tmp/qminers-round2-verification.json). Jsou to lokální pomocné artefakty v /tmp, nikoli trvalé runner records. Tento report obsahuje rozhodnutí potřebná pro další práci i bez nich.

Byl ověřen hash povýšeného HB5, lokální účetní rovnice a výše uvedené přepočty private statistik. Znovu prošlo 5 cílených testů walk-forward harnessu: prefix fit nezávislý na budoucnosti, purge a numerická OLS shoda, shoda prvních 25 online features, přepnutí modelu bez resetu a parita nezměněné politiky s parentem na testovací pásce. Tím není znovu ověřena celá historická ekonomická evidence ani HB5 private inference.

Nový tržní backtest, trénink, submission, změna strategie ani čištění historických souborů neproběhly. Audit vytváří použitelný aktivní přehled a konkrétní integrační plán; evaluator a Round 2 experimenty zůstávají další prací.
