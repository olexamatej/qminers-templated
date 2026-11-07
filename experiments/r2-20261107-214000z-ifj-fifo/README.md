# r2-20261107-214000z-ifj-fifo — Podmíněné ponechání vlastní FIFO fronty

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [client-ifj-fifo-baseline](../runs/client-ifj-fifo-baseline/outcome.json) | ifj-fifo-baseline | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train / walk-forward | Dokončeno | 171682 | 3311 | 250 |
| [client-ifj-fifo-disabled](../runs/client-ifj-fifo-disabled/outcome.json) | ifj-fifo-disabled | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train / walk-forward | Dokončeno | 171682 | 3311 | 250 |
| [client-ifj-fifo-q0-p0p0-g100](../runs/client-ifj-fifo-q0-p0p0-g100/outcome.json) | ifj-fifo-q0-p0p0-g100 | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train / walk-forward | Dokončeno | 170473 | 3311 | 250 |
| [client-ifj-fifo-q0-p0p2-g100](../runs/client-ifj-fifo-q0-p0p2-g100/outcome.json) | ifj-fifo-q0-p0p2-g100 | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train / walk-forward | Dokončeno | 170042 | 3311 | 250 |
| [client-ifj-fifo-q100-p0p0-g100](../runs/client-ifj-fifo-q100-p0p0-g100/outcome.json) | ifj-fifo-q100-p0p0-g100 | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train / walk-forward | Dokončeno | 159395 | 4614 | 200 |
| [client-ifj-fifo-q100-p0p2-g100](../runs/client-ifj-fifo-q100-p0p2-g100/outcome.json) | ifj-fifo-q100-p0p2-g100 | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train / walk-forward | Dokončeno | 159640 | 4614 | 200 |
| [client-ifj-fifo-q25-p0p0-g100](../runs/client-ifj-fifo-q25-p0p0-g100/outcome.json) | ifj-fifo-q25-p0p0-g100 | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train / walk-forward | Dokončeno | 160651 | 4614 | 250 |
| [client-ifj-fifo-q25-p0p2-g100](../runs/client-ifj-fifo-q25-p0p2-g100/outcome.json) | ifj-fifo-q25-p0p2-g100 | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train / walk-forward | Dokončeno | 160298 | 4614 | 250 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Dominik Huml / `gpt-6.1-sol` / `xhigh`; dva nezávislí pomocníci
`gpt-6.1-sol` / `high` pro kontrakt a návrh. Přidělená větev
`research/r2-jump-risk`; původní jump/flow historie zůstává archivovaná.
Samostatný IFJ experiment, žádný další starý HB5/toxicity sweep.

## 1. Hypotéza a registrace před ekonomikou

Bezpečná pasivní objednávka s malou skutečnou FIFO frontou před vlastním ID
může vydělat více, pokud zůstane krátce na ceně o jeden tick méně agresivní
než nový target, místo cancelu a ztráty priority. Retence vyžaduje netoxický
forecast a omezenou dobu; nejde o blanket KEEP_DEEP.

Parent je frozen submission z commitu `4139a959b670905be7a3e971240eac216bfc7188`,
SHA `e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`,
uložený v [baseline.py](variants/baseline.py). Aktuální origin/main strategy
už má jiný SHA (`e4aa3743…`), proto se nepoužije potichu jako stejný parent.
Koordinátor ověřil parent baseline i repeat: **171682**, foldy
31793/51006/40462/23242/25179, penalty 250, max fold DD 3311; job
`d70febf47607471da314e1e49ed3ba51`. Vlastní baseline se přeměří.

R2 CSV SHA `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`,
vývoj pouze train `[67,3600000000)` us, pět expanding skórovaných oken
init .375, s resetem účtu mezi foldy. IFJ forecast má vlastní 15-feature
**fixed OLS fit na prvních 1350 s R2**, target `mid(t+0.5s)-mid(t)`; nejde
o HB25 ani o refit v každém foldu. Váhy, features a tento fit contract jsou
byteově zachované proti parentu. Žádné R1 váhy.

**Předem omezený budget: nejvýše 24 retencí + baseline + disabled parity.**
Tři osy: Q_ahead ∈ {0,25,100} lotů; min(sign*pred) ∈ {0,0.2} ticku;
grace ∈ {25,100,250,500} ms. První vlna je šest kombinací Q/pred při
grace 100 ms. Pokud žádná nemá >=1 % součtový přínos a >=3/5 párových výher
proti IFJ, **ukončit bez zbývajících 18 kombinací**. Žádná navazující mřížka.
Pro pokračování musí zůstat penalty <=baseline+250 a DD <=1.25×baseline.

Předem daný konečný úspěch: >=2 % součtově nad IFJ, >=4/5 párových výher,
nejhorší fold nezhoršený o více než 1000, penalty <=baseline+250,
max fold DD <=1.25×baseline. Jde o selection-heavy train evidence;
splnění není automatická promotion/submission. Nulový nebo slabý efekt
znamená archive podle nového výslovného pokynu uživatele.

