# Marginální hodnota IOC a inventáře

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / round | r2-20261107-225200z-niche-inventory-value / 2 |
| Team member / model / reasoning effort | Dominik Huml / gpt-6-astra / high |
| Parent coordinator | Dominik Huml / gpt-6.1-sol / xhigh |
| Registrace | 2026-11-07, před novým měřením této vlny |
| Baseline | research/ifj_niche_wave_20261107/baseline_181377.py SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e |
| Branch | t3/inventory-value-markout (při startu t3/0b3d75ac); HEAD před prací c9e03b8c834c69179d5002e200b9ee8f3311f8e8 |

## 1. Hypotéza

Hodnota dvou konkrétních akcí při pokračování skutečné IFJ policy může rozlišit přínos od pouhého obsazení kapacity.

R2 hash88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Výzkum pouze train. Levná diagnostika nejprve prefix do1350s; všechny labely končí před cutoff. Ekonomické běhy pouze autorizovaným vzdáleným runnerem, standard5expanding folds/init0.375, stejné account reset/latency/risk settings. Žádný full API vývoj, nový holdout nebo competition submission.

Nejdřív jeden konkrétní veřejně kauzální mechanismus a negativní kontrola; pracovník před prvním měřením doplní konkrétní feature, label a stop rule. Nejvýše2enabled varianty a1fresh baseline, žádný grid. Pokud fresh kontrola nereprodukuje181377, nejdřív vyřešit rozdíl identity. Úspěch30k pouze při skutečné delta>=30000 proti identické baseline; menší přínos zůstává dílčí. Orientační contribution gate:>=2%,>=4/5pairedwins, penalty<=baseline+250, max sampledDD<=1.10baseline. Slabý nebo nekauzální první test znamená stop.

## 2. Mechanismus a ověření

Navržený, neověřený. První praktický důkaz má přednost před širokým čtením. Pracovník zachová model/source/data identity, přesné atributy gpt-6-astra/high, všechny neúspěchy, source snapshots a skutečné výsledky. No-action recorder musí vypnout všechny akční větve včetně IMPJ a odmítat send/cancel/modify. Změna execution vyžaduje ověření pending/latency/FIFO, nikoli pouze lepší proxy label.

## 3. Výsledky

Syntetický technický gate prošel; learned action-value politika zastavena pro chybějící empirický label harness. Žádný kandidát k promotion. Podrobnosti a přesná omezení níže.

## Předregistrace konkrétního testu (před novým měřením)

Veřejný kauzální stav: aktuální inventář, pending/reducing lots, IFJ signál a veřejná opačná hloubka do20ticků. Akce A je původní IOC q; B ponechá reducing `min(q,max(0,-s*I))` a odebere nejvýše50 opening lots. Label případného učení je `V_A(t+2s)-V_B(t+2s)` při nezměněném pokračování celé IFJ, kde V je cash + engine executable markout − skutečná penalta. Není to mid label ani povinný exit. Zatím žádný fit ani enabled ekonomická varianta.

První falsifikovatelný gate: deepcopy+rebind musí zachovat přesný sled public/private callbacků a jejich now_us, FIFO fill pořadí, pending send/cancel/modify a jejich aktivaci, účet, exposure/penalty a sampling timers v malé syntetické historii; no-rebind negativní kontrola musí selhat. Navíc rozvětvení nesmí měnit původní větev a identické pokračování skutečné zmrazené IFJ musí být shodné. Neshoda znamená STOP pro learned action-value. Úspěch tohoto gate opravňuje jen syntetický důkaz možnosti, nikoliv PnL tvrzení. Bez dostupného kauzálního checkpoint/continuation label harnessu na prefixu a remote podpory nebudou zástupné mid labely ani generic cap/cooldown nasazeny.

Novost: coverage + Astra B sekce4/REPORT73–77 již odmítají generic skew/cap/reduce; nový objekt je párová hodnota při vlastní změně knihy a pokračování stejné policy. Parent fork probe ověřil pouze jednu pending objednávku a clock alias, zde je cílem chybějící konkrétní historie. Ověření dle feature-verification: L0 deterministické consumer historie, přímo native engine, pozitivní a negativní kontroly; nejde o retained model ani obecný důkaz checkpoint správnosti.

## Skutečný výsledek, 2026-11-07

Dominik Huml / **gpt-6-astra / high**; větev při měření `t3/0b3d75ac`, při commitu již tool-managed `t3/inventory-value-markout` (stejný Git root; ověřeno novým preflight). Žádný další checkout, subagent, push, merge ani submission. Žádná R2 data nebyla při tomto testu čtena.

**Mechanismus je možný, ekonomická hypotéza zatím neověřená.** Dva krátké skripty používají skutečný `simulator._engine_native`, 5ms latenci, veřejnou depth20, limity100/1000 a penalty10000/s. Přesný parent je uložen v [source snapshotu](evidence/source/baseline_181377.py), SHA256 `e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e`. Není garantována byte-identita s historickým uploadem.

### Technický checkpoint gate

[checkpoint_probe.py](checkpoint_probe.py), [výsledek](evidence/synthetic.json), [callback trace](evidence/trace.json), [syntetická CSV](evidence/fixture.csv):

