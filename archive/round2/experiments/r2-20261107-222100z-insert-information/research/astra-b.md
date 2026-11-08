# Výzkum B: obchodní problém, realizovatelná hodnota akcí a endogenní pozorování

Autor: výzkumný agent B, **gpt-6-astra / high**, 7. 11. 2026. Žádný další agent, nový ekonomický backtest, sweep, full API ani submission. Nové soubory pouze `/tmp`; repozitáře čteny bez fetch/switch/stash. Historická čísla níže nejsou nový výsledek ani potvrzení současného vítěze.

**Doporučení parentovi:** vybrat jeden omezený experiment s **párovou hodnotou marginálního risk-increasing příkazu při pokračování IFJ**. Nejprve ověřit, zda se dá předpovědět rozdíl mezi dvěma konkrétními akcemi na skutečné společné knize. Nepřidávat další grid cen, marží, cooldownů, limitů či take-profitů. Druhý, levnější nezávislý směr je informace o životním cyklu konkrétních insertů, včetně přecentrování jejich absolutních cen; samotné uchování informace po zmizení objednávky už IFJ dělá.

**Nové doložené poznatky:**

- V syntetickém testu obou skutečných enginů jediný vlastní IOC změní následný čistě market/market obchod z objemu 1 na 0. Tržní vstupní páska je fixní, ale knihy, filly a veřejně pozorované market obchody jsou závislé na našich akcích. Filtr `owner != user` není konstrukce neovlivněného trhu.
- IFJ drží insertový signál po zmizení objednávky beze změny do časové expirace. „Začít signál držet“ by byl duplicitní návrh; nový je rozdíl mezi stále živou, zobchodovanou, zrušenou a pouze přestávající být viditelnou objednávkou.
- Na existující train cache je mezi rozhodnutím a 5ms aktivací medián 2 platných snapshotů, ale mid se změní jen v 1,774 % vzorků. Oprava začátku 0,5s labelu o latenci mění znaménko jen v 0,662 %. Prosté posunutí labelu není doložený plošný bottleneck.
- Historická penalta 250 znamená 25 ms překročení při sazbě 10 000/s. Odstranění samotné položky pokuty nemůže dodat 30k. Medián |inventory|=100 ve všech foldech nedokazuje pomalý obrat pozice.
- Na historických 509 057 zobchodovaných lotech odpovídá 30k zlepšení asi **0,05893 ticku na lot**, při nezměněném objemu. To je měřítko cíle, nikoliv odhad dosažitelného zisku.

## 1. Evidence, identita a rozsah

Při preflightu root `/home/dev/projects/personal/qminers-templated`, větev `main`, HEAD `7d74182042d469fde1335ca9f2fe4e758c88bc63`, 245 dirty položek; lokální origin/main nebyl čerstvostně ověřován. Obsah novější větve jsem četl přes `git show`/`git ls-tree`, primárně na **`5982cb369e4b26884bc3734577360d6119218281`**, a z explicitních read-only worktree. Samotný adresář starého rootu tedy nebyl autoritou pro výzkumný stav.

Auditovaný zmrazený IFJ: `experiments/r2-20261107-205200z-insert-fair-jump-mm/submission/ifj_submit_r2.py`, SHA256 **`e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`**. Jeho doložená historická reference je 171 682 WF, foldy 31 793 / 51 006 / 40 462 / 23 242 / 25 179, penalta 250. Původní full 469 088 je jiný účetní experiment než součet resetovaných foldů. Známý SLIP1.5 má historicky 173 027; není zde nově objeven. Zprávu uživatele o ~175k má ověřit agent A proti živé identitě strategie, plánu a receipts. **171 682 neoznačuji za current winner.**

Nová datová analýza používá pouze R2 train `[67, 3 600 000 000)` µs, dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Pět expanding foldů, initial 0.375, je vývojový benchmark opakovaně použitý k selekci. Celá veřejná R2 už byla uživatelem otevřena a není skrytým holdoutem; zde jsem její novou ekonomiku neměřil.

Přečteny AGENTS, briefing, market-experiment, feature-verification a workspace-preflight. Nová diagnostika není retained harness: nevzniká persistentní verification target ani model v repozitáři.

**Reprodukce skutečně provedené diagnostiky:**

```bash
cd /home/dev/projects/personal/qminers-templated
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/ifj-research-20261107-b-diagnostic.py
```

Výstup: [evidence JSON](/tmp/ifj-research-20261107-b-evidence.json). [Skript](/tmp/ifj-research-20261107-b-diagnostic.py) kontroluje hash strategie, shodu Python engine/model/native loader zdrojů s uloženým commitem a aktivní `simulator._engine_native`. Python reference běží v odděleném procesu s `QMINERS_PYTHON=1`, včetně kontroly Python knihy a modelů; samotný alias `PythonExchangeSimulator` v native procesu by nebyl čistou referencí. Skript proběhl úspěšně během několika sekund. Tato doba není benchmark výkonu. Používá existující cache a receipts, plus pět syntetických řádků; neobchoduje nově ekonomickou R2 pásku.

## 2. Audit skutečného kontraktu

Následující řádky odkazují na uložené byte-identické kopie zdrojů z uvedeného commitu. Usnadňují review i při změně pracovních větví.