Ekonomika pouze Lufy HTTP runner. IFJ koordinátor vyhradil max **4 souběžné
FIFO joby**, jeho fronta má strop 28. Backoff 409/429; cizí jobs se nemění.
Disabled varianta musí reprodukovat všech pět výsledků i curve hashes exact
baseline, jinak žádné kandidátní měření. Registrace na main jde koordinátorovi,
dirty main se přímo nemění.

## 2. Mechanismus a ověření

Snapshot zachovává price/FIFO pořadí i vlastní `owner=user` objednávky.
Q_ahead zde znamená **jen FIFO předchůdce na stejné straně a stejné ceně**,
včetně dřívějších vlastních objednávek. Objem na lepších cenách je jiná
veličina; nebude vydáván za vlastní FIFO frontu. Chybějící vlastní ID je
unknown, nikoli nula. Žádné odvozování pořadí z numerického order ID.

Syntetický kontrakt přes skutečné public/private callbacky: 11 native +
11 Python testů, kompletní byteová trace parity. Pokrývá dvě vlastní orders,
lepší cenové úrovně, partial fill, cancel/modify s 5ms latencí, duplicate
timestamps a viditelnost 19 vs 20 ticks. Zdroj/výstupy se zachovají v evidence.

Implementace ponechá nejvýše jednu potvrzenou quote na straně, jen při
aktuálně viditelném stejném price/remaining, bez dalších pending/take/cancel
orders na té straně, v původním inventory room. Při retenci se **neposílá
replacement ani topup**. Po překročení grace proběhne původní cancel.
Volatility gate, target=0/pull, ro/unwind, fill guard a engine risk se
neobcházejí. `_take`, `_guard`, `_unwind`, features, weights a gate zůstávají
beze změny. Stávající obecné parent cancel-in-flight chování se tímto pokusem
nepřepisuje; disabled kontrola musí být přesná.

Feature verification: skutečné FIFO / riziko chybné priority a oživení cancelu /
syntetické engine traces a behaviorální policy testy / skutečně ponechané ID,
odeslané cancels/orders, expirace a přesná disabled remote parity.

Historický KEEP_DEEP 1/2/3 (108263/96694/93354 vs tehdejší128713) je dohledán
v parent `results/stage1.jsonl`; tyto blanket varianty se neopakují.

## 3. Skutečné výsledky

### Rozhodnutí: archive, stop po první šestici

**Všech šest variant prohrálo proti IFJ.** Nejlepší front-of-queue varianta
má 170473, tedy −1209 (−0.70 %) a pouze 1/5 párových výher. Žádná nesplnila
ani screening >=1 % / >=3 foldů. Zbylých 18 registrovaných konfigurací je
**unrun a neodesláno**. Žádná další mřížka ani nový starý HB5 jump/toxicity
experiment nepokračuje. Všech osm jobů (baseline, disabled, šest variant)
skončilo; 40/40 plánovaných foldů dokončeno. Čtyři přidělené sloty jsou volné.

| Varianta (Q / min side*pred, grace100ms) | F1 | F2 | F3 | F4 | F5 | WF součet | Δ IFJ | Párové výhry | Pokuta | Max fold DD | Full R2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| IFJ baseline | 31793 | 51006 | 40462 | 23242 | 25179 | 171682 | 0 | — | 250 | 3311 | unavailable |
| FIFO disabled | 31793 | 51006 | 40462 | 23242 | 25179 | 171682 | 0 | exact parity | 250 | 3311 | unavailable |
| 0 / 0.0 | 31527 | 50596 | 39631 | 23581 | 25138 | 170473 | −1209 | 1/5 | 250 | 3311 | unavailable |
| 0 / 0.2 | 31423 | 50613 | 39613 | 23306 | 25087 | 170042 | −1640 | 1/5 | 250 | 3311 | unavailable |
| 25 / 0.0 | 31432 | 50946 | 39514 | 23181 | 15578 | 160651 | −11031 | 0/5 | 250 | 4614 | unavailable |
| 25 / 0.2 | 31487 | 51013 | 39620 | 22906 | 15272 | 160298 | −11384 | 1/5 | 250 | 4614 | unavailable |
| 100 / 0.0 | 31135 | 50647 | 40044 | 22345 | 15224 | 159395 | −12287 | 0/5 | 200 | 4614 | unavailable |
| 100 / 0.2 | 31190 | 50890 | 39928 | 22657 | 14975 | 159640 | −12042 | 0/5 | 200 | 4614 | unavailable |

Baseline 509057 lotů, nejlepší retence 504389, ostatní 499131–505819.
Vyšší Q allowance nejvíce škodí F5; při Q25/100 také DD 4614 přesahuje
předem daný limit 4138.75. Menší penalta při Q100 nevyvažuje pokles PnL.
Nejde jen o jednu vybranou epizodu F2: nejlepší Q0 varianta prohrává ve
F1/F2/F3/F5. Překrývající se train prefixy a jedna páska nejsou nezávislé
replikace a nepoužíváme je pro tvrzení o statistické významnosti.

