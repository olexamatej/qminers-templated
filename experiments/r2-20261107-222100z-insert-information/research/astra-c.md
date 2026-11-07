# Výzkumník C: nové informační mechanismy pro IFJ

**Doporučení:** jako první vybrat **C1 — reziduální predikci podle dalšího života insertu**. Jako nezávislý druhý směr vybrat **C2 — překvapivou podepsanou odezvu order flow**. C1 neopravuje domnělou chybu automatickým mazáním starých insertů: zjišťuje, zda další pozorovatelný osud objednávky mění význam původní informace. C2 zjišťuje, zda má tentýž event jiný význam po očekávané a neočekávané sekvenci událostí. Další grid ceny, marže či časování nedoporučuji.

Atribuce: výzkumník C; lokálně nakonfigurovaná identita Dominik Huml; přesný model **gpt-6-astra**, reasoning **high**. Datum 2026-11-07. Jde o literární a zdrojový výzkum se syntetickou diagnostikou, nikoli nový ekonomický výsledek. **Nové ekonomické běhy: 0. Nové čtení řádků tržní pásky diagnostikou: 0.** Žádné subagenty, fetch, přepnutí větve, změny repozitáře, infrastrukturu ani submissions jsem neprováděl. Výstupy jsou pouze v `/tmp`.

## Rozsah a pevná identita důkazů

Přečetl jsem AGENTS.md, agent briefing, market-experiment, feature-verification a workspace preflight. Hlavní checkout je skutečně `main@7d74182042d469fde1335ca9f2fe4e758c88bc63`, dirty 245 položek. Zkoumaný **připnutý lokální origin/main je `5982cb369e4b26884bc3734577360d6119218281`**. Živé lokální reference se během práce posunuly; jejich čerstvost vůči serveru jsem neověřoval. Následující repo citace patří k tomuto commitu, pokud výslovně neříkám jinak. Pro reprodukci: `git show 5982cb369e4b26884bc3734577360d6119218281:<path>`.

Přečetl jsem capsule a nově načetl konce **všech 24 top-level vláken**, šest relevantních vláken také hlouběji. Rozsahy skutečně vrácených zpráv jsou v příloze a sources JSON. Nejde o úplné přečtení každé historické zprávy: nástroj vrací i velmi řídké výřezy mezi pozicemi. Inventarizoval jsem **197 kanonických experimentálních README**: 31 R0, 74 R1, 92 R2. Jejich texty jsou uložené v doprovodném JSON; prošel jsem rodiny a výsledkové výřezy, nikoli každý receipt všech rodin. Do hloubky jsem četl IFJ, ceiling probes, HB decision, toxicity a související zdrojové skripty. Prošel jsem i aktuální experimentální worktrees read-only; pracovní `strategy.py` není totéž co zmrazená submission.

**Coverage gap:** úplné přílohy všech starých vláken, všechny archivované reporty a jejich všechny jednotlivé běhy, privátní serverová evidence a právě vznikající změny nejsou kompletně prověřeny. Současného vítěze kolem 175k ověřuje agent A. Historických 171682 či 173027 zde **neoznačuji za aktuální maximum**. Celá veřejná R2 je podle uživatelského oprávnění a zaznamenané historie již exponovaná; full reporting není holdout. Full replay má kontinuální účet a není součtem resetovaných foldů.

