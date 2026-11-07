# Kde hledat další PnL po IFJ

**Nejsilnější otevřená otázka je hodnota konkrétní obchodní akce při následném pokračování celé strategie.** Samotný půlsekundový forecast neoceňuje budoucí obsazení inventáře ani změnu dalších fillů. Nejdřív ale musí vzniknout věrný párový replay; fresh-order proxy tento problém neřeší.

Tři nezávislé výzkumy `gpt-6-astra / high` jsou dokončené. Parent `gpt-6.1-sol / xhigh`, Dominik Huml podle skutečné Git identity, spojil závěry a změřil dvě z navržených hypotéz. Obě neprošly předem zapsaným levným screenem. **Nových +30000 PnL jsme nedosáhli. Nové ekonomické PnL nebylo změřeno a žádná strategie nebyla promoted ani submitted.**

## S čím porovnávat

| Reference | Pět resetovaných WF foldů | Souvislá celá veřejná R2 | Povaha důkazu |
| --- | ---: | ---: | --- |
| Původní IFJ | 171682 | 469088 | Historické frozen source a receipts |
| IFJ slip | 173027 | 470459 | Historické měření |
| Jump-k2 | 175644 | 480099.05 | Frozen source spojený s receipts |
| Jump-k2 a FAIR_K0.7 | 177456 | 481670.05 | Novější main, stack report |
| Totéž a gated-take confidence | 179431 | 468065.05 | Exact source `e565e9d8…`; WF reprodukováno v původní kampani |
| Totéž a elevated-regime pull | 181165 | 464028.05 | Serverový snapshot a mezitím dokončený full replay jiného vlákna; source `0ac4a414…` ověřen proti commitu44d60473 |

Rozdíl posledních dvou identifikovaných variant je zásadní: confidence přidalo1975WF, ale ubralo13605full. Nejvyšší WF není automaticky nejlepší souvislá politika. Celá veřejná R2 je již exponovaná; ani jeden sloupec není nezávislý holdout.

Z později publikovaných křivek jsme nově izolovali časové pokrytí a reset. Na stejné nominální části1350–3600s souvislého účtu je confidence179009 proti176750 bez confidence. Pořadí z WF tedy přetrvává i bez resetů. V části3600–konec ale confidence212035.19 proti228643.19 ztrácí16608. Z deseti blokových rozdílů připadá-16864 na80.–90.minutu, ostatní bloky dohromady přidávají3259. **Samotný účetní reset obrat pořadí nevysvětluje.** Tyto odhady hranic používají původní1s PnL vzorky; rozdílný rozsah a režim trhu nejsou totéž co chyba hodnoticího kódu. Neurčují konkrétní příčinu ztrátových rozhodnutí ani unseen výkon.

[compare_continuous.py](compare_continuous.py) reprodukuje tento rozklad z připnutých existujících receipts; [continuous-vs-reset.json](continuous-vs-reset.json) zachovává všechny čtyři zdroje a dílčí hodnoty. [Nově dostupná full evidence181165](slow-regime-full-evidence.json) zachovává původní atribuci jiného vlákna a ověřený source hash. Tyto analýzy neprovedly nový ekonomický replay. Cizí nově vzniklé soubory zůstaly nestagované.

Benchmark nadále používá R2train `[67,3600000000)`us, pět expanding foldů s initial0.375. Účty se resetují a kniha se rekonstruuje z prefixu. IFJ forecast má fixed koeficienty fitnuté před prvním scored oknem, nikoli automatický HB25 prefix refit. Součet foldů není full-tape účet.

Zdroj aktuálně identifikovaného stacku a jeho full hodnot je připnut na `9b01a9f9f2da765a894c54b5a83258ef05a3d9ba:experiments/r2-20261107-221000z-ifj-stack/`. Serverový stav se během výzkumu měnil. Číslo181165 je snímek, nikoli slib právě aktuálního maxima.

## Co už nemá stejným způsobem pokračovat

- Další obecná mřížka cen, taker marží a cooldownů. Nová Astra A/B/C kampaň spotřebovala247 evaluací, maximum173101 bylo jen74 nad známým slip1.5.
- Konzervativní vlastní FIFO retence v otestované podobě. Všech šest enabled variant prohrálo proti své skutečné kontrole171682; nejlepší170473. Je to negativní výsledek konkrétní politiky.
- Obecný IFJ expanding refit bez původní recipe parity. Existuje149095 proti fixed173027, ale první fold se také liší. Bez shodného recorderu a fit rows nelze celý rozdíl připsat rozšiřování tréninku.
- Větší pozice mimo bezplatné pásmo, univerzální reduce gate a calm take-profit. Dosavadní varianty ztrácely; calmTP0/24 překonání své baseline.
- Návrhy označené jako confidence, RLS, intensity, fill feedback nebo regime switching bez porovnání konkrétní implementace. Tyto směry už tým měřil; některá rodinná maxima jsou vypnuté kontroly.