Výsledek vyvrací **tento způsob využití fronty**: ponechat konzervativnější
quote a po dobu retence nevyslat replacement/topup. Neprokazuje nulovou hodnotu
queue pozice pro každý způsob exekuce. Změna ovlivňuje účast i další inventory
a IOC rozhodnutí. Bez fill logů jsme nerozlišili příčinu mezi ztracenými
obchody, následnou adverse selection a změněnou inventory cestou; podle
stop pokynu se kvůli tomu nespouští další ekonomické ablace.

Full-tape API je podle nového pokynu uživatele **odloženo**; full PnL všech
variant je unavailable s tímto důvodem. Zamýšlená celá veřejná R2 má
`[67,5999996014)` us, jeden souvislý účet. Historických IFJ ~469088 není full
výsledek žádného z těchto kandidátů ani součet WF. Celá veřejná R2 je
exponovaná, nikoli independent holdout. Žádný full replay se nepouštěl lokálně.

WF foldy jsou samostatné resetované replaye, nikoli rozdíly PnL z kontinuálního
účtu. Přesné `[start,end)` us: F1 `[1350000041,1800000032)`, F2
`[1800000032,2250000024)`, F3 `[2250000024,2700000016)`, F4
`[2700000016,3150000008)`, F5 `[3150000008,3600000000)`.
Součet `[1350000041,3600000000)` není full-tape PnL.

### Důkazy a reprodukce

- [Remote map](../evidence/r2-ifj-fifo/remote-map.json): všech 8 job→remote run→
  client run→source SHA, konkrétní foldy, loty/risk a explicitně chybějící full.
- [Screening a stop](../evidence/r2-ifj-fifo/wave1-decision.json): všechny
  párové delty, všechny kandidáty včetně ztrátových, `continue_registered_grid=false`.
- [Disabled parita](../evidence/r2-ifj-fifo/remote-disabled-parity.json):
  exact souhrnné metriky i všech 5 PnL curve hashes. Vlastní parent baseline
  znovu 171682, stejně jako čerstvý koordinátorův repeat.
- [Ověření](../evidence/r2-ifj-fifo/verification/result.json): 11 native +
  11 Python engine testů, byteově shodné public/private traces; 11 policy
  testů nad skutečně generovaným souborem. Podprahová/disabled chování,
  unknown fronta, partial/mismatch, TTL, cancel-sent, gate/ro/unwind,
  původní MAX_DEPTH, obě strany a AST identita nezměněných modulů.
- [Generátor](../../research/r2_ifj_fifo_20261107/generate.py) reprodukuje
  přesně všech 26 preregistrovaných source identit; změny by vyžadovaly nový
  candidate. [Bounded uploader](../../research/r2_ifj_fifo_20261107/run_wave.py)
  používá jen ověřené POST/GET jobs, max4 slots a výslovně blokuje wave2 po stopu.

Centrální `experiments/runs/client-ifj-fifo-*` uchovávají předuploadový
request, přesný frozen source, receipt, vrácený remote výsledek a samostatný
full/section ekonomický report. Jsou označeny `remote-http-client-receipt-v1`;
nepředstírají původní worker build/environment/fit archive. Původní serverové
archivy přes API dostupné nejsou. Dataset/source/settings/fold parity je
ověřená na skutečně přijatých HTTP výsledcích; capability URL není v Gitu,
reportech ani logu. Žádný pokus o submission.

Registrace byla commitnutá na přidělené větvi před ekonomikou (`edce847b`),
zdroje před uploadem `25c11016` a transportní oprava `0361a2f0`. O registraci
a integraci do main byl požádán IFJ koordinátor; tento checkout dirty main
neměnil. Začlenění do main zde zatím není prohlášeno za hotové.

První lokální spuštění uploaderu selhalo na syntaxi ještě před HTTP; chybný
i opravený commit zůstává v historii, [záznam](../evidence/r2-ifj-fifo/transport-preflight-failure.json).
Žádný ekonomický běh tím nebyl skrytý nebo přepsaný. Zdrojový FIFO proof
od pomocníka je zachovaný a přenosná kopie byla rootem znovu spuštěna.

| UTC / pokus | Kdo / model / effort | Skutečný výsledek |
| --- | --- | --- |
| před ekonomickou registrací | Dominik Huml / gpt-6.1-sol / xhigh | přesný parent SHA ověřen, původní jump archivován |
| source a syntetický kontrakt | Dominik Huml / gpt-6.1-sol / high | 11 native +11 Python PASS, plná trace parity |
| adversariální návrh | Dominik Huml / gpt-6.1-sol / high | návrh; root odmítl zahrnout lepší ceny do FIFO a odmítl vedlejší risk rewrite |
| 21:54 remote baseline / disabled | Dominik Huml / gpt-6.1-sol / xhigh | 171682 obě, exact 5 curve hash parity |
| 21:55 první šestice | Dominik Huml / gpt-6.1-sol / xhigh | všech 6 pod baseline; STOP, 18 unrun, archive |
