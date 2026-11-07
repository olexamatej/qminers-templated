# Opakující se hodiny obnovy kotací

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
| ID / round | r2-20261107-225200z-niche-refresh-clock / 2 |
| Team member / model / reasoning effort | Dominik Huml / gpt-6-astra / high |
| Parent coordinator | Dominik Huml / gpt-6.1-sol / xhigh |
| Registrace | 2026-11-07, před novým měřením této vlny |
| Baseline | research/ifj_niche_wave_20261107/baseline_181377.py SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e |
| Branch | Tool-managed experiment worktree; actual branch recorded by worker |

## 1. Hypotéza

Stabilní veřejně odhadnutelná perioda cancel/requote může varovat před repricingem dříve než běžný price forecast.

R2 hash88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Výzkum pouze train. Levná diagnostika nejprve prefix do1350s; všechny labely končí před cutoff. Ekonomické běhy pouze autorizovaným vzdáleným runnerem, standard5expanding folds/init0.375, stejné account reset/latency/risk settings. Žádný full API vývoj, nový holdout nebo competition submission.

Nejdřív jeden konkrétní veřejně kauzální mechanismus a negativní kontrola; pracovník před prvním měřením doplní konkrétní feature, label a stop rule. Nejvýše2enabled varianty a1fresh baseline, žádný grid. Pokud fresh kontrola nereprodukuje181377, nejdřív vyřešit rozdíl identity. Úspěch30k pouze při skutečné delta>=30000 proti identické baseline; menší přínos zůstává dílčí. Orientační contribution gate:>=2%,>=4/5pairedwins, penalty<=baseline+250, max sampledDD<=1.10baseline. Slabý nebo nekauzální první test znamená stop.

## 2. Mechanismus a ověření

Navržený, neověřený. První praktický důkaz má přednost před širokým čtením. Pracovník zachová model/source/data identity, přesné atributy gpt-6-astra/high, všechny neúspěchy, source snapshots a skutečné výsledky. No-action recorder musí vypnout všechny akční větve včetně IMPJ a odmítat send/cancel/modify. Změna execution vyžaduje ověření pending/latency/FIFO, nikoli pouze lepší proxy label.

## 3. Výsledky

Prefixový test dokončen, periodic-clock gate neprošel; rozhodnutí archive. Ekonomické WF běhy not run, full unavailable. Podrobné skutečné výsledky jsou níže.

## Předregistrace konkrétního testu (před měřením)

Skutečná větev `t3/9130ecef`, výchozí HEAD `c9e03b8c834c69179d5002e200b9ee8f3311f8e8`. Autor Dominik Huml / gpt-6-astra / high; obě Git identity ověřeny z konfigurace.

**Jeden mechanismus:** lokální renewal clock nejbližší cenové kohorty. Veřejný stav je poslední změna best bid / best ask a aktuální čas. Feature je stáří stejné ceny na dané straně (reset při každé změně), nikoli absolutní čas dne nebo identita účastníka. Za cenu kohorty nepovažuji identitu konkrétní objednávky. Z cache market-only vezmu pouze ts/bid/ask v prefixu <1350s. Fit [0,900s), dopředný test [900,1350s); žádné labely přes hranici. Pravidelné kauzální vzorkování každých5ms, poslední známá kniha. Label: jakákoli změna ceny dané strany v (t+5ms,t+25ms], tedy až po aktivační latenci. Hazard dle stáří v předem pevných20ms buňkách do1s a overflow; jde o jeden histogram, ne obchodní threshold grid.

Vyberu jednu nejrizikovější age buňku na fitu (alespoň500 časových expozic). **Stop rule:** její lift musí být >=1.5 na dopředném testu vůči základní četnosti i vůči rozbité lokální fázi (age řada posunuta o10s pouze pro negativní kontrolu), alespoň200 test expozic, a peak věku ve všech třech300s fit blocích musí zůstat do20ms od globálního peaku. Široká monotonní závislost na věku sama neprokazuje periodický clock: peak nesmí být první ani overflow buňka. Při kterémkoli selhání STOP bez ekonomických kandidátů. Podmíněný hazard je nejlevnější rozlišující test; FFT není nutný, pokud už hazard nestabilní.

Případná jediná enabled varianta smí pouze před lokálním nebezpečným oknem odložit nový agresivní vstup o25ms; nemění plošně pasivní účast. Směrový užitek a pending/5ms integraci bych ověřil před odesláním; samotný hazard není PnL. Ekonomický gate zůstává výše, max1 kandidát + fresh přesná baseline. Dokud screen neprojde, ekonomika not run.

Novost: coverage index odkazuje D03 (časování událostí) a audit AstraA uvádí R1 AC memoryless placement jako nevyřešené lifetimes. Tento test zkouší lokálně resetovaný veřejný clock s forward stabilitou a broken-phase kontrolou. Signal-conditioned IOC timing (72 dřívějších variant, nejlepší172210) řešil cooldown/zesílení forecastu, ne tento renewal clock. Není tvrzením o skutečném generátoru.

Feature verification: L0 příklady na syntetickém periodickém a memoryless ději, kauzální as-of sampling a purge labelů. Riziko: lookahead, zaměnění top-price lifetimes za lifetimes objednávek, event-time sampling bias. Ověření proti skutečnému lokálnímu analytickému skriptu; žádná změna strategie dosud.

## Naměřený výsledek a rozhodnutí

**ARCHIVE / STOP, 0 ekonomických kandidátů.** Předregistrovaný screen neprošel: maximum hazardu je v první buňce stáří0–20ms. Neobjevil se vybraný vnitřní peak odpovídající periodickému obnovování. Neznamená to důkaz absence všech hlubších order/cancel cyklů: test byl úmyslně omezený na veřejnou nejlepší cenovou kohortu. Silné shlukování repricingu po nedávném repricingu není samo periodický clock a není PnL.