**Konkrétní základ:** `experiments/r2-20261107-205200z-insert-fair-jump-mm/submission/ifj_submit_r2.py`, SHA-256 `e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`. Lokální přesná kopie: [c-baseline.py](/tmp/ifj-research-20261107-c-baseline.py). Zmrazený kód má 15 příznaků; pracovní `strategy.py` má i rozšířenou 33prvkovou variantu. První odkaz na klíčové aktuální výzkumy: [IFJ: Astra high — masivní paralelní experimenty](t3-thread://v1/mcp:6985a884-900f-4bf2-a760-9bb5a27f36bd), [R2 · graf hypotéz a rychlé informační experimenty](t3-thread://v1/mcp:0f11d3fe-68f4-4e0d-b297-664267eaee8d), [R2 · předvídání skoků a ochrana před volatilitou](t3-thread://v1/mcp:7bd11e09-27ec-439b-8418-4c6304001c1e).

## Co skutečně víme a které předpoklady jsou problematické

1. **Insert je nyní časová zpráva, nikoli stav živé objednávky.** Frozen ř. 199–220 detekují nový číselný ID, ale `_ins` na ř. 341 ukládá jen čas, stranu a cenový mark. `_features` ř. 356–395 zprávu odstraňuje pouze podle 100/500ms okna. ID se nedostane do historie signálu. To je ověřený mechanismus; tvrzení, že je ekonomicky chybný, by zatím bylo hypotézou. Zrušení objednávky může informaci znehodnotit, ale také potvrdit další repricing. Proto nelze bez měření prostě „odebrat mrtvé objednávky“.

2. **Z veřejného zmizení nelze bez dalšího odvodit cancel.** `simulator/simulator.py:294–321` omezuje viditelnost podle vzdálenosti od nejlepší ceny; na ř. 318 je hranice `abs(price-best_price) >= depth` vyloučená. Posun touch může objednávku schovat. Trade obsahuje veřejné `maker_order_id` a objem, takže lze rozlišit doložené vyplnění od nevysvětleného zmizení uvnitř viditelného pásma a od cenzorované absence. Ani nevysvětlené zmizení není burzou potvrzené zrušení. ID objednávky navíc není identita účastníka. „Cancel-replace téhož agenta“ nelze přímo pozorovat.

3. **Fit kontrakt v popisu a implementaci se liší.** IFJ README definuje target od `t+5ms`, ale `tools/fit.py:16–17` skutečně používá `mid(t+H)-mid(t)` a fit `[60,1350-H)`. Frozen koeficienty jsou fixed z prvního prefixu, nikoli HB25 prefix autofit. Opravdový prefix refit už má jiného vlastníka. Nový signál musí mít kontrolu se stejným refitem a stejným targetem; jinak se smíchají dva příspěvky. Latency-adjusted label je samostatná hypotéza, nikoli nenápadná oprava baseline.

4. **Korelace s budoucím midem není obchodovatelná hodnota.** IFJ README: rozšířené 33 features zlepšily korelaci asi o 0.005–0.015, bez vyššího runner PnL; GBM a volatility interactions přeučovaly. `tools/featx.py` už zkoušel jednoduché cancellation counts/volumes, více insert oken a interakce; `insert_groups.py` velikost, vzdálenost a join/improve podskupiny. Přidat další agregovaný cancel count, libovolný horizon nebo GBM není zde nový mechanismus.

5. **88 % signálů bez místa v inventáři není 88 % ztraceného zisku.** Je to podíl callbacků, nikoli nezávislých příležitostí. Dlouhá pozice může už vydělávat na stejném pohybu, který generuje další buy signály. Nutné je ocenit alternativní budoucnost účtu, ne násobit počty signálů hypotetickým fill PnL. Bezplatné pásmo ±100 a penalizace mimo něj navíc neodpovídají obvyklé hladké kvadratické AS risk utility.

6. **Nereaktivní tape neruší závislost fillů na vlastní politice.** Budoucí vnější eventy na nás nereagují, ale vlastní objednávky mění dostupnou frontu, exekuce a inventář. Ghost order nebo fresh-order proxy není obecně kontrafaktuální hodnota zachování skutečné FIFO pozice. Tím se vysvětluje, proč on-policy decision labels mohou být jiný experiment než již neúspěšný statický touch-vs-stepback label.

7. **Ablace částí nejsou aditivní.** Na historické referenci: maker-only 91934, taker-only 105785, společně 171682. Součet izolovaných strategií přesahuje společný výsledek; mají oddělené inventářové trajektorie. Rozdělení PnL podle maker/taker fillů není kauzální oddělení příspěvků. Pro nový model držet exekuci fixed; pro novou exekuci držet predikci fixed.

8. **Rozdílné evidence není vhodné zahladit.** Z uložených `results/stage0.jsonl` až `stage8.jsonl` vychází 845 záznamů: `[2,111,320,26,26,260,21,72,7]`, 837 completed a 8 client errors. Údaj 745 sedí na stages 0–5; README uvádí 1117, což samotných těchto devět ledgerů nedokládá. Uložený selected full je 470459 (`results/check/ifj_selected_full.json`); 469088 patří předchozí frozen variantě. To nejsou nové výnosy tohoto výzkumu ani aktuální serverový žebříček.

## Co už historie pokrývá

| Rodina / důkaz | Důsledek pro nový návrh |
| --- | --- |
| IFJ stages 0–8, desítky parametrů quote/take/risk, naive sniper 36 variant −0.1M až −4.7M | Nedělat další podobný grid nebo jednoduchý jump trigger. |
| Nová IFJ Astra A/B/C: 247 evaluací, nejlepší 172092 / 173101 / 172210, bez promotion | Reachable IOC price, online take margin a timing již nejsou nový směr. SLIP1.5 = 173027 je starý známý výsledek. |
| `r1-20261107-153500z-ceiling-probes/README.md`: ghost rozdíly ≥1 tick jen 0.26 % callbacků; queue bank drahá; lepší R² neznamenalo významný PnL | Generický ghost-mid, větší ladder nebo prostě bohatší fit mají slabou oporu. R1 je mechanistická historie, nikoli R2 benchmark. |
| `r1-20261107-161000z-hb-decision/README.md:75–104`: decision overlay 0/5 fold wins, additive −2.5 až −5 %, gates −22 až −40 % | C4 musí ocenit skutečný aktuální účet a vlastní objednávku; statický fresh touch label neopakovat. |
| `r2-20261107-203000z-toxicity-model/README.md`: TOX-A 45939, TOX-B 69590 proti starému VOL21 75271; offline proxy blízko markoutu, predictor slabý na vybraných own fills | Generic toxicity gate, spread-confounded label a další inventory EMA nejsou doporučené nové experimenty. |
| Yx10 logistic, Yx11 quantile, Yx12 distribution table, Yx29 conditional fair, Yx49 queue-reactive generator | Jsou v katalogu, převážně návrhy/registrace; nelze tvrdit, že všechny byly ekonomicky vyvráceny. C2/C5 se musí odlišit konkrétním kontraktem, ne názvem. |
| Aktivní prefix refit, actual own-order FIFO retention; externí Padias RLS, intensitygate, mechanismstack, passivecalibration | Nepřebírat jejich práci. C1 je život **cizího insertu jako informace**, nikoli držení vlastní FIFO objednávky. C2 je podepsaná podmíněná inovace, nikoli neřízená intenzita eventů. |

Úplný seznam 197 cest a rozsahy vláken jsou v [sources JSON](/tmp/ifj-research-20261107-c-sources.json); původní vytěžené texty v [experiment inventory](/tmp/ifj-research-20261107-c-experiments.json). Historie toxicity byla načtena také v [R2 · model toxicity, flip kontrola a reduce-take (paralelní orchestrace)](t3-thread://v1/mcp:1d73ebb0-3a71-4a6b-8c1f-b383f1f12c87); původní kontext ve [Analyze Lufy’s 450K Strategy](t3-thread://v1/52149e37-c459-4c80-ba9b-c4c81b2a14e9).

## Primární literatura: přečtené mechanismy a hranice přenosu

**S1 — Eisler, Bouchaud, Kockelkoren: The price impact of order book events.** Četl jsem abstract, event correlations, constant-impact model a závěr. Události včetně limit orders a cancellations mají společnou historii a podmíněnou cenovou odezvu; její tvar není univerzální napříč tick režimy. Pro C1/C2 je užitečná rozlišená informační odezva eventů. Není to licence přenést odhad vlastního market impactu do nereaktivní pásky. [Primární PDF](https://www.cfm.com/wp-content/uploads/2022/12/281-2010-the-price-impact-of-order-book-events-market-orders-limit-orders-and-cancellations.pdf).

**S2 — Huang, Lehalle, Rosenbaum: The queue-reactive model.** Četl jsem konstrukci Markovského book modelu, §2.4.5 a potřebu exogenní změny reference. Intenzity závisejí na stavu front včetně protější strany; konstantní reference je jen lokální režim. Přenos: malý stavově podmíněný prediktor, nikoli budování náhradní burzy. Jednotkové/normalizované objemy a aproximace procesu nejsou přesný model zdejšího replay. [Primární PDF](https://arxiv.org/pdf/1312.0563).

**S3 — Wu, Rambaldi, Muzy, Bacry: Queue-reactive Hawkes models for the order flow.** Četl jsem §2, §3.1 a exponenciální kernel formulaci v dodatku. Stav front a historie podepsaných událostí mohou společně vysvětlovat persistenci i mean reversion. Přenos C2: několik rekurentních cross-event stop a jejich inovací. Jejich likelihood není trading objective a druhá varianta bere queue state jako exogenní vstup. Výsledky článku nejsou očekávaným PnL na R2. [Primární PDF](https://arxiv.org/pdf/1901.08938).

**S4 — Dahlström, Hagströmer, Nordén: The determinants of limit order cancellations, Financial Review 59(1), 2024.** Četl jsem úvod, hazard specifikaci §3, výsledky a §5.3. Pozice/fronta, očekávané plnění a ziskovost souvisejí s cancellation hazard; exekuce vyžadují správné zacházení při odhadu. C1 proto odděluje přežití, doložený fill a nepozorovatelný konec. Autoři mají bohatší identitu účastníků a tržní data; my je nesmíme vymýšlet z order ID ani ze zmizení za hranicí view. [Primární článek](https://onlinelibrary.wiley.com/doi/full/10.1111/fire.12363).

**S5 — Eisler, Bouchaud, Kockelkoren: Models for the impact of all order book events.** Četl jsem TIM a HDIM, §3.2–3.3. Rozdíl mezi mechanickým součtem minulých impactů a historií podmíněnou odezvou motivuje C2 a C3: starý mark může být už realizovaný, nebo očekávaný a málo informační. Netvrdím, že jejich propagator lze přímo použít jako cenu našeho vlastního zásahu. Kernel ani mocninný rozpad není přenosná konstanta. [Primární PDF](https://arxiv.org/pdf/1107.3364).

**S6 — Stoikov: The Micro-Price: A High Frequency Estimator of Future Prices.** Samotný SSRN text nebyl dostupný (403); přesněji jsem četl **autorovy primární slidy**, zejména Markov assumptions a transition-matrix konstrukci na snímcích 8–10 a 16–22, a ověřil autorův kód. To není obyčejný volume-weighted mid: cenu odvozuje z očekávaných budoucích přechodů. C5 používá jen krátký konečný horizont; asymptotická stacionarita a dostatek dat zde nejsou prokázané. [Slidy autora](https://www.ma.imperial.ac.uk/~ajacquie/Gatheral60/Slides/Gatheral60%20-%20Stoikov.pdf), [kód autora](https://github.com/sstoikov/microprice).

**S7 — Elmachtoub, Grigas: Smart “Predict, then Optimize”.** Četl jsem SPO+ loss v §3.2 a podmínky populačních výsledků v §4. Loss může respektovat následné rozhodnutí místo minimalizace každé predikční chyby stejně. C4 přebírá tento princip, ne teorém: naše stateful plnění, čekající objednávky a nelineární penalty nejsou pevná feasible set s lineárním objective. Proto nejdřív malý konečný action-value experiment, nikoli neurčitá inverse RL. [Primární PDF](https://optimization-online.org/wp-content/uploads/2018/12/6398.pdf).

**S8 — Passerini, Vázquez: Optimal Trading with Alpha Predictors.** Četl jsem úvod a HJB/cost formulaci. Pokračovací hodnota alpha a inventáře může vytvářet zóny čekání, pasivity a agrese. C4 je přenos principu: hodnota místa v inventáři je stavová. Kvadratický impact/risk z článku do soutěže nepatří bez důkazu; zde použít skutečný PnL, poplatky/penalty a latenci. [Primární PDF](https://arxiv.org/pdf/1501.03756).

**S9 — Becker, Cheridito, Jentzen: Deep Optimal Stopping, JMLR 2019.** Četl jsem konstrukci stopping rule a pokračovací hodnoty, včetně §2.1. Pro C4/C5 je užitečná otázka „realizovat teď, nebo čekat na další událost“. Článek předpokládá simulovatelný zákon a mnoho trénovacích trajektorií. Jedna historická páska a CPU limit nedávají důvod kopírovat neuronový solver; malá tabulka/regrese je podstatně přiměřenější. [Primární PDF](https://jmlr.csail.mit.edu/papers/volume20/18-232/18-232.pdf).

**S10 — Meinshausen: Quantile Regression Forests, JMLR 2006.** Četl jsem motivaci podmíněného rozdělení a konstrukci vážené CDF v §3. Pro C5 je relevantní rozdíl mezi stejným průměrem a jinou pravděpodobností přeskočení diskrétní trading hranice. Forest zde nenavrhuji; malé vyhlazené tabulky jsou levnější. IID teorie ani náhodná OOB validace nenahrazují forward-only test, a rozdělení midu není rozdělení vlastního fill PnL. [Primární PDF](https://www.jmlr.org/papers/volume7/meinshausen06a/meinshausen06a.pdf).

## TOP 5 nových návrhů

Společný kontrakt: R2 hash `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, train `[67,3600000000)` µs, pět expanding folds, initial fraction 0.375, oddělené resetované účty. Fit pouze na minulém prefixu, včetně maturace labelu před jeho koncem. Příznaky pouze z veřejného snapshot/trades callbacku, žádná introspekce simulátoru v odevzdávané strategii. Žádný model přes raw participant ID. Parametry experimentu zapsat před měřením; neodvozovat je zpětně z výsledku tohoto reportu.

| Pořadí | Mechanismus | Co se mění | Proč je možnost +30k aspoň věcně myslitelná |
| --- | --- | --- | --- |
| C1 | Život insertu podmíněný jeho cenovou informací | Forecast residual, exekuce fixed | Míří přímo na informační osu, jejíž odstranění historicky stálo 56455 WF. To není odhad obnovitelného zisku. |
| C2 | Podepsaná podmíněná inovace event flow | Forecast residual, exekuce fixed | Může odstranit očekávané echo a najít jiné signály než stávající průměr insertů. Nejde jen o posun prahu. |
| C3 | Aktuálně nevyčerpaná cena konsenzu insertů | Forecast residual, exekuce fixed | Může omezit opakované obchodování již realizované zprávy a oddělit společný repricing od změny spreadu. |
| C4 | Hodnota dalšího držení inventáře / čekání | Execution decision, forecast fixed | Může změnit použití vzácného místa ±100. Prostor existuje jen tehdy, pokud jsou současná rozhodnutí skutečně suboptimální. |
| C5 | Distribuce prvního cenového eventu a timeoutu | Forecast/decision value, oddělené ablace | Může lépe rozlišit tick threshold a latenci v rychlém a pomalém trhu než pevný 0.5s průměr. |

Žádný článek ani dosavadní diagnostika nedokazují velikost +30k. Při historickém objemu reference 509057 lots by +30k odpovídalo asi **0.05893 tick/lot**, kdyby objem a ostatní podmínky zůstaly stejné. Je to pouze účetní měřítko, nikoli prognóza. +30k nad 175k je přibližně 17 %, tedy podstatná změna, ne kosmetická optimalizace.

**C1 — život insertu jako dodatečná informace; doporučený první experiment.**

- **Hypotéza a mechanismus:** stejný insert mark má jiný residual markout podle toho, zda objednávka zůstala, byla doloženě vyplněna, nevysvětleně zmizela uvnitř view, nebo byla cenzorovaná. Ponechat původní 15 features a přidat malou korekci; znaménko „zmizení“ se musí naučit z prefixu. Opora S1/S4/S5.
- **Codepoint:** frozen insert detektor ř. 199–220, `_ins:341`, `_features:356–395`; veřejné trades/snapshot v hlavním callbacku. Nová malá ID mapa/deque uchová cenu, stranu, čas, poslední objem a pozorovatelnou třídu. Nedotýkat se `_side`, pending cancels, take prahů ani quote retention.
- **Novost proti historii:** cancel count sám je ve `featx.py`; zde jde o interakci **cenového marku konkrétního nedávného insertu a jeho pozdějšího osudu**, včetně right-censoring. Active FIFO se týká vlastních objednávek, C1 cizí informace. Prefix refit je matched control, ne vydávaný objev.
- **Nejlevnější test:** bez strategiových obchodů v jednom feature passu rozdělit residual `y-base_prediction` podle těchto tříd, současně podle stáří, strany a hrubého mark binu. Fit malou ridge korekci pouze na prefixu. Nejdřív zkontrolovat počty a podporu buněk; neinterpretovat vzácné čisté fills jako stabilní pattern.
- **Negative control:** stejný počet nových features, ale status nahrazený prefixovým očekáváním podle věku/strany, bez skutečného dalšího osudu; dále disabled path bitově shodný s baseline. To odděluje lifecycle informaci od pouhé změny rozkladu věku a refitu.
- **Stop/promotion:** bez stabilního podmíněného residual rozdílu a forward zlepšení v pozdních foldech stop před ekonomickým během. Konkrétní globální brány níže. Nemazat inserty podle výsledku jednoho okna a neotvírat grid TTL.
- **Budget/rizika:** O(počitelných snapshot změn) nad současným scanem, několik součtů a dot product; fixed 500ms aktivní historie, bounded ID mapa, memory overflow → přesný baseline fallback + čítač v offline harness. Zdroj nedokazuje, že cancellation je špatná zpráva. View boundary, partial fills, reappearance a pořadí callbacks jsou hlavní technická rizika.

**C2 — podepsaná překvapivá odezva flow, nikoli další intensity gate.**

- **Hypotéza a mechanismus:** přírůstek bid/ask insertů či zmizení po stejné sekvenci událostí není stejně informační jako neočekávaný event. Oddělit očekávanou část toku od inovace; predikovat budoucí posun pomocí podepsaného překvapení. Opora S1/S2/S3/S5. Nepotřebujeme fit plného Hawkes procesu.
- **Codepoint/harness:** veřejný event-diff vedle ř. 199–220 a trade-flow aktualizace před `_features`; šest tříd insert bid/ask, observed non-fill disappearance bid/ask, trade buy/sell, cenzorovanou absenci do cancels nezahrnovat. Dvě předem fixované stopy 50/500ms. Prefix fit Poisson/regularized linear rate z coarse spread/imbalance a stop; potom reziduální signed counts a malá ridge alpha korekce. Žádné generování nové pásky.
- **Novost:** původní IFJ má jednoduché flow sumy a cancellation aggregates; intensitygate řeší aktivitu. C2 testuje **cross-history a znaménko neočekávané události při stejném aktuálním book state**. Nutno nejdřív porovnat konkrétní externí Padias implementaci, kterou jsem na serveru neověřil; je-li totožná, směr sloučit či vyřadit.
- **Levný test/control:** v jednom prefix-fit/forward feature passu porovnat baseline+raw event counts se stejně velkou baseline+innovations. Negativní kontrola ponechá absolutní intenzitu a odstraní směrové znaménko/cross-history. Kontrola parametrů brání tomu, aby vítězila jen vyšší kapacita.
- **Stop/promotion:** lepší event likelihood bez lepšího forward decision score nestačí. Pokud innovations nepřidají nic nad raw counts nebo signless control ve dvou posledních foldech, stop. Při průchodu pouze jeden fixed-ekonomický kandidát, globální brány níže.
- **Budget/rizika:** přibližně desítky rekurentních floatů, inference O(1) na event plus stávající scan; fit šest malých regresí, žádné n² historie. Jednotky objemu, režim jumpů a chybná rekonstrukce cancellation mohou vytvořit falešné překvapení. Model přenosu cen z literatury zde používat jako predikční inspiraci, ne kauzální vlastní impact.

**C3 — cenový konsenzus insertů ukotvený k aktuálnímu midu.**

- **Hypotéza a mechanismus:** původní mark `p_insert-mid_at_arrival` zůstává v okně, i když část implied repricing už nastala. Vytvořit dvě oddělené veličiny: společnou latentní cenovou kotvu bid/ask insertů a jejich vzájemný rozpor. Residual je kotva minus **současný** mid; side bias se odhadne pouze na prefixu. Opora S1/S5/S6. Článek nedokazuje, že vložená cena je férová hodnota; to je zde testovaná hypotéza.
- **Codepoint:** uložit absolutní cenu/mid při `_ins:341`; přidat 4 příznaky pro dvě stávající okna, consensus residual a bid/ask disagreement; původní model zachovat. Stávající `dm100/dm1s` už část rozdílu zachycuje, takže novost je konkrétní vyvážený konsenzus a jeho interakce s dokončeným repricingem, ne pouhé přejmenování returnu.
- **Levný test/control:** podmínit na stejný stávající pred a minulý return a zkontrolovat remaining markout podle nové kotvy. Negativní kontrola stejný počet features s anchor frozen v době příchodu; druhá kontrola lineární span původních 15 features. Pokud nová feature leží fakticky v tomto span, vyřadit ji před fit sweepem.
- **Stop/promotion:** bez residual signálu po odregresování původních features stop. Při průchodu jeden residual fit se stejnou exekucí a globálními branami. C1 a C3 mohou být komplementární, ale první testy nesmí kombinovat oba; jinak nelze přičíst efekt.
- **Budget/rizika:** O(1) součty stejného okna, 4 koeficienty; žádný Kalman/particle filter nutný. Repricing širšího spreadu může vypadat jako pohyb latentní ceny. EMA side bias může sama driftovat. Nesmí vzniknout další skrytý hyperparametrický search.

**C4 — malá policy pro hodnotu čekání a místa v inventáři.**

- **Hypotéza a mechanismus:** stejné okamžité alpha nemusí ospravedlnit stejnou akci, pokud obsazení ±100 blokuje brzy lepší příležitost. Učit rozdíl hodnot `hold / baseline action / bounded reduction` ve skutečném účetním stavu. Opora S7/S8/S9. To je nejpřímější reward-aware směr, ale má nejdražší korektní label.
- **Codepoint/harness:** decision point před `_take` a fair-value quoting, predikce a FIFO policy fixed. Offline label musí vzniknout z přesného fork/reset harnessu se skutečnými vlastními open/pending orders a identickou budoucí páskou, následně návrat k baseline policy. Není dovoleno předstírat tento fork pomocí fresh ghost order; chybí-li věrný fork, nezačínat fitting.
- **Novost:** dřívější HB decision se ptal na fresh touch vs stepback, ne na continuation value skutečného účtu. Plošná inventory skew/EMA/reduce gate už má negativní výsledky. C4 se omezuje na 2–3 diskrétní alternativy v několika stavech inventáře a forecast duration, bez RL s tisíci parametry.
- **Levný první test/control:** nejdřív pouze syntetické dva/tři známé event scénáře dokazující parity při stejné akci a závislost hodnoty na FIFO/inventory. Ekonomické kontrafaktuální clips teprve po výběru parentem. Negativní kontrola policy bez inventory state a label s permutovanou akcí uvnitř přípustných action sets; nesmí porazit baseline konzistentně.
- **Stop/promotion:** pokud on-policy action-value separation není větší než přirozená chyba krátkého terminal mark, nebo výsledek závisí na arbitrární liquidation hranici, stop. Úspěch musí projít celým WF se stejným forecastem; pouze účetní replay nových fills je důkaz execution contribution.
- **Budget/rizika:** inference malá 3-action tabulka/regrese, jeden soubor. Offline label generation může být násobně dražší než C1/C2 a 0.5s horizon podhodnotit held alpha. Řadím až čtvrtý. Článek o deep stopping není důvod k GPU nebo neural RL.

**C5 — konečný event horizon s competing risks a timeoutem.**

- **Hypotéza a mechanismus:** při integer ticks a 5ms latency může být podstatné, zda nejbližší cenový event nastane správným směrem ještě v dosažitelném čase, nikoli jen průměrný posun za 0.5s. Odhadnout pravděpodobnost prvního pohybu +1/−1 tick a timeoutu, případně druhého pohybu jako předem oddělený navazující experiment. Opora S2/S6/S9/S10.
- **Codepoint/harness:** feature recorder a `tools/fit.py` label adapter; snapshot v t, první **realizovatelný** event po t+5ms, timeout t+500ms. Události před latency se nesmí učit jako dostupná exekuce. Hrubé bins spread/imbalance/insert consensus; prefix smoothing, žádný anonymní velký forest. Převod na take edge musí zahrnout aktuální dostupnou cenu a nesmí vydávat mid hit za guaranteed fill.
- **Novost:** jiné wall-clock horizon koeficienty a generic logistic/quantile již mají historii či registraci. Zde jsou label definice, latency, competing direction a timeout jeden konkrétní kontrakt. Není to AS fair-price transform ani prostý volume-weighted microprice; NIMP variantu neopakovat.
- **Levný test/control:** porovnat forward log/Brier score a calibration s table používající stejné features pro pevný 0.5s label; negativní kontrola odstraní event-time informaci při zachování směrů a celkových počtů. Sparse bins sloučit jen podle předem daného prefixového min-count, nikoli podle test PnL.
- **Stop/promotion:** bez kalibrace pozdních foldů a zlepšení score v callbackech relevantních pro akci stop. Nejprve mapping do fixed execution policy; teprve případný druhý experiment mění action threshold. Jinak smícháme model a exekuci.
- **Budget/rizika:** desítky/stovky vyhlazených buněk, bounded tabulka, inference O(1). Jump může přeskočit více ticků a měnit payoff; direction accuracy sama nestačí. Stoikovův nekonečný horizont a stacionární transition matrix nejsou u krátké nestacionární R2 automaticky vhodné.

## Přesný předregistrovatelný experiment C1

**Jednotka změny:** pouze nový forecast residual z pozorovaného osudu insertu. Název například `r2-ifj-insert-lifecycle-residual`; není zatím zaregistrován a v této read-only práci nebyl spuštěn. Parent nejdřív zvolí mechanismus a připne actual current winner SHA, data hash a účtovací protokol. Vztah k e5e5 baseline zachovat v chainu.

**A. Kontrakt eventů.** Zachovat původní numeric-ID insert detector, včetně fallbacku, aby nový pokus nezávisle neměnil definici insertu. Po každém veřejném callbacku aktualizovat nedávné ID: visible, observed fully filled, unexplained inside-view disappearance, visibility censored. Částečný fill odečítat jen podle veřejně pozorovaného maker trade; zbytek bez view není automaticky fill ani cancel. Absence za 20tick hranicí, přesná hranice a prázdná strana jsou censored. Reappearance nesmí vytvořit nový insert. Pro pravidla závislá na best price použít **skutečný snapshot anchor simulátoru**, nikoli svévolný market-only anchor; vlastní order může změnit hranici view. Stav známý v callbacku t smí ovlivnit features t, nic z pozdějšího callbacku.

**B. Minimální features.** Původní 15prvkový vektor nechat byte-equivalent. Pro každou stranu a stávající okno 100/500ms přidat dva normalizované součty původních cenových marků: doloženě filled a unexplained inside-view disappeared. Celkem **8 nových features**. Denominátor je stejný počet původních insertů, ne počet přeživších; baseline mean zůstane zachovaný. Visible/censored informaci zachycuje zbytek a samostatné coverage counts pouze diagnosticky. Tím se nemění implicitní velikost signálu prostým přepočtem survivor denominatoru. Side centering musí mít stejnou kauzální definici jako baseline. Age-only control vytvoří stejné osmice pomocí očekávané prefixové pravděpodobnosti statusu podle strany a pevných age bins [0,25), [25,100), [100,500) ms.

**C. Fit a protiúnikový kontrakt.** OLS/ridge residual fit na stejných callback features jako strategie, sample na prvním veřejném callbacku každého nového 10ms intervalu; nevytvářet interpolované callbacky. Použít fixed 500ms target **shodný s matched baseline**, tedy nejprve `mid(t+500ms)-mid(t)`, nikoli tajně latency-adjusted verzi. Label musí celý ležet v trénovacím prefixu; posledních 500ms prefixu se neučí. Standardizaci, event age baselines i regularizaci určit jen prefixem. Jedna ridge penalizace λ=0.001 v objective mean squared residual error + λ·||β||² na prefixově standardizovaných residual features; intercept bez penalizace, nulovou variance feature vynechat. Žádné hledání podle scored folds. Prefix refit 15 features je samostatný matched control od již aktivního vlastníka. Latency-adjusted executable markout zaznamenat jen jako doplňkovou diagnostiku.

**D. Nejlevnější stop gate před PnL.** Jeden market-only feature pass, potom pět prefix fitů nad uloženým recordem, bez strategie a účetnictví. Reportovat coverage/lifecycle counts, residual conditional means, forward squared error a frozen-action opportunity score zvlášť. Předem konzervativní pravidlo: residual model musí snížit forward SSE ve ≥4/5 folds a v obou posledních, nesmí být horší než age-only control v aggregate SSE; alespoň jeden pooled lifecycle kontrast musí mít Bonferroni 97.5% interval nezahrnující nulu při 60s block bootstrapu (1000 resamples, seed 611); dva předem určené kontrasty jsou filled versus visible a disappeared versus visible, agregované přes strany po znaménkové orientaci. Bootstrapping jedné pásky není důkaz generalizace. Při nesplnění **stop, žádný TTL/regularization grid**. Tento gate může odmítnout některý čistě decision-aware přínos; je zvolen kvůli rozpočtu a oddělení modelového příspěvku.

**E. Technické ověření před ekonomickým během.** Proportionate feature-verification: L0 kontrola zdroje/kontraktu; L1 syntetické feature příklady; L2 prefix/metamorphic vlastnosti. Disabled branch musí vracet stejné orders a prediction trace jako matched baseline. Testy: žádný rozdíl prefixu po změně budoucí pásky; přesná expiry 100/500ms; viditelný/neviditelný return stejného ID; boundary20; partial/full fill; prázdná strana; rozlišení own/market ID; centering při změně typ EMA; non-numeric ID fallback; overflow fallback; side reflection pro **novou feature transformaci**, nikoli tvrzení symetrie nesymetrických frozen koeficientů. Při dotyku engine/harness navíc native/reference parity. Pending cancels a risk kód se tímto experimentem nemění.

**F. Ekonomický plán až po výběru parentem a průchodu D/E.** Tři logické podmínky: aktuální winner B0, stejný prefix refit bez lifecycle B1, stejný refit + C1 B2; age-only kontrolu B3 ekonomicky měřit jen když B2 porazí B1. B1 lze sdílet s vlastníkem prefix refitu, ne znovu objevit. Vše stejný expanding plan bez `--split`, s resetovanými účty; žádný full API běh a žádná submission. Standardní lokální běhy případně native až po ověření aktivního backendu a jeho stávajících prerequisites; tento report žádný native build ani službu nespouštěl.

**G. Rozhodovací pravidla.** Cíl +30000 WF proti **ověřenému aktuálnímu B0** musí být dosažen měřením, ne extrapolací ze score. Pro případnou menší komponentu: aggregate ≥+2 %, ≥4/5 paired fold wins, nejhorší paired delta ≥−1000, penalty ≤baseline+250, sampled drawdown ≤1.25×baseline; navíc pozitivní delta B2−B1, aby šlo o lifecycle contribution. Splnění menšího kritéria není splnění cíle +30k a neautorizuje submission. Pokud první B2 nedá ani +1 % a nejvýše 2/5 fold wins, uzavřít bez následného gridu. Mezilehlý výsledek může parent označit pouze za kandidáta k nezávislé potvrzovací analýze, ne za promotion.

**H. Budget.** Inference: stávající scan veřejného snapshotu + recent-ID lookup a osm akumulátorů; ideálně události expirují přes deque. Model několik desítek čísel, žádné per-tick pandas, OS/filesystem ani introspekce v strategii. Při 10ms sample za 3600s jde nejvýše o 360k řádků; samotná float64 matice 23 features je přibližně 66MB bez overheadu, takže offline fit se vejde i s několika dalšími poli pod 2GB při disciplinovaném uložení. Skutečný runtime/memory musí být změřen, nyní není doložen. Submission musí zachovat one-file/allowed-libraries, integer prices, 5ms latency/FIFO, ±100 free inventory a limit 1CPU/2GB/15min. Nepoužívat dynamickou práci s diskem ani import diagnostického modulu do submission.

## Hotová levná diagnostika a její skutečný výsledek

Spustil jsem [diagnostický nástroj](/tmp/ifj-research-20261107-c-diagnostic.py) nad přesnými frozen bytes; [JSON výsledek](/tmp/ifj-research-20261107-c-diagnostic.json).

```
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. .venv/bin/python /tmp/ifj-research-20261107-c-diagnostic.py
```

Spouštět z `/home/dev/projects/personal/qminers-templated`; potřebuje zdejší veřejné simulator model dataclasses a uloženou přesnou `/tmp` kopii. Diagnostika není soutěžní strategie a může proto ověřit source hash pomocí git/importlib. Tyto importy do submission nepatří.

Syntetická kniha má bid99/ask101, v 10ms přichází hlubší bid97. Ve 20ms srovnávám dvě stejné veřejné historie lišící se jen jeho přetrváním/zmizením. **Celý 15prvkový vektor i forecast jsou identické**; čtyři insert features v obou větvích `[-1.929614,0,-1.929614,0]`, predikce `−1.153947116965772`. V 110ms zmizí pouze příspěvek 100ms okna, v 510ms i 500ms okna. Dále prošlo sedm příkladů klasifikace viditelnosti/plnění včetně přesné depth boundary. Doplňkový syntetický příklad ukazuje, že stejné původní marks `[2,2]` mohou znamenat remaining anchor residuals `[3,1]` po rozdílném již realizovaném pohybu midu.

Všechny uvedené assertions **PASS**, naměřený běh přibližně **0.007 s**. Tento čas je jen trvání malého syntetického skriptu, ne throughput strategie. Výsledek dokládá skutečné nerozlišení lifecycle ve frozen zdroji a proveditelný veřejný kontrakt některých tříd. **Nedokládá ekonomickou škodu, PnL zlepšení, matching-engine parity ani správnost kompletního produkčního lifecycle trackeru.** Sedmitřídní scratch classifier je ilustrace; production tracker musí řešit kumulativní fill accounting, návraty do view a own-order posun hranice.

**Předání parentovi:** rozhodnout C1 versus C2 podle nezávislosti od ostatních dvou výzkumníků, převzít skutečný current baseline od agenta A a s vlastníkem prefix refitu sjednotit B1. Největší nevědomost není další vhodný threshold; je to, zda život konkrétní cenové zprávy a její očekávanost nesou obchodovatelnou residual informaci. První data, která mají tuto hypotézu vyvrátit, jsou levné forward features a jejich kontrast vůči age-only/raw-count controls. Teprve poté jeden předregistrovaný ekonomický kandidát.

## Příloha: přesný rozsah 24 vláken

Tabulka níže je automaticky připojená ze skutečných přečtených výřezů. Min/max pozice neznamená, že byly vráceny všechny mezilehlé zprávy. Podrobné seznamy pozic a 197 experimentálních cest jsou ve sources JSON.

| Vlákno | Vrácené tail zprávy: počet; pozice | Dodatečné hlubší čtení |
| --- | --- | --- |
| [IFJ: Astra high — masivní paralelní experimenty](t3-thread://v1/mcp:6985a884-900f-4bf2-a760-9bb5a27f36bd) | 4; 171–216 | 18 zpráv; 2–145 |
| [R2 · graf hypotéz a rychlé informační experimenty](t3-thread://v1/mcp:0f11d3fe-68f4-4e0d-b297-664267eaee8d) | 1; 1024–1024 | 18 zpráv; 857–987 |
| [Find Qminers PnL Improvements](t3-thread://v1/90c8ca81-6caa-4b2c-90f4-d0e645b87884) | 7; 44–95 | — |
| [R2 · předvídání skoků a ochrana před volatilitou](t3-thread://v1/mcp:7bd11e09-27ec-439b-8418-4c6304001c1e) | 8; 250–312 | — |
| [Analyze Lufy’s 450K Strategy](t3-thread://v1/52149e37-c459-4c80-ba9b-c4c81b2a14e9) | 9; 138–203 | 18 zpráv; 2–182 |
| [Reduce Long Research Thread Token Use](t3-thread://v1/31f467b9-9a1f-4000-800e-d10dcaa55f4c) | 8; 366–426 | — |
| [Route Experiments to Luffy’s Runner](t3-thread://v1/08bb3c37-fcff-4234-99af-1a1277068af4) | 9; 120–181 | — |
| [R2 · přeladění Lufyho HB5-vol na celé veřejné pásce](t3-thread://v1/mcp:aa02d689-046f-43ca-8e16-5f52123a3860) | 6; 281–348 | — |
| [Analyze Experiments for Volatility Risks](t3-thread://v1/d53f0c67-5b16-46be-96ac-2e59209f5b4b) | 8; 193–254 | 18 zpráv; 2–228 |
| [Review Quant Strategy Optimization](t3-thread://v1/2caa5d6f-ae03-4927-bb6a-2399eadb3f22) | 5; 219–282 | — |
| [Assess Full Round 2 Training](t3-thread://v1/5e0f2ebd-598d-4dec-b482-254e6777a61b) | 6; 123–179 | — |
| [Analyze Why HB5 Lost to Dvojka](t3-thread://v1/048da0e5-a4ce-4cb5-b4ae-4fe14b739968) | 19; 214–281 | — |
| [Opravit havárii v tomto vlákně](t3-thread://v1/cd8bc6ee-4783-4ffd-9067-021810e56043) | 3; 2–18 | — |
| [R2 · model toxicity, flip kontrola a reduce-take (paralelní orchestrace)](t3-thread://v1/mcp:1d73ebb0-3a71-4a6b-8c1f-b383f1f12c87) | 6; 272–319 | 18 zpráv; 82–198 |
| [Přepnout spadlá vlákna na Sol 6.1](t3-thread://v1/5764cc5c-767c-4581-95e6-74f8e1cad97d) | 3; 2–39 | — |
| [Analýza market capů v R2](t3-thread://v1/a64fbff8-41c2-43d3-a2f7-a9a49cd947b1) | 8; 171–238 | 15 zpráv; 135–238 |
| [Find Backtest Evaluation Bottlenecks](t3-thread://v1/f2554660-bdef-45cb-8a0b-1e6209be13f6) | 12; 362–419 | — |
| [Adopt Dashboard for Round 2 Forward Eval](t3-thread://v1/1a8cc83e-9369-4100-a48c-3666f99ce70c) | 14; 9–76 | — |
| [Agentic Trading Chart Time Series](t3-thread://v1/bfb05ba1-db98-449f-b994-878b910cc993) | 8; 15–82 | — |
| [Prepare for Round Two](t3-thread://v1/47251118-ca08-412e-af2f-797ad82860b1) | 4; 603–657 | — |
| [Compare Walk Forward Evaluation Methods](t3-thread://v1/2e2b0117-4382-4264-9666-0b6e04b027a8) | 9; 72–139 | — |
| [Explain Scope and Parallelization](t3-thread://v1/8d3beaae-1233-482b-9b86-5d57450a938f) | 3; 2–10 | — |
| [Round 2 · aktuální stav a další postup](t3-thread://v1/f68e7255-c578-40fc-b50a-a7ac12029afa) | 16; 566–628 | — |
| [Fetch Main for New Dataset](t3-thread://v1/1d13d42e-fde7-4374-aad3-ebe9bea0e37a) | 13; 37–95 | — |