- Deepcopy + **celý nový StrategyContext** dává shodnou historii a stav původního a kopírovaného enginu: 9 public a12 private callbacků, pending IOC/modify/cancel, FIFO, cash, inventory, penalty, vzorkování a lazy inventory timers. Samostatně ověřeno, že pokračování kopie nemění původní checkpoint.
- FIFO: v12ms nejprve market10, potom první user15; v20ms první user25 před druhým user20. Reduce-size zachová pořadí, cancel se provede v12ms a časovaná IOC v18ms. Přesné fill pořadí je v JSON.
- Negativní kontrola bez rebinding selže: private modify má event timestamp12000us, ale `now_us()` vrací7000us. To je přímo pozorovaná chyba kopie, ne hypotéza.
- Ruční jednotlivé kroky navíc odpovídají standardnímu `engine.run(fixture.csv)` po stejném finálním materializování statistik. Native optimalizace ukládá dobu inventáře odloženě v `_native_inventory_level/_native_inventory_since`; `run()` ji flushuje přes `_abs_inventory_quantile`. První porovnání bez flush mělo rozdíl posledních1080000us při inventory175. Po zohlednění skutečného kontraktu stav přesně souhlasí. Tuto důležitou kontrolu parentův původní probe neměl.

První pracovní fixture měla dvě chyby očekávání: časovaná sell99 neměla cizí likviditu (self-trade zakázaný), následně byla podhodnocena penalta, protože market sell plní naše BUY a inventář navyšuje. Fixture nyní explicitně přidává bid98 a testuje sell98; skutečný výsledný inventory175 a penalty10880 jsou pevné assertions. Nejde o optimalizaci policy podle zisku.

### Párové pokračování celé zmrazené IFJ

[ifj_pair_probe.py](ifj_pair_probe.py), [výsledek](evidence/ifj-pair.json), [obě callback historie](evidence/ifj-traces.json). Subclass přidává jen záznam callbacků a volá beze změny parent implementation. Identické pokračování po kopii se shoduje v engine i strategickém stavu. Šest příkladů ověřuje zachování reducing části pro obě strany.

V oddělené syntetické větvi je v1ms vynucen jediný `_take(BUY,101)`; nejde o empiricky vybraný IFJ signál. A kupuje100, B50. Pouze pro tuto jednu akci se změní `TAKE_MAX`, potom se vrátí200. Obě větve dále běží skutečnými IFJ callbacks do2001000us, přesně2s od checkpointu. Pending za horizontem se **nedrainuje**, aby se nezapočítala budoucnost. Před pokračováním se kontroluje shoda pending quantity a policy order registry.

| Syntetická veličina v2s | A: q100 | B: q50 |
| --- | ---: | ---: |
| Cash | −3030 | −3030 |
| Inventory (engine i policy) | 30 | 30 |
| Executable hodnota účtu | −30 | −30 |
| Penalty | 0 | 0 |
| User traded lots | 170 | 70 |
| Marginální A−B hodnota | 0 | 0 |

Proč: po větší IOC už na ask101 nezůstává market fronta, a následný market buy70 plní naši původní ask70. Po menší IOC nejprve spotřebuje market50 a pak naši ask20. Stejná budoucí páska tedy vytváří rozdílný market/market flow a vlastní fills; po pokračování se účty opět sejdou. **+100 lotů obratu zde nepřidalo ani jednotku hodnoty.** Toto je konkrétní důkaz možné redundantní exekuce v IFJ, nikoli důkaz četnosti, predikovatelnosti či pozitivní PnL delta na R2. Filtrace user trades z jediné větve neobnoví druhou knihu.

### Stop a chybějící část

Rozhodnutí: **archivovat technický důkaz; nepouštět generic cap/skew a netvrdit příspěvek.** Kód poskytuje malý reusable `fork/step/state` lever a citlivou negativní kontrolu. Není to univerzálně ověřený checkpoint serializer: nemáme pokrytí každého engine stavu, native-specialized strategy callback adaptéru, souborových loggerů ani dlouhých historií.

Pro skutečný kandidát chybí runner podporující zachycení checkpointu těsně před zamýšlenou IOC, dvojí vlastní knihu a continuation2s, přitom zachované pending/cancel a všechna policy state. Poté je potřeba několik set prefix-only párů s koncem labelu <1350s, kontrola překryvů a časové oddělení fitu, jednoduchý kauzální predictor marginální hodnoty proti stejně časté nekondicionální redukci. To není dostupné přes dokumentované raw-source `/jobs` API a nesmí se nahradit market-only mid proxy. Místní dlouhý ekonomický prefix replay nebyl povolen, takže se neprováděl.

**WF:** žádný nový remote run, žádné fold metrics ani aggregate; baseline181377 v této větvi fresh nereprodukována. Bez ekonomického kandidáta nebyla poslána kontrolní zakázka. Historický181377 je pouze očekávaná reference, nikoli zde ověřený výsledek. **Full:** unavailable; dokumentované remote API full nepodporuje a zadání nové full výslovně zakazuje. Žádná extrapolace. Server evaluator/build hash API kompletně neexportuje; nebyl z něj odvozován local/remote parity claim. Contribution gate>=2%,4/5 wins,penalty+250,DD1.10 nebyl vyhodnocen a +30000 se netvrdí. Enabled ekonomické varianty: **0**.

Přesné příkazy, exit codes, zdrojové a native binary hashes a lokální prostředí jsou v [evidence/run.json](evidence/run.json) a [sourcehashes.json](evidence/sourcehashes.json). Skripty jsou výslovně research-only, vyžadují interní engine přístup a nejsou competition upload. Žádný generovaný katalog ani sdílený runtime nebyl ručně měněn; integraci a refresh katalogu vlastní parent.

Finální ověření: oba skripty exit0 na Python3.13.15/native (0.131s a0.117s), `git diff --check` exit0. `experiment.py catalog --check` exit1: zastaralý společný `experiments/README.md`; parent musí při integraci spustit `catalog --write`. Worker jej kvůli výslovnému omezení zápisů na vlastní experiment nemění.