## Co jsme nově ověřili

| Tvrzení | Důkaz | Omezení |
| --- | --- | --- |
| IFJ zachová insertovou informaci po zmizení objednávky | Dva nezávislé callback testy a zopakování parentem | Zachování není automaticky chyba |
| Stará skrytá objednávka může být rozpoznaná jako nový insert | Platný šestřádkový replay v native a odděleném Python procesu | V nově změřeném prefixu se tento případ nevyskytl |
| Vlastní IOC mění i pozdější market/market trade | Skutečný matching v obou enginech, objem1 proti0 | Neurčuje velikost tohoto efektu na R2 |
| Odfiltrování user trades neobnoví neovlivněnou knihu | Předchozí protipříklad spotřebuje market liquidity před dalším market příkazem | Own-policy a market-only data se musí porovnat přímo |
| Samotné odstranění penalty nestačí na30k | Historická penalty250 | Neomezuje nepřímé změny exekuce |
| Posun začátku0.5s mid labelu o5ms mění znaménko zřídka | B:0.662% ze70736 train vzorků | Vzácné tail události mohou být ekonomicky velké |

Median `abs(inventory)=100` nedokazuje pomalý turnover. Stejně88% blokovaných callbacků není88% ztraceného zisku. Opakované callbacky stejné příležitosti je nutné sloučit a zohlednit už drženou vydělávající expozici.

## Dvě hypotézy prošly až do skutečného měření

Obě byly předem zaregistrované na lokálním main a implementované na oddělených větvích. Tržní diagnostika četla pouze prvních1350s, bez jakékoli objednávky. Původní25459 feature řádky a mid-change stopa zůstaly mezi oběma běhy přesně shodné. Nejde o ekonomický backtest ani nezávislé ověření původního forecastu, jehož koeficienty už byly fitnuté na celém tomto prefixu.

| Hypotéza | MSE změna v následujících150s po fit cutoffs900/1050/1200s | Předem zapsaný gate | Rozhodnutí |
| --- | --- | --- | --- |
| Lifecycle residual | -0.377% / -0.677% / +0.176% | Alespoň2/3 lepší, včetně posledního | archive |
| Origin residual | -1.112% / +6.499% / -0.747% | Stejný | archive |
| Lifecycle a origin | -1.625% / +6.343% / -0.845% | Stejný | archive |
| Zbývající cenová kotva | -0.765% / -4.077% / -2.815% | Stejný | archive |

Plus znamená nižší chybu. Všech240454 přijatých insertových zpráv prvního prefixu mělo správný skutečný čas v CSV; pouze 62 mělo veřejně nejistý původ. Syntetická chyba detektoru tedy není zde doložený velký zdroj PnL. Lifecycle a anchor korekce byly záměrně odregresované vůči původním15features a konstantě, aby nešlo pouze o nový intercept nebo plošný refit.

Ekonomická dávka byla podle předem zapsaných podmínek zastavena před uploadem. Následující grid stejné korekce nemá oporu. Po selhání jsme nezměnili bránu, target ani penalizaci podle výsledků.

Reporty, skutečné metriky a opakovatelné nástroje: [insert information](../../experiments/r2-20261107-222100z-insert-information/README.md), [insert anchor](../../experiments/r2-20261107-223000z-insert-anchor/README.md). Deset cílených testů prošlo v native i odděleném Python procesu. Ověřují disabled numerickou shodu, prefix nezávislost, expiry, censoring, rozlišení fillu, export reziduálního modelu a cenovou invarianci. Syntetická engine parity prokazuje uvedené konkrétní historie, nikoli všechny možné stavy.

## Kam dát další výpočet

| Pořadí | Odlišný experiment | Nejlevnější rozhodující test | Co musí být pravda před ekonomickým měřením |
| --- | --- | --- | --- |
| 1 | Marginální hodnota IOC při pokračování IFJ | Stejný checkpoint, původní IOC proti IOC s až50 méně opening loty, obě větve dál původní IFJ2s a diagnosticky5s | Identický checkpoint zachová FIFO, pending akce, stav strategie a čas. Disabled pokračování přesně reprodukuje účet a filly. |
| 2 | Stejný malý forecast fitnutý na skutečně navštívených stavech policy | Porovnat feature distribuci a residualy market-only recorderu s přesným obchodujícím parentem | Data tap nesmí měnit orders. Stejný fit prefix, sampling a target izolují změnu distribuce od změny modelu. |
| 3 | Podepsané překvapení toku událostí | Porovnat raw counts s inovací po očekávané intenzitě podmíněné knihou a historií | Zlepšení musí překonat stejně velký raw-count model a kontrolu bez znaménka. Nesmí duplikovat existující Padias intensity kód. |
| 4 | První dosažitelný cenový event a čas do něj | Pravděpodobnosti prvního dosažitelného up/down/timeout po5ms proti fixed0.5s cíli | Mid hit nesmí být vydávaný za zaručený fill. Celý label zůstává uvnitř fit prefixu. |