| Oblast | Pozorované chování | Důsledek |
|---|---|---|
| Signál | [IFJ:155](/tmp/ifj-research-20261107-b-source/ifj_submit_r2.py:155), detektor nového viditelného ID a numerického maxima kolem 199; cena insertu minus **předchozí** mid, clipping ±10 | Viditelný nový ID není zaručeně skutečně právě vložený účastník; identita účastníka chybí. |
| Paměť insertů | [IFJ:338](/tmp/ifj-research-20261107-b-source/ifj_submit_r2.py:338), expirace [356](/tmp/ifj-research-20261107-b-source/ifj_submit_r2.py:356) podle času, bez vazby na následný život konkrétního ID | Informace zůstává po zrušení/fillu. Historické odchylky od různých midů se průměrují, místo přecentrování všech absolutních cen vůči aktuálnímu midu. |
| Trénink | [fit.py:11](/tmp/ifj-research-20261107-b-source/fit.py:11): asof mid, `y=mid(t+H)-mid(t)`, `t>=60s`, label přísně před fit_end; původní H=0.5s a fit_end=1350s | Model odhaduje nepodmíněný cenový pohyb na přibližně 50ms vzorcích, nikoliv hodnotu konkrétní realizované akce. Původní koeficienty jsou FIXED, ne HB25 prefix autofit. |
| Rozhodnutí | [IFJ:268](/tmp/ifj-research-20261107-b-source/ifj_submit_r2.py:268): IOC podle predikce proti půlspreadu+marži; [291](/tmp/ifj-research-20261107-b-source/ifj_submit_r2.py:291): maker fair=mid+0.6pred, pull/gate | Tentýž skalární forecast se používá pro různé podmínky fillu, cenové náklady a životnosti pozice. |
| Velikost/kapacita | [IFJ:527](/tmp/ifj-research-20261107-b-source/ifj_submit_r2.py:527): ruší vlastní stejnostranné quotes, bere prostor k ±100, max take200 | Srovnává statický forecast s nákladem vstupu; explicitní marginální hodnota budoucího využití kapacity chybí. Její přínos je hypotéza. |
| Cancel pending | [IFJ:479](/tmp/ifj-research-20261107-b-source/ifj_submit_r2.py:479), 498, 533, 588 vynechávají state2 | Prostor se v lokálním účetnictví uvolňuje před potvrzením cancelu, přestože engine objednávku do aktivace cancelu může plnit. Reportové tvrzení „pending cancels count as live“ neplatí doslova pro tento zdroj. |
| Časová osa | [simulator.py:793](/tmp/ifj-research-20261107-b-source/simulator.py:793): před každou market událostí aktivuje splatné vlastní akce, potom market událost a veřejný callback; [967](/tmp/ifj-research-20261107-b-source/simulator.py:967) aktivace | Na přesné shodě času má vlastní aktivace přednost před market řádkem. Label aktivační knihy musí používat stav přísně před tímto řádkem. |
| Matching/private | [simulator.py:1165](/tmp/ifj-research-20261107-b-source/simulator.py:1165), [1235](/tmp/ifj-research-20261107-b-source/simulator.py:1235): price-time FIFO, cash/inventory a private callback během matching | Privátní fill probíhá před následujícím public callbackem. `last_pred` v privátním handleru není automaticky predikce uložená při odeslání daného orderu. |
| Public API | [models.py](/tmp/ifj-research-20261107-b-source/models.py), [strategy.py](/tmp/ifj-research-20261107-b-source/strategy.py), [simulator.py:294](/tmp/ifj-research-20261107-b-source/simulator.py:294) | Veřejné jednotlivé viditelné objednávky mají cenu, množství, side, ID a owner, ne strategii/identitu market účastníka. Hloubka je v tickové vzdálenosti od nejlepší ceny, ne dvacet objednávek. Vlastní cena může změnit kotvu viditelného okna. |
| Invalidní book | [IFJ:221](/tmp/ifj-research-20261107-b-source/ifj_submit_r2.py:221) early return při prázdné/crossed knize před zpracováním trades | Některé transakční informace se do flow nemusí dostat. Není zde kvantifikováno; neoznačovat automaticky za významnou ztrátu. |
| Penalty | [simulator.py:1321](/tmp/ifj-research-20261107-b-source/simulator.py:1321) | Skutečná časová penalta za |inventory| nad soft limitem; hard potential limit je jiný kontrakt. |
| Terminal objective | [simulator.py:1365](/tmp/ifj-research-20261107-b-source/simulator.py:1365) | Ocenění prochází celou protistrannou market knihou, vylučuje vlastní orders a zbytek oceňuje poslední swept cenou, případně posledním tradem při prázdné knize. Není to mid, skutečný obchod ani nutně plně proveditelná likvidace. |
| Konec okna | [simulator.py:821](/tmp/ifj-research-20261107-b-source/simulator.py:821) drain pending po poslední market události | Události na hranici a likvidace se nesmí emulovat pouhým `inventory*mid(end)`. Resetované účty a kontinuální full mají odlišné trajektorie. |
| Native/Python | [build_native.py:117](/tmp/ifj-research-20261107-b-source/build_native.py:117), [native.py:23](/tmp/ifj-research-20261107-b-source/native.py:23) | Native vzniká specializací Pythonu a má source-hash invalidaci. Dvě zdejší fixture jsou shodné v obou enginech; není to nový důkaz parity všech možných historií. |

**Syntetické důkazy:** insert v 10 000 µs, zmizení ve 20 000 µs: první čtyři insertové feature `[1.069786,0,1.069786,0]` jsou stejné před i po zmizení. Krátké okno expiruje v 110 000, dlouhé v 510 000 µs. `_expo(1)` nad 100lotovou cancel-pending položkou vrací 0. Ocenění long100 nad bid30@99 + bid20@98 je 9830; vlastní bid200@101 ignoruje a market množství zůstane 50. V obou enginech stejné.

**Endogenita, konkrétní protipříklad:** market bid99/10, ask101/1, ask102/10; vlastní IOC buy101/1 odeslán v 2 µs, aktivní v 5002 µs; market IOC buy101/1 přijde v 6000 µs. Bez našeho IOC vznikne market/market fill1, s ním fill0. Test používá skutečný matching a callbacks, nikoliv ručně přepočtený model. Neprokazuje, jak velké je zkreslení na R2. Vyvrací ale předpoklad, že market-only flow z běžící strategie musí odpovídat market-only replayi.

**Co nevíme o „syntetickém trhu“:** insert ID je na train pásce striktně rostoucí (672 318 insertů, nula neincreasing ID), což podporuje časové pořadí přidělování ID, nikoliv participant ID nebo znalost latentní fair price. Soubor `data/generate_snapshots.py` je lokální augmentace vzorových knih, ne doložený generátor R2. Páska nereaguje strategicky na naše akce; budoucí realizovaná kniha reaguje mechanicky. Bez zdrojů organizátora nelze z rychlých re-quotes tvrdit konkrétní latentní model hráčů.

