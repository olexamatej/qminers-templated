# r2-20261107-214000z-ifj-fifo — Podmíněné ponechání vlastní FIFO fronty

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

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

Při registraci **not run**, rozhodnutí pending. Full-tape API je podle nového
pokynu uživatele **odloženo**; full PnL každé nové varianty bude unavailable
s tímto důvodem. Historických IFJ ~469088 není full výsledek kandidáta ani
součet WF. Celá veřejná R2 je exponovaná, nikoli independent holdout.

| UTC / pokus | Kdo / model / effort | Skutečný výsledek |
| --- | --- | --- |
| před ekonomickou registrací | Dominik Huml / gpt-6.1-sol / xhigh | přesný parent SHA ověřen, původní jump archivován |
| source a syntetický kontrakt | Dominik Huml / gpt-6.1-sol / high | 11 native +11 Python PASS, plná trace parity |
| adversariální návrh | Dominik Huml / gpt-6.1-sol / high | návrh; root odmítl zahrnout lepší ceny do FIFO a odmítl vedlejší risk rewrite |