První návrh má nejpřímější vztah k PnL. Při zamýšlené straně `s`, inventory `I` a množství `q` zachová reducing část `min(q,max(0,-s*I))`; zmenšuje jen opening část. Label je rozdíl skutečné hodnoty obou účtů po pokračování, včetně cash, engine sweep markout a penalty. Nové orders se rozhodují původní politikou. Žádné povinné zavírání po2s se do obchodující strategie nepřidává.

Tím lze oddělit levné držení správné pozice od obchodu, který jen obsadí kapacitu a vyvolá další churn. Plošné snížení velikosti nestačí jako kontrola; je potřeba stejně častá nekondicionální redukce určená pouze v prefixu. Přesný limit600 checkpointů,5s rozestup a stop/promotion podmínky jsou v [Astra B](../../experiments/r2-20261107-222100z-insert-information/research/astra-b.md). **Kompletní checkpoint fork zatím není implementovaný.** Krátký [feasibility probe](fork-feasibility.json) už ověřil, že native engine lze hluboce kopírovat a pending queues se oddělí. Odhalil ale důležitý alias: `now_us` v kopírovaném contextu stále čte hodiny původního enginu. Explicitní rebinding contextu jej v syntetickém příkladu odstranil. To ověřuje možnost technického postupu, nikoli správnost úplné kopie FIFO, fills a všech stavů. Před labely musí následovat identity-continuation testy konkrétních historií.

## Jak se vztahují papery k návrhům

[Eisler, Bouchaud a Kockelkoren](https://arxiv.org/abs/1107.3364) rozlišují přechodný vliv událostí a historii podmíněnou cenovou odezvu. [Wu a kol.](https://arxiv.org/abs/1901.08938) spojují stav front s minulým tokem událostí. To motivuje třetí návrh, nikoli očekávané PnL na zdejším replayi.

[Ross, Gordon a Bagnell](https://proceedings.mlr.press/v15/ross11a.html) řeší změnu distribuce pozorování způsobenou vlastní sekvenční policy. Vztah k market-only proti own-policy fitu je naše inference; jejich článek není finanční benchmark. Reward-aware modely a optimal stopping jsou další podklady v [Astra C](../../experiments/r2-20261107-222100z-insert-information/research/astra-c.md), včetně konkrétních hranic přenosu pravidel a výpočetních nákladů.

## Rozsah, odkazy a reprodukce

[coverage.json](coverage.json) obsahuje všech 235 kanonických experimentálních ID,41 campaign dokumentů, všech 24 současných vláken a5 dodatečných historických vláken. U každého je původ, úroveň review nebo deklarovaná mezera. Je to inventář reportů a registrací, nikoli235 nezávisle ověřených hypotéz. Audit zahrnul171 lokálních refs,142 worktrees a1176 unikátních verzí dokumentů. Neopakoval všechny historické běhy ani nečetl všechna child-tool těla. Literatura má10 primárních zdrojů s přečtenými sekcemi a omezeními.

Podrobné výzkumy: [A](../../experiments/r2-20261107-222100z-insert-information/research/astra-a.md), [B](../../experiments/r2-20261107-222100z-insert-information/research/astra-b.md), [C](../../experiments/r2-20261107-222100z-insert-information/research/astra-c.md). Původní plný11MB manifest zůstává externě `/tmp/ifj-research-20261107-a-coverage.json`; repo obsahuje kompaktní souhrn všech ID a odkazů. Soukromá capability URL runneru není v žádném ukládaném reportu.

Příkazy a prerequisites pro oba no-action recordery jsou v jejich source docstrings a CLI. Používají existující native backend, společný canonical CSV a projektové Python prostředí. `uv run` v omezeném prostředí nemohl zapsat svůj cache lock; použil se již připravený `.venv/bin/python`. Žádná služba ani závislost kvůli preflightu nevznikla.

Nových+30k zůstává otevřený cíl. Výsledek tohoto kola je sjednocená evidence, dvě včas odmítnuté implementace a přesný návrh experimentu, který oceňuje akce celého účtu.