## 3. Kvantifikovaná diagnostika problému s labelem

Cache `.../t3-b6d3a241/logs/toxval/market.npy`: 1 313 134 řádků, t=23 793 až 3 599 997 532 µs, schema z `research/r2_toxicity_model_20261107/proxy_market.py` ([kopie](/tmp/ifj-research-20261107-b-source/proxy_market.py)). Hash cache `3beab984219c8a57dc0fadb9535f0757f65b662a8e1ceaa1db5d416ab96ad19d`. Vybírám první callback po každém 50ms bodu od 60s, deduplikuji, všechny labely zůstávají v train; 70 736 vzorků. Cache vynechává prázdné/crossed knihy, takže počítám její platné řádky, ne všechny market události.

| Metrika | Skutečný výsledek | Interpretace |
|---|---:|---|
| Platné události mezi t a aktivací t+5ms | medián2, p95=4, p99=6, max12 | Wallclock latence obsahuje různou informační aktivitu. |
| Žádný mezilehlý platný snapshot | 16,19 % | Nepředpokládat vždy dostupnost nového stavu před aktivací. |
| Mid se během 5ms změnil | 1,774 % | Plošné cenové znehodnocení v každém callbacku není doloženo. |
| Absolutní změna midu během5ms | p99=0,5; max29 ticků | Malá četnost neznamená malé krajní riziko. |
| Změna znaménka 0,5s labelu po odečtení 5ms pohybu | 0,662 % | Samotná tato oprava labelu není silný kandidát na +30k. |
| Nenulový půlsekundový mid label | 45,69 % | Přes polovina vzorků má nulový endpoint mid pohyb. |

Další test je záměrně **hindsight diagnostika**, ne model a ne ekonomický backtest. Vyberu callbacky, kde skutečný budoucí 0,5s pohyb midu překonal aktuální půlspread+0,4; koupím v labelu jeden lot za ask při aktivaci a ocením jej za budoucí bid, nebo obráceně short. Ani dokonale známý midpointový endpoint nezaručuje zisk příslušného roundtripu:

| Scored fold | Takových hindsight signálů | Neziskový 0,5s bid/ask roundtrip | Long ziskový v jiném endpointu, ne v0,5s | Short totéž |
|---|---:|---:|---:|---:|
| 1 | 3153 | 75,80 % | 15,52 % | 17,29 % |
| 2 | 3717 | 59,30 % | 17,49 % | 18,62 % |
| 3 | 3370 | 73,41 % | 16,92 % | 16,11 % |
| 4 | 2755 | 82,83 % | 11,31 % | 13,69 % |
| 5 | 2915 | 83,88 % | 15,44 % | 14,26 % |

Poslední dva sloupce mají jako jmenovatel **všechny vzorkované callbacky v daném foldu**, nikoliv jen vybrané mid signály. Jiné endpointy jsou 0,05/0,1/0,25/1/2s, zvolené ex post. IFJ pozici po 0,5s povinně nezavírá; tabulka netvrdí, že jeho takes ztrácejí tyto podíly. Nezohledňuje objem, FIFO, risk budget, vlastní impact ani predikovatelnost. Vzorky se překrývají a jejich „zisky“ **nelze sečíst**. Doložený závěr je užší: mean-mid label, proveditelný exit a volba doby držení jsou odlišné objekty.

Historické receipts: 509 057 lotů, net PnL/lot 0,33725, penalta250, median |inventory|100 v každém foldu, konečné inventory −22/100/59/58/100. Maker-only91934 + taker-only105785 − hybrid171682 = **26037**. Tento rozdíl je interakce oddělených trajektorií/účtů, nikoli recoverable alpha, horní mez ani oprávnění sečíst dvě strategie. Přesto je konkrétním důvodem testovat společnou marginální hodnotu, ne izolovaný forecast maker/taker hlavy.

## 4. Co už selhalo a návrh nesmí přejmenovat

| Rodina / doložený zdroj | Výsledek nebo stav | Co znovu nenavrhuji |
|---|---|---|
| Původní IFJ, `5982cb36:experiments/r2-20261107-205200z-insert-fair-jump-mm/README.md`, sekce stages/ablations | Rozšířené33features zvýšily offline corr asi0,005–0,015, ne runner PnL; GBM a vol interakce overfit; větší band, skew, takemargin, gatedquote, reduce a horizonty laděny | Další bezcílný feature/grid/GBM sweep. Samotné cancel-count/volume, více oken a touch/size insert bucketů už jsou v tools/featx.py a insert_groups.py. |
| Nová Astra A/B/C, závěrečná evidence ve vlákně níže | 247 evaluací; reachable IOC172092, causal online margin173101, timing172210, bez promotion | „Nový“ slippage1.5, obecné IOC repricing nebo další margin/timing grid. |
| FIFO conditional retention, nové sdělení position241 ve vlákně níže | 6/6 pod171682; nejlepší170473, nejhorší159395; 8jobů s kontrolami/40foldů, dalších18 neodesláno | FIFO už není otevřený neotestovaný nápad; actual FIFO kontrakt byl ověřen, daná ekonomická politika neprošla. |
| Calm take-profit, **`8132dfa9a85ea78b90da56a046836920e728af31`**, `experiments/r2-20261107-213000z-ifj-calm-take-profit/README.md` | 27/27 dokončeno, 24TP+3kontroly, nejlepší166273 vs173027 =−6754, 0/24 výher; [uložený report:83](/tmp/ifj-research-20261107-b-source/calm-take-profit-README.md:83) | Žádný znovu pojmenovaný rychlý profit-taker. Proxy mid-barrier už nadhodnotila skutečnou exit strategii; refill/churn je součást problému. |
| TOX/RIOC/D3, `5982cb36:experiments/r2-20261107-203000z-toxicity-model/README.md` | TOX-A45939, TOX-B69590, RIOC61880 vs VOL75271; D3 total79466, ale worst8711<9823 a archive | Obecný toxicitní filtr, reduce IOC nebo oddělení směru a spreadu samo není nové. Starý TOX učil market-touch proxy, nikoliv vlastní queue-conditioned akční hodnotu s no-fill větví. |
| Information/jump/HB5/VOL, příslušná vlákna a reporty | HB5 no-skew a no-flip selhaly; post-take passive guard nespecifický; více fillů nepomohlo; HB5 FIFO holding kolem0,6–0,8s | „Sedíme dlouho na limitu“ nelze odvodit z median inventory. Generic cooldown a opakování VOL21/placebo/HB5 zastavených směrů nejsou plán. |
| Yx10/11/12/13/35/42, `experiments/r2-20261107-204823z-yx*/README.md` | Distribuční/logistic/quantile cíle jsou směrové labely; edge-sizing12variant ztrátových, conditional-capacity návrh a policy-scheduler placeholder | Novost musí být ve skutečně párovém rewardu, pokračování politiky a own-book/fill kondici, ne v názvu „policy/value“ nebo confidence sizing. |
| Padiase RLS/intensitygate/mechanismstack/passivecalibration | Zadáním označené běžící nebo dokončené; jejich kompletní aktuální receipts/model ownership jsem nedoložil | Nepřebírám tyto směry. Zejména kandidát3 níže musí parent porovnat s passivecalibration, jinak se nesmí spustit jako nezávislá kampaň. |