| Metrika | Skutečný výsledek |
| --- | ---: |
| Prefix cache řádků / poslední timestamp | 491959 / 1349999209µs |
| Bid / ask change timestamps včetně první inicializace | 2454 / 2453 |
| Vybraný věk na fitu [0,900s) | [0,20)ms |
| Fit expozic / hazard | 13052 / 10,5884% |
| Dopředný test [900,1350s): expozic / hazard | 5156 / 8,8053% |
| Nepodmíněný test hazard | 2,8646% |
| Lift proti nepodmíněnému hazardu | 3,0738× |
| Posun fáze o10s: hazard / relativní lift | 2,3856% / 3,6911× |
| Peak věku ve třech300s fit blocích | 0, 0, 0ms |
| Interior-peak stop rule | **FAIL** |
| Ostatní4 podmínky | PASS |

Label je přítomnost alespoň jedné změny nejlepší ceny v (t+5ms,t+25ms], ne směrový markout. Časové expozice se překrývají a obě strany knihy jsou závislé; nepředstírám5156 nezávislých vzorků ani p-value. Histogram byl fitován jednou, žádný grid, další peak nebo hranice se po výsledku nevybíraly. Převést pozorovaný burst na nový vstupní filtr by byla jiná hypotéza a v tomto úkolu se netestovala.

**WF foldy / aggregate: not run.** Fresh181377 baseline nebyla odeslána, protože screen zastavil mechanismus před ekonomií;181377 zůstává jen parentem oznámená reference, nikoli mnou reprodukované měření. **Full: unavailable**, ověřené API podle zdroje poskytuje pouze5WF foldů; nové full replays navíc tento task neautorizuje. Žádný delta-PnL, penalty, DD ani30k přínos se netvrdí. Reconstruction baseline hash byl samostatně ověřen; původní byte identity uploadu zůstává neznámá. API neexportuje kompletní evaluator/backend hash; zde nebylo vůbec voláno.

### Ověření a evidence

- [screen.py](screen.py) je reusable lever: pravidelná kauzální as-of age feature, purged forward label, jediný fit histogram, tři bloky stability a broken-phase kontrola. Spotřeba posledního ověřovacího spuštění0,160s; žádný lokální ekonomický běh.
- [screen.json](evidence/screen.json) obsahuje celý51řádkový histogram i všechny stop podmínky. [command.json](evidence/command.json) zachycuje skutečný příkaz, exit0, čas a hash; [stdout](evidence/stdout.txt), [stderr](evidence/stderr.txt) jsou původní výstupy tohoto opakovaného ověřovacího spuštění, nikoli runner schema.
- L0: **6 assertions PASS**: purge před hranicí, label včetně25ms, vyloučení události přesně při5ms aktivaci, invariance vůči budoucímu suffixu, kladná periodická syntetika173ms (lift5,3228×), záporná seeded memoryless syntetika (lift1,3781×, screen FAIL). Na tyto syntetiky nebyla fitována tržní hranice.
- První syntetický pokus137ms měl nešťastnou aliasovanou kontrolu:10s modulo137ms je136ms, takže shift změnil fázi jen o1ms. Assertion správně selhala ještě před čtením market prefixu. Fixture byla změněna na173ms; definice market screenu a preregistrace se neměnily. Při nulovém hazardu kontroly se ratio uvádí null, gate se porovnává přímo bez dělení nulou.
- [provenance.json](evidence/provenance.json): Python3.13.15, numpy2.5.4, přesný script SHA256 `68686a13ab0bf54ec8ed02f284833532259ccf311c6b29bfad10c89dc46daab7`, nezávisle ověřené SHA canonical CSV a parent source. Cache nebyla znovu generována; má dodanou market-only provenienci, prefix ts/bid/ask bytes mají vlastní hash. Empty/crossed book snapshoty cache vynechává; změny uvnitř těchto mezer nejsou zachyceny. Žádný důkaz přesného pořadí interních cancel/refresh jednotlivých objednávek se netvrdí.
- Native import z připraveného sdíleného prostředí ověřen jako `simulator._engine_native` přes `python -P` a explicitní `PYTHONPATH`. První pokus bez `-P` importoval aktuální checkout a native assertion selhala; neopravoval jsem build a žádný fallback replay neběžel. Pro samotný NumPy screen se simulator nepoužívá.
- `experiment.py catalog --check`: **FAIL, stale experiments/README.md**. Sdílený katalog jsem neupravoval kvůli explicitnímu omezení výstupů jen do vlastního experiment path. Parent při integraci provede `catalog --write`; tento pracovník nepřepisuje cizí stav ani generated block.
- V průběhu práce nástroj přejmenoval branch z `t3/9130ecef` na **`t3/refresh-phase-clock`**; read-only preflight potvrdil stejný root i HEAD a pouze vlastní změny. Žádný checkout/fetch/rebase/push/merge/submission se neprováděl.

Market-only zjištění je pouze analytická evidence. Vlastní IOC by měnilo realizovanou knihu i následné fills; toto nelze napravit filtrováním user trades. Právě proto se diagnostický lift neextrapoluje do obchodního výsledku.

| Datum / autor | Pokus | Rozhodnutí |
| --- | --- | --- |
| 2026-11-07 / Dominik Huml / gpt-6-astra / high | Renewal clock, jeden předregistrovaný prefix screen a syntetiky | ARCHIVE: peak0–20ms znamená burst, interior-peak gate FAIL;0 enabled uploads |