Zdroj nové FIFO zprávy a průběhu A/B/C: [IFJ: Astra high — masivní paralelní experimenty](t3-thread://v1/mcp:6985a884-900f-4bf2-a760-9bb5a27f36bd), uložené `thread-full.json`, p241. FIFO foldové výsledky: q0,p0=170473; q0,p.2=170042; q25,p0=160651; q25,p.2=160298; q100,p0=159395; q100,p.2=159640, grace100ms. U q25/100 DD4614 vs3311. Zpráva aktualizuje starší označení tohoto směru za aktivní.

Původní IFJ report uvádí i historických 1117 konfigurací napříč pozdějšími stages, zatímco zadání zachycuje starší745pokusů/737completed+8HTTP429. Nejde o důkaz současného počtu serverových jobs. Stav kampaně, konkrétní source SHA a receipts je nutné oddělit.

## 5. Fundamentální problém a primární výzkum

Současná aproximace je přibližně `E[mid(t+0.5)-mid(t) | public_features] → stejný pred pro take, quote, pull`. Obchodní otázka je `E[hodnota účtu po akci a pokračování politiky | veřejný stav, inventory, vlastní orders, pending actions]`. Tyto objekty se liší čtyřikrát: podmínkou fillu; bid/ask/depth nákladem; dobou pokračování; možnostmi dalších akcí. Výše uvedené testy dokazují odlišnost kontraktů, ne zisk lepšího modelu.

**Fill conditioning:** passive fill je selekce událostí závislá na směru toku, frontě a vlastních rozhodnutích. Průměrný cenový pohyb přes všechny callbacky nemusí být správnou hodnotou právě vyplněné quote. Lehalle–Mounjid explicitně spojují adverse selection, queue position a rozhodování při latenci. Je to argument pro správnou podmínku, nikoliv pro převzetí jejich kalibrace či zisků do R2. [Limit Order Strategic Placement with Adverse Selection Risk and the Role of Latency](https://arxiv.org/html/1610.00261v3).

**Hodnota akce a čekání:** Lehalle–Mounjid–Rosenbaum formulují limit/cancel/market rozhodnutí proti budoucí likvidační hodnotě, s hloubkou a velikostí objednávky. To je bližší našemu cíli než optimalizace korelace s midem. Jejich model trhu není náš simulátor; zde lze branchovat přímo skutečný engine a vyhnout se odhadování celého generativního světa. [Optimal Liquidity-Based Trading Tactics](https://arxiv.org/html/1803.05690v1).

**Společný maker/taker a inventory:** Guilbaud–Pham používají kombinaci limitních a tržních akcí, spreadového stavu a inventory. Jejich terminal liquidation funkce je konkrétní a nelze automaticky nahradit naším `I*mid`: Arena má plný sweep a fallback poslední cenou. Nepřebírat vzorec inventory skew jako univerzální optimum. [Optimal High Frequency Trading with Limit and Market Orders](https://arxiv.org/html/1106.5040v1).

**Event time:** queue-reactive model Huang–Lehalle–Rosenbaum připouští stavově podmíněné intenzity order událostí. Podporuje otázku, zda jedna milisekunda nese stejnou informaci v různých stavech, ale nedokazuje, že R2 takový generátor používá. Naše skutečná četnost 0–12 platných událostí během5ms je lokální motivace. [Simulating and Analyzing Order Book Data: The Queue-Reactive Model](https://arxiv.org/abs/1312.0563).

## 6. TOP5 nových otázek v pořadí pro rozhodnutí

Pořadí je kvalitativní úsudek podle mechanické odlišnosti, dostupného důkazu a ceny rozlišení. **Žádný kandidát nemá změřený přírůstek PnL ani numerickou pravděpodobnost +30k.** Kandidáti3–5 mohou být diagnostickými součástmi1/2; není to pět doporučených paralelních sweepů.

**1. Párová marginální hodnota nově zabrané kapacity při pokračování IFJ — doporučený hlavní experiment.**

- Hypotéza/mechanismus: část posledních risk-increasing lotů plánovaného IOC má kladný midpointový edge, ale zápornou hodnotu po započtení následujících maker/taker možností, přetváření knihy a re-entry. Rozhodnutí porovná dvě skutečné pokračující trajektorie: původní order vs stejný order s menším risk-increasing koncem. Nehledá obecně menší inventory limit.
- Proč není duplicitní: staré edge-sizing/capacity/skew řešily velikost podle pred/vol/inventory. CalmTP oceňoval samostatný exit proxy a následně prodělal. Zde cílová veličina obsahuje následnou baseline politiku v obou kopiích knihy a zahrnuje nefill, churn i alternativní příležitosti. FIFO retenční pravidlo se nemění.
- Nejlevnější rozlišení: po výběru parentem nejvýše600 předem vzorkovaných prefixových checkpointů s dvěma větvemi. Nejdřív nesmí být žádný rozdíl v identity/disabled kontrolách. Potom časově forward odhadnout znaménko párového cash+sweep rozdílu jednoduchou ridge regresí; žádná všeobecná RL síť.
- Stop: nekonzistentní clone kontrakt; nulová či nekonzistentní párová separace v blokovaných prefixových úsecích; nebo diagnostika ukáže, že redukce jen způsobuje okamžitý identický retake bez rozlišující informace. Nevyhlašovat součet lokálních oracle zisků za globální horní mez.
- Promotion: pouze následný zaregistrovaný5fold ekonomický replay s čerstvě změřeným aktuálním winnerem, podmínky v sekci7. **+30k uznat jen z tohoto měření.**
- Změny/harness: tréninkový explicitní checkpoint/fork skutečného engine stavu, instrumentace intent/send/private/public, malý frozen model a wrapper množství. Žádná změna soutěžního API. Runtime používá jen dostupný public+own state.
- Rizika: 2s hodnota může být jiná než finální; změna politiky mění distribuci stavů; model se může naučit terminal sweep artefakt. Potřeba variantu actual-reducing část orderu nedotknout. Zisk+30k je představitelný pouze přes systematické zlepšení velkého toku obchodů, nikoliv přes250pokuty; zatím neměřený.

**2. Rekonstrukce významu konkrétního insertu po jeho vzniku, zániku a změně midu.**

- Hypotéza/mechanismus: absolutní cena nové objednávky je dočasná informace o ceně, nikoliv trvalý driftový impuls. IFJ si pamatuje `price-old_mid` i po posunu trhu. Udržet `price, birth_time, birth_mid, last_seen, visible_quantity` a vytvořit malou oddělenou reprezentaci: živá cenová kotva vůči currentmid; zmizelá po marketfill; pravděpodobně cancel; neurčité opuštění viditelného okna. ID je identita orderu, ne účastníka.
- Proč není duplicitní: už existují prosté cancellation counts, sidevolumes, více insert oken a retention po zmizení. Nové je propojení životního cyklu *stejného ID*, příčiny/cenzorování a přecentrování absolutní kotvy. Zrušení automaticky neznamená nulovou informaci; jeho znaménko se musí změřit.
- Nejlevnější test: z existujícího train záznamu událostí rekonstruovat pouze veřejně dostupné snapshot změny, podle skutečných trade IDs rozlišit fill; odstranění mimo20tick viditelnost označit censored. Residualize vůči frozen IFJ prediction, měřit rozdíl budoucích executable labelů mezi shodným birthedge/age/spread, pro živé a jednotlivé typy zániku. Bez order-ID modulo heuristik a bez čtení neveřejného cancel eventu jako runtime feature.
- Stop: žádná stabilní dodatečná podmíněná informace v chronologických prefix blocích nebo efekt plně vysvětlený currentmid/age; v takovém případě žádný PnL sweep.
- Promotion: nejvýše jedna předem zvolená feature rodina, stejný model complexity budget a baseline fit režim, pak společné WF podmínky sekce7. Nezaměnit současný IFJ prefix refit za její zásluhu.
- Změny/harness: dictionary per visible ID, explicitní unknown state; fixture fill/cancel/visibility boundary/same-price reinsert; původní feature pipeline pod disabled flagem byte-for-byte stejná.
- Rizika/+30k: jiné příčiny zániku nelze vždy identifikovat z publicAPI; skutečně nový feature může být redundantní. Potenciál zasahuje hlavní IFJ signál v obou akcích, proto je rozumnější kandidát na větší změnu než margin grid, ale diagnostika přírůstek nedoložila.

**3. Skutečná vlastní maker fill hodnota s větví „nevyplněno“.**

- Hypotéza/mechanismus: hodnotit quote jako pravděpodobnost a cenu vlastního fillu při daném FIFO ahead množství a cancel/latency stavu, včetně hodnoty nefillu. Tréninkový cíl není podmíněný jen na úspěšných fillech ani odvozený z market touch proxy.
- Odlišení: TOX nepoužíval skutečnou own queue/capacity a no-fill pokračování; FIFO kampaň měnila retention, zde se retention nemění. **Překryv s Padiase passivecalibration je nevyřešený: bez parentova srovnání source/config nelze tuto rodinu označit za nezávislou a spustit ji.**
- Nejlevnější test: pokud existují vlastní quote lifecycle logs, pro stejný IFJpred/spread/side porovnat fill frequency a následnou hodnotu v předem stanovených queue-ahead skupinách; společně s nevyplněnými orders a cenzorováním. Chybí-li sendstate a úplná no-fill populace, diagnózu nelze korektně vytvořit z fill-only logu.
- Stop: efekt queue po podmínění nepřežije forward bloky; nebo je nový experiment totožný s passivecalibration. Promotion až joint policy WF, ne samotné AUC/corr.
- Harness: intent IDs, cena a množství ahead při send a aktivaci, stavy pending/accepted/cancelpending, match IDs, skutečné censoring; žádná instrumentace neprivátním runtime přístupem k budoucnosti.
- Rizika/+30k: silná selection bias, malý počet srovnatelných fillů a změna policy; dotýká se velkého pasivního toku (+152k instantaneous quote-edge v historické účetní dekompozici), ale toto číslo není nezávislá alpha ani dostupný zisk.

**4. Kalibrace na vlastními akcemi změněné informaci, nikoliv na domněle exogenním market-only replayi.**

- Hypotéza/mechanismus: IFJ sám spotřebuje objednávky a změní budoucí trade flow/viditelné okno. Model z market-only recorderu pak vidí jinou podmíněnou distribuci než obchodující agent. Přidat explicitní stav „naše nedávné spotřebování/posunutí viditelnosti“ nebo kalibrovat stejný malý forecast na skutečných baseline pozorováních.
- Odlišení: nejde o obecný RLS fit; cílem je rozlišit dva datové procesy. Syntetický důkaz zde prokázal existenci tohoto rozdílu, ne ekonomickou velikost. Pouhé odstranění user trades test neřeší.
- Nejlevnější test: časově zarovnat existující feature logs baseline a market-only cache; měřit četnost rozdílu feature, predikce a skutečné změny strany/order intentu, odděleně po vlastním take a v kontrolních stavech. Full engine state se nesmí stát runtime feature.
- Stop: žádné materiální rozdíly v rozhodnutí nebo residual kalibraci. Pokud logs neobsahují oba procesy, nejdřív malá train-only instrumentace po autorizaci parentem, nikoliv spekulativní nový model.
- Promotion/harness: nejvýše jedna on-policy data transformace, matched-prefix fit, pak stejné ekonomické kriterium. Koordinovat s prefix-refit/RLS vlastníky, jinak duplikace.
- Rizika/+30k: rozdíl je možná vzácný nebo IFJ robustní; on-policy fit může overfit konkrétní trajektorii. Potenciál pouze tehdy, pokud vlastní akce opakovaně deformují právě hraniční obchodní rozhodnutí.

**5. První dosažení obchodovatelného cenového výsledku v informačním čase.**

- Hypotéza/mechanismus: joint label „up/down executable barrier/no move + čas dosažení“ namísto jediného mid endpointu; event clock počítá novou informaci (nové insert anchors, skutečné top-depth změny), ne jen všechny callbacky. Politika musí předem zvolit akci z těchto pravděpodobností, nikoliv ex post nejlepší horizont.
- Odlišení: původní fit zkoušel více samostatných mid horizontů, extended features více časových oken a A/B/C timing grid. Nové by byly competing outcomes a realistický exit/continuation kontrakt. Samotný take-profit, Hawkes intensity gate nebo přepočet cooldownu sem nepatří.
- Nejlevnější test: stávající endpoint diagnostiku rozšířit na první passage bid/ask bariéry, s časovým purge a kontrolou proti stejnému fixed0.5 modelu. Doložit doplňkovou forward informaci mimo spread/vol; nevybírat barrier/horizon podle pěti score foldů.
- Stop: zlepšení existuje jen u hindsight volby endpointu či mid-touch proxy; přetrvává-li pouze intensity efekt již pokrytý běžící kampaní, archivovat jako duplikaci.
- Promotion/harness: jediná nízkorozměrná competing-risk hlava a dvě akce, skutečné fill/cancel testy, common WF kritéria. Může být alternativním labelem pro1, ne další samostatnou vrstvou.
- Rizika/+30k: objem/capacity ignorovaný prvním diagnostickým labelem může efekt odstranit, podobně jako calmTP. Rozdíly endpointů15–19 % dokazují prostor reprezentace, nikoliv obchodovatelnou předvídatelnost či zisk.

## 7. Přesný navržený experiment pro kandidáta1 — zatím nespouštět

**Otázka:** umíme z aktuálně dostupného stavu rozhodnout, kdy posledních až50 risk-increasing lotů jinak plánovaného IFJ IOC snižuje budoucí hodnotu účtu při normálním pokračování IFJ?

Toto je jedna úzká rodina. První implementace mění pouze IOC size; maker pravidla, retention, ceny, signál, max limits, cooldown a gate zůstávají přesně baseline. Smyslem není plošné snížení bandu; modelem predikovaná akční hodnota musí v kontrolách překonat také nekondicionální stejně časté snížení množství.

1. **Identita a registrace.** Parent po ověření current winneru zmrazí exact source SHA, dataset a protokol. V experiment runtime/config zaznamená atribuci konkrétního implementujícího člena a modelu/effort; evidence nyní B=gpt-6-astra/high. Použít `experiment.py run --config <candidate.json>` bez `--split`, expanding5/init.375, train-only. Aktuální fixed/prefix baseline recipe musí být stejná u kontroly a kandidáta. Při navázání na prefix refit je nutná samostatná ablace refitu; nesměšovat dvě změny.
2. **Definice dvou akcí.** Pro intended stranu `s∈{-1,+1}`, inventory `I` a q: reducing část `r=min(q,max(0,-s*I))`; opening část `o=q-r`. A=původní q; B=`q-min(50,o)`. Rozhodnutí je způsobilé jen při `o>0`. Nerušit pending/cancelpending závazky, neměnit reduce-only část ani vytvořit další order. Obě větve zachovají totéž zpracování zbytku callbacku, stejné future exogenous rows a následnou původní IFJ politiku. Při qB=0 zachovat především ostatní baseline interní vedlejší efekty explicitně podle dokumentovaného kontraktu, ne neúmyslným vynecháním celé `_take` funkce.
3. **Tréninkový fork.** Zachytit stav bezprostředně před daným send intentem po všech předchozích událostech callbacku. Kopie zahrnuje FIFO knihy a IDs, market cursor, pending actions/ready times, vlastní orders, cash/inventory/penalty čas, strategy deques/koeficienty/gate/timers, lasttrade a pořadí callbacků. Engine-private data smí sloužit reprodukci labelu, nikoliv inferenci runtime modelu. Žádné sdílené mutable orders mezi větvemi.
4. **Contract gate před daty.** Identity fork vs nezměněné pokračování musí být shodný na orders, filltrace, cash/I, pending a penalty. Disabled wrapper vs baseline identický. Syntetické případy: partialfill, IOC nofill, souběžný cancel, reversing200 rozdělený na reducing100+opening100, same timestamp ordering, threshold end, own-impact protipříklad z této zprávy. Native/Python replay stejných krátkých historií. Bez tohoto žádný ekonomický závěr.
5. **Předem omezený screening.** Nejvýše600 checkpointů z aktuálního fit prefixu, minimální odstup5s; vybírat deterministicky první způsobilý intent po časové mřížce, nikdy podle budoucího rewardu. U prvního1350s prefixu bude kvůli5s odstupu nejvýše asi258 využitelných checkpointů po60s warmupu; reportovat skutečný n a při nedostatku dat nepřidávat další score fold data. Hlavní pokračování H=2s, pevná diagnostická citlivost H=5s, bez sweepu horizontu.
6. **Label.** `D_H = [cash_B + M(book_B,I_B) - penalty_B]_H - [cash_A + M(book_A,I_A) - penalty_A]_H`, M je skutečný engine sweep/fallback. Obě větve mají společný počátek, takže počáteční hodnoty se odečtou. Vedle D reportovat fill/churn, část terminal hodnoty ze zbytkového inventory a fallback, změnu následujících maker/taker akcí. D není nezávislý roundtrip PnL ani dokonale přesný dlouhodobý value target. PoH test skončí jen pro label; obchodující kandidát žádný H-liquidation příkaz neposílá.
7. **Malý model a forward rozlišení.** Jeden ridge model se standardizací podle fit prefixu, konstantou a předem omezenými features: IFJpred, změna pred za poslední50ms, spread, gate, `s*I`, openingq, pending/cancelpending exposure, množství na reachable touch, čas od vlastního fillu; pouze explicitní interakce pred×gate a pred×signedinventory. Žádný time-of-day/foldID. Regularizaci a práh vybírat jen v chronologických vnitřních blocích prefixu s5s purge. Testovat D2s predikci a diagnosticky konzistenci s D5s. Při chybějící feature nebo nejistém odhadu fallback=A.
8. **Gate do ekonomického běhu.** Nepokračovat, pokud časově forward horní kvartil predikovaného D nemá kladný průměr actualD v nejméně dvou posledních vnitřních blocích, nebo pokud předpovídané D nepřidává proti konstanta/gate/spread ablacím. Blokové intervaly a počty musí být vidět; malé n neopravňuje k tvrzení statistické významnosti. Žádné sčítání checkpointových oracle maxim jako očekávaného benchmarkového zisku.
9. **Omezená ekonomická sada až po parentově výběru.** Baseline; disabled-copy; learned gate; nekondicionální kontrola s podobným podílem/objemem redukcí určeným výhradně v prefixu. Žádná dodatečná size/margin/horizon mřížka. Pět resetovaných scored účtů na stejném plánu. Přesný rozdíl musí pocházet ze skutečně realizované trajektorie kandidáta.
10. **Předem promotion/stop.** Disabled musí být identický. Pokračování do dalšího výzkumu jen při total gain≥max(2 % baseline,1000), ≥4/5 párových výher, žádný fold horší o více než1000, penalty≤baseline+250, max fold sampledDD≤1,10×baseline. Nedodržení = archive, ne doladění gridem. Označení „splněn cíl30k“ pouze při čistém měřeném gain≥30 000 a splnění ostatních podmínek. Jedna přesná opakovaná evaluace vybraného frozen kandidáta kontroluje reprodukci; deterministický rerun není nezávislá statistická replikace. Žádný full API ani submission z tohoto plánu.

Tato kritéria jsou nová předregistrace návrhu, ne retrospectivní pravidla pro již změřené kampaně. Historické receipts jsou pouze motivace. Pokud si parent zvolí levnější kandidát2, kandidáta1 zatím nerealizovat; hlavní zisk tohoto auditu pak zůstává kontraktově správná diagnostika a vyřazení duplicit.

## 8. Coverage a mezery

Pro sourcefinding zpracováno **199 přímých experimentových README** na5982cb36, včetně historickýchR1 rodin a Yx návrhů; rekurzivní počet README je204 včetně vnořených. U relevantních rodin následovalo čtení source/fit/diagnostik a receipts. Není to tvrzení, že byl auditován každý řádek všech199implementací nebo znovu ověřen každý historický run. Navíc explicitně čten pozdější calmTP commit8132dfa9, IFJ pracovních větví evidence a průběžná vlákna. Korpus s odstraněnými generated catalog bloky: [experiment-corpus.json](/tmp/ifj-research-20261107-b-experiment-corpus.json).

Z24 vláken staženy message pohledy od začátku i konce; dlouhé information-first dopaginováno až po1097. První/poslední capsule nebyla jediný zdroj. Některé dlouhé zprávy nástroj zkracoval podle maxChars a nejsou tu všechny tool activity payloady, interní podvlákna ani průběžné změny po čase čtení. Snapshoty: [thread-full.json](/tmp/ifj-research-20261107-b-thread-full.json), [thread-evidence.json](/tmp/ifj-research-20261107-b-thread-evidence.json), [dopaginování](/tmp/ifj-research-20261107-b-thread-pagination.json). Soukromé capability URL runneru jsou redigované.

Mezery, které mění rozhodnutí:

- Agent A musí dodat přesnou současnou ~175k identitu a její baseline; tento report ji neověřoval přes runner.
- Není zde nový own-policy fill/cancel/send log celé IFJ trajektorie. Některé historické diagnostické raw pickle soubory nebyly lokálně nalezeny; jejich výsledky jsou report evidence, nikoliv moje nové přepočty.
- Novost vůči nejnovější Padiase passivecalibration/mechanismstack vyžaduje source porovnání parentem; rodiny3/4 proto nejsou automaticky autorizované nezávislé směry.
- Synthetic parity prokazuje konkrétní mechanismy; ne pro všechny lifecycle historie ani remote API verzi. Full API nebylo voláno.
- Hindsight executable labels neprokazují causal forecastability, realizovatelné množství ani +30k. Readiness pro checkpoint cloning zatím nebyla implementována či měřena.
- Neověřoval jsem repository privacy ani Read access antoninkriz; to není součást tohoto read-only mechanismového výzkumu.

Následuje úplný index24prozkoumaných vláken s jejich přesnými odkazy a rolí v tomto auditu.

| Vlákno (odkaz přímo z T3) | Pokrytí |
|---|---|
| [IFJ: Astra high — masivní paralelní experimenty](t3-thread://v1/mcp:6985a884-900f-4bf2-a760-9bb5a27f36bd) | A/B/C plateau, fixed IFJ, nová zpráva o zastavení FIFO p241. |
| [Find Qminers PnL Improvements](t3-thread://v1/90c8ca81-6caa-4b2c-90f4-d0e645b87884) | Zadání tří nezávislých Astra výzkumů a hranice této práce. |
| [R2 · graf hypotéz a rychlé informační experimenty](t3-thread://v1/mcp:0f11d3fe-68f4-4e0d-b297-664267eaee8d) | Information-first, vyvrácené HB5 bottlenecky, přechod ke skutečnému IFJ prefix refitu; p1097 explicitní ifj-ols-v1 adapter. |
| [R2 · předvídání skoků a ochrana před volatilitou](t3-thread://v1/mcp:7bd11e09-27ec-439b-8418-4c6304001c1e) | Jump/thinbook, order lifecycle, skutečný FIFO kontrakt a ekonomická první vlna. |
| [Analyze Lufy’s 450K Strategy](t3-thread://v1/52149e37-c459-4c80-ba9b-c4c81b2a14e9) | IFJ mechanismus, původní full/WF rozlišení a plateau běžných parametrů. |
| [Reduce Long Research Thread Token Use](t3-thread://v1/31f467b9-9a1f-4000-800e-d10dcaa55f4c) | Kompakce evidence a přenos pracovního kontextu; žádný samostatný nový alpha důkaz. |
| [Route Experiments to Luffy’s Runner](t3-thread://v1/08bb3c37-fcff-4234-99af-1a1277068af4) | Runner protokol/identita a fixed vs autofit; soukromá URL redigována. |
| [R2 · přeladění Lufyho HB5-vol na celé veřejné pásce](t3-thread://v1/mcp:aa02d689-046f-43ca-8e16-5f52123a3860) | Historické HB5 přefitování celé veřejné R2; negativní výsledky nejsou test nového IFJ fitu. |
| [Analyze Experiments for Volatility Risks](t3-thread://v1/d53f0c67-5b16-46be-96ac-2e59209f5b4b) | Audit protokolových rozporů a volatility; proxy není obchodovatelný výsledek. |
| [Review Quant Strategy Optimization](t3-thread://v1/2caa5d6f-ae03-4927-bb6a-2399eadb3f22) | Předchozí široké směry, limity optimalizačního seznamu bez rozlišeného mechanismu. |
| [Assess Full Round 2 Training](t3-thread://v1/5e0f2ebd-598d-4dec-b482-254e6777a61b) | Exponovaná celá veřejná R2 a rozdíl diagnostické reprodukce/expanding vývoje. |
| [Analyze Why HB5 Lost to Dvojka](t3-thread://v1/048da0e5-a4ce-4cb5-b4ae-4fe14b739968) | HB5 ztráty, doba držení a důvody neodvozovat pomalý turnover z inventory. |
| [Opravit havárii v tomto vlákně](t3-thread://v1/cd8bc6ee-4783-4ffd-9067-021810e56043) | Obnova havarovaného vlákna; kontinuita zadání, ne výzkumný výsledek. |
| [R2 · model toxicity, flip kontrola a reduce-take (paralelní orchestrace)](t3-thread://v1/mcp:1d73ebb0-3a71-4a6b-8c1f-b383f1f12c87) | TOX, reduce IOC, directional/spread separace a přísná kritéria archivace. |
| [Přepnout spadlá vlákna na Sol 6.1](t3-thread://v1/5764cc5c-767c-4581-95e6-74f8e1cad97d) | Historické přepnutí modelů po pádu; atribuce, nikoliv změna mého modelu. |
| [Analýza market capů v R2](t3-thread://v1/a64fbff8-41c2-43d3-a2f7-a9a49cd947b1) | Velikosti/bandy a proč větší cap není nový automatický zdroj PnL. |
| [Find Backtest Evaluation Bottlenecks](t3-thread://v1/f2554660-bdef-45cb-8a0b-1e6209be13f6) | Native/Python readiness a existující performance práce; infrastrukturu zde nerozšiřovat. |
| [Adopt Dashboard for Round 2 Forward Eval](t3-thread://v1/1a8cc83e-9369-4100-a48c-3666f99ce70c) | Zobrazení forward výsledků a jejich interpretační kontext. |
| [Agentic Trading Chart Time Series](t3-thread://v1/bfb05ba1-db98-449f-b994-878b910cc993) | Časové grafy a účetní interpretace; žádný nový běh grafu. |
| [Prepare for Round Two](t3-thread://v1/47251118-ca08-412e-af2f-797ad82860b1) | Příprava R2, protokol, data a historické rodiny. |
| [Compare Walk Forward Evaluation Methods](t3-thread://v1/2e2b0117-4382-4264-9666-0b6e04b027a8) | Expanding vs jiné eval metody; reset účtů a forward-only pravidla. |
| [Explain Scope and Parallelization](t3-thread://v1/8d3beaae-1233-482b-9b86-5d57450a938f) | Rozsah, paralelismus a odpovědnosti. |
| [Round 2 · aktuální stav a další postup](t3-thread://v1/f68e7255-c578-40fc-b50a-a7ac12029afa) | Historický souhrn R2 a navazující workflow. |
| [Fetch Main for New Dataset](t3-thread://v1/1d13d42e-fde7-4374-aad3-ebe9bea0e37a) | Původ dat/checkout a starší synchronizace; zde žádný fetch. |

**Předání:** doporučenou práci nyní tvoří zmrazený návrh experimentu1 a spustitelná diagnostika s úspěšnými skutečnými výsledky. Další ekonomické měření čeká na výběr odlišných mechanismů parentem; žádný nový přírůstek PnL zde tvrzen není.

