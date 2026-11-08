# Event scorecard: plán integrace do eval projektu

Stav: návrh, bez implementace. Sepsáno 8. listopadu 2026.
Autor: Dominik Huml / `gpt-6.1-sol` / `high`.
Plán vychází z inspekce zdrojů na `37cf941e`; dokument je publikován nad
`dfc8299b`. Níže uvedené nové moduly, příkazy a formáty jsou navržené rozhraní,
nikoli dostupné funkce. Nevznikly nové ekonomické běhy ani ověřená implementace.

## 1. Cíl a dohodnuté výchozí nastavení

Přidat znovupoužitelnou vrstvu nezávislou na kole:
katalog tržních událostí → kauzální trigger log → párová atribuce PnL → scorecard.
Má vysvětlit, kde kandidát proti baseline získává a ztrácí, včetně falešných
spuštění a interference s běžným market makingem.

**Walk-forward zůstává brána:** pět expanding foldů, počáteční podíl 0,375,
`experiment.py run` bez `--split`, pouze registrovaný train. Scorecard je
diagnostika, nikoli náhrada benchmarku ani automatické povolení promotion.

- Hlavní katalog: pohyb alespoň 30 ticků během nejvýše 2 s.
- Prahy 15 a 50 ticků jsou samostatné kontroly citlivosti. Výsledky různých
  katalogů se nesčítají ani se podle PnL nevybírá nejvýhodnější definice.
- `t0` je první dosažení prahu. Začátek měřeného pohybu se uloží zvlášť.
- Okno PnL je `[t0−5 s, t0+30 s]`.
- Interval zásahu triggeru je od 5 s před začátkem pohybu do 2 s po `t0`.
  Pozdější spuštění není zásah; dostane příznak „opožděné“.
- Cena falešných startů je v první verzi časová atribuce. Kauzální odhad
  vyžaduje samostatnou volitelnou ablaci.
- R2 je výslovně požadovaná retrospektivní studie exponovaných dat. R3 má v tomto
  zadání povolený pouze train. Zpráva v jiném vlákně o dřívější expozici sama
  nepovoluje otevření další partition touto diagnostikou.

### Existující práce a souběžné větve

Využít existující `experiment_tools/evaluation.py`: frozen requesty, foldy,
samostatné účty, `pnl.csv`, hashe výstupů a lifecycle observerů.
`iteration.py` již poskytuje přesného měřeného rodiče, screening a triáž.

Převzít součásti prototypu z
[R2 oversize studie](t3-thread://v1/mcp:c9d5e5f4-9c52-4324-a2c7-d22af8baffd1),
větev `t3/band-breach-exploit`, experiment
`r2-20261108-002000z-band-breach-jump`: recorder a detekci z `tools/record.py`
a `detect.py`, rozdílové přírůstky z `attrib.py`, replay a log z `replay_full.py`.
Zachovat původní evidenci i autorství. Při integraci zohlednit aktuální archivaci
Round 2 pod `archive/round2/`; neobnovovat starý aktivní R2 katalog.

Prototyp nelze jen přejmenovat: používá `/tmp/bigj`, přenáší cenu přes neplatnou
knihu, počítá zásah podle dlouhého okna PnL a nemá výhradní přiřazení překryvů.
V jeho 18 hlavních událostech se jeden pár oken skutečně překrývá.
Výsledky a trigger logy jsou archivované; 1s křivky při inspekci zůstávaly
v `/tmp/bigj/full`. Zajistit jejich zachování jako první krok implementace.

Navázat také na historické `r2_diagnostic_tools` (FIFO), `r2_jump_risk`
(kauzalita, latence a neplatná kniha), `r2_market_anatomy` (zotavení),
`experiment_evaluation` a `evaluation_protocol`. FIFO ani fill markout nejsou
likvidační ocenění simulátoru. Dosavadní `tails.json` není tento event katalog.

Souběžně běží
[R3 ladder: rychlé paralelní ablace A–D](t3-thread://v1/mcp:c5569d1d-c486-469b-a1de-288a0c8b30d2)
a [R3 iterace](t3-thread://v1/fb724e0f-060e-4aa0-a8a4-d12430323f77).
Jejich krátké rozklady oken lze později převzít jako spotřebitele společné vrstvy.
Publikace tohoto plánu nemění jejich kód, běhy ani vlastnictví souborů.

## 2. Architektura a uložení

Nové moduly umístit přímo do `experiment_tools/`, aby je zachytil současný
mechanismus snapshotování zdrojů.

| Modul | Odpovědnost |
| --- | --- |
| `partition_access.py` | Jediné rozhodnutí, které partition a rozsahy smí operace otevřít. |
| `events.py` | Replay bez obchodování, deterministický katalog a retrospektivní charakteristiky. |
| `trigger_observer.py` | Záznam deklarovaných spuštění během skutečného replaye. |
| `event_scorecard.py` | Čistý výpočet atribuce, párování triggerů a souhrnů; nespouští backtesty. |

Dashboard i CLI používají tentýž loader a výpočet; žádný druhý detektor v UI.

| Umístění | Obsah |
| --- | --- |
| `experiments/events/<dataset>/<catalog-id>/` | Neměnný `manifest.json` a kanonický `events.jsonl`. |
| `experiments/runs/<run>/folds/<n>/` | Volitelné `triggers.jsonl`, později `equity.csv`; hashe v příslušném outcome. |
| `experiments/diagnostics/<scorecard-id>/` | Request s oběma rodiči, `summary.json`, `events.csv`, `triggers.csv`, hashe vstupů a výstupů. |
| `experiments/diagnostics/replays/<id>/` | Souvislý diagnostický replay s vlastním requestem, výsledkem a křivkami. |
| Stávající disposable cache | Objemná callbacková BBO řada a mezivýsledky; nikoli jediná kopie evidence. |

Scorecard je párová a závisí na baseline. Nebude přepisovat původní `outcome.json`.
Záznam běhu a generovaný katalog ji dohledají podle rodičovských ID v manifestech.
Rozlišit dokončenou či selhanou diagnostiku, chybějící vstupy a nedostatečnou
historickou provenienci. Chybějící trigger log neznamená nula spuštění.

## 3. Navržená rozhraní

Následující příkazy zatím nejsou implementované:

```bash
experiment.py events build --dataset <sha> --partition train --spec <events.json>
experiment.py scorecard <candidate-run> --baseline <baseline-run> --catalog <catalog-id> --write
experiment.py run --config <candidate.json> --observe-triggers
experiment.py batch --study <published-study.json> --workers 4
experiment.py compare <candidate-run> --baseline <baseline-run> --event-catalog <catalog-id>
experiment.py focus --baseline <baseline-run> --event-catalog <catalog-id>
experiment.py replay --config <candidate.json> --through train
```

- `events build` vytváří katalog jen v povoleném rozsahu.
- `scorecard` bez `--write` pouze vypočítá a vypíše výsledek.
- `compare` a `focus` nic nespouštějí ani nezapisují; používají společný loader
  a kalkulátor. Neoslabují existující kontroly srovnatelnosti.
- `run --observe-triggers` přidá log ke skutečně měřeným foldům.
- `replay` má vlastní protokol `continuous-diagnostic-v1`, explicitní rozsah
  a jeden účet. Nebude se vydávat za walk-forward ani za historický `--split`.
  Více partition vyžaduje explicitní oprávnění pro celý rozsah.

### Dashboard

Přidat čtecí endpointy `/api/event-catalog` a `/api/event-scorecard`. Vrátí
identitu katalogu, rodičovské běhy, stav integrity, souhrn, foldy a řádky událostí
i spuštění. HTTP GET nebude vytvářet perzistentní diagnostický artefakt.

- Compare: Δ uvnitř/mimo, pokuty, spuštění, hit rate, falešné starty, nejhorší event.
- Detail běhu: dostupné scorecard, baseline a odkazy na artefakty.
- Detail scorecard: tabulka událostí/triggerů a křivka ΔPnL se zvýrazněnými okny.
- Walk-forward: oddělené foldy a souhrn atribucí, žádná fiktivní souvislá křivka.

Invalidovat dashboardovou cache při přidání nebo změně diagnostického artefaktu.
Cizí WIP `WalkForwardView.tsx` v hlavním checkoutu nejprve zohlednit jako
integrační závislost. Do hlavního checkoutu ani paralelních worktrees nezapisovat.

## 4. Definice katalogu, trigger logu a atribuce

### Katalog

Původní pásku přehrát bez našich objednávek. Katalog nesmí záviset na knize
ovlivněné kandidátem a je společný pro všechny strategie.
Specifikace zmrazí práh, dvousekundové okno, pětisekundový odstup opakovaných
detekcí a pravidla neplatné knihy. Zachovat pořadí callbacků při shodném času;
midpoint reprezentovat celočíselně v půlticích.

Událost uloží stabilní ID, timestamp i pořadí řádku pro `t0` a počátek pohybu,
směr, velikost při dosažení prahu, bid/ask a spread po skoku, následný pohyb
a zotavení na horizontech 0,1 / 1 / 5 / 30 s. Uložit příznaky neúplného horizontu,
mezery v knize a oříznutého okna.

Prázdná nebo překřížená kniha přeruší historii detektoru. Nedoplňovat cenu
budoucí ani poslední známou hodnotou přes neplatný úsek. Počet mezer vykázat.
Retrospektivní charakteristiky označit jako diagnostiku; strategie ani fit
adaptéry katalog nedostanou.

### Kauzální trigger log

Instrumentovaná standalone strategie deklaruje vlastní malou metodu
`_record_event(...)` s prázdným tělem. Při rozhodnutí spouštěče ji zavolá;
runner před replayem připojí zapisovací sink. Nezavádět závislost na nové metodě
oficiálního `BaseStrategy`.

Záznam obsahuje pořadí, `timestamp_us`, overlay, ID epizody, druh záznamu
(detekce, odeslání, blokování, začátek exitu, konec epizody), směr pohybu,
směr obchodu, požadované množství a důvod blokování.
Detekce, odeslaná objednávka a fill jsou odlišné počty. Zalogovat i detekci
zablokovanou kapacitou/risk pravidlem; neodhadovat trigger zpětně z objednávek.

V odevzdávaném souboru zůstane metoda no-op: žádný souborový přístup, import eval
projektu nebo rostoucí seznam. Návratová hodnota neovlivňuje obchodní rozhodnutí.

Stejný hook použije native engine a Python reference. Neobcházet fingerprinty
akcelerovaných strategií. Změněný callback může běžet běžnou cestou nad native
enginem; instrumentace nesmí vynucovat Python engine.

### Párová atribuce

Baseline a kandidát musí mít totožné podmínky replaye a přesný časový plán.
Pro každý samostatný účet počítat `D_i = PnL_candidate_i − PnL_baseline_i`
a přírůstky `d_i = D_i − D_(i−1)`; před začátkem účtu je rozdíl nula.

- Ověřit shodu timestampů, dokončení účtu a posledního bodu s výsledným PnL.
- Pro vzorkované hranice jednotně použít `(a,b]`, tedy rozdíl kumulativních
  křivek na hranicích. Jde o 1s vzorkovanou atribuci, ne milisekundové účetnictví.
- Každý přírůstek patří jedné události nebo zbytku mimo události.
- V překryvu přiřadit přírůstek nejbližšímu `t0`, při shodě dřívější události.
- Tabulka ukáže Δ celého okna i výhradně přiřazenou Δ. Sčítá se jen druhý sloupec.
- Okna oříznout na příslušný účet. Nepřenášet PnL ani inventář mezi foldy.
- Události v počátečním fitovacím prefixu nemají WF obchodní skóre.
- Zachovat EOF konvenci: poslední bod obsahuje finální PnL včetně doběhu pending
  akcí. Uvést také skutečný konec enginu.

Povinný invariant:

```text
Σ ΔPnL výhradně přiřazené událostem + ΔPnL mimo = ΔPnL celkem
```

### Zásahy a falešné starty

Trigger přiřadit nejvýše jedné události v dohodnutém užším intervalu. Uložit
náskok/zpoždění a oba směry; fade není chybná detekce jen kvůli opačnému obchodu.
Hit rate je zásahy / klasifikovatelná spuštění. Zvlášť uvést pokrytí událostí
a podíl ziskových událostí. Pokud budoucí klasifikační interval na konci účtu
není dostupný, spuštění označit jako cenzorované.

Pro cenu falešných startů sjednotit jejich okna `[trigger−5 s, trigger+30 s]`,
vykázat podepsanou ΔPnL a pokutu a zvlášť jejich překryv s event okny.
Tuto atribuci znovu nepřičítat k hlavnímu rozkladu a nenazývat kauzálním nákladem.
Volitelná ablace může potlačit falešné starty podle offline klasifikace:
výslovně retrospektivní diagnostika, nikdy kandidát k odevzdání.

### Cash, ocenění a pokuta

První verze používá `pnl.csv` a celkovou pokutu; nedostupné složky po oknech
označí jako nedostupné. Poté přidat volitelný `equity.csv` na stejných vzorcích:

```text
timestamp_us, cash, inventory_value, breach_penalty, pnl
pnl = cash + inventory_value − breach_penalty
```

Ocenění je sweep proti market knize podle enginu, nikoli midpoint ani budoucí
fill markout. Existující markout observer zůstane samostatný pohled.

Souhrn scorecard obsahuje celkovou Δ, Σ uvnitř/mimo, složky tam, kde jsou
dostupné, absolutní i přírůstkovou pokutu, nejhorší event, počty detekcí/odeslání,
hit rate, cenzorování a atribuci falešných startů, vždy po verzi a foldu.

## 5. Zavřené partition a reprodukovatelnost

Výchozí oprávnění je pouze registrovaný train. Nová vrstva nesmí převzít
předpoklad dashboardu, že stačí zamknout test.

Otevření další partition vyžaduje neměnný záznam: dataset, hash partition
manifestu, kampaň, účel, povolený rozsah a odkaz na explicitní rozhodnutí.
Existující `runtime.json` kampaně na záznam odkáže; nevytvářet druhý mutable
registr stavů. `initial_exposure`, existence souboru, starého výsledku nebo
testového openingu nejsou univerzální oprávnění k nové diagnostice.

Přístup kontrolovat před otevřením ekonomických vstupů, i při čtení cache nebo
scorecard; worker znovu ověří zachycené oprávnění. Reader skončí na povolené
hranici před zpracováním cen dalších řádků. Přesahy zotavení/oken oříznout nebo
označit za neúplné. Nenabízet obecný přepínač `--allow-test`.

Pro R2 zaznamenat doloženou expozici celé pásky a uživatelské zadání retrospektivy.
Původní manifest a jeho počáteční expozici neměnit.
R3 v tomto zadání omezit na train `[1095, 3600000000)` µs.

Manifest katalogu obsahuje dataset SHA-256, hash partition manifestu, rozsah,
specifikaci detektoru, verzi formátu, zdroje a konfiguraci replaye. ID vznikne
z kanonických vstupů bez času vytvoření.
Scorecard zachytí oba requesty, hashe křivek/triggerů, katalog, účetní protokol,
definici oken a verzi výpočtu. Změna vstupu znamená novou identitu; cache hit
ověřuje obsah. Využít existující atomické publikování a cache mechanismus.

Zachovat přísnou srovnatelnost. Změna runtime observeru nebo enginu vyžaduje nové
candidate snapshoty a odpovídající baseline; staré výsledky nepřepisovat.
Zachovat native source-hash invalidaci a po změně enginu znovu sestavit backend.

## 6. Ověření podle feature-verification

Použít globální `feature-verification`, L1 vlastnosti, L2 historii přístupu
a omezené L3 scénáře publikace. Nezakládat pro tuto změnu retained formální model.

| Pravidlo / riziko | Metoda a očekávaný výsledek |
| --- | --- |
| Ztracená/dvojitá atribuce | Generované křivky: součet událostí a zbytku rekonstruuje celkovou Δ v numerické toleranci; zahrnout překryvy, záporné hodnoty, první a EOF bod. |
| Definice eventu | Ruční pásky na hranici prahu a 2 s, oba směry, stejné časy, cooldown, neplatná kniha, neúplné zotavení; deterministický kanonický výstup. |
| Zavřená partition | Bez oprávnění odmítnout build, import, scorecard i HTTP, také při existující cache nebo podvrženém rozsahu. |
| Budoucí suffix | Změna cen zavřeného suffixu nemění katalog train ani jeho diagnostiku a nevytváří callback za hranicí. |
| Observer neovlivní chování | Zapnuto/vypnuto: stejné výsledky, PnL a objednávkové/private streamy; native/Python parita včetně blokovaného triggeru a EOF exitu. |
| Párování | Zásah, opoždění, více eventů/triggerů a cenzorování; žádné dvojité přiřazení. |
| Složky equity | Každý vzorek i atribuční okno splní cash + ocenění − pokuta = PnL. |
| Neúplné artefakty | Přerušení publikace a řízené souběžné vytvoření téhož katalogu; poškozený obsah odmítnout, retry zachová neměnnost. |

Rozšířit existující eval, batch, iteration, catalog, observer a dashboard testy.
Použít projektový `unittest` runner, `catalog --check`, relevantní native testy
a frontendové `test`, `lint`, `build`. UI ověřit i ve skutečně běžící aplikaci.
Testování implementace je plánované, nikoli provedené tímto dokumentem.

## 7. Fáze implementace

1. **Užitečný celek na R2:** zachovat dočasné křivky a zdroje prototypu, přidat
   read-only import a novou atribuci. Přepočítat hlavní katalog, vypsat CLI
   tabulku baseline/overlaye a uložit diagnostiku s invariantem součtu.
   Historickou provenienci označit poctivě; nový hash nedokazuje staré prostředí.
2. **Obecný katalog a replay:** společná kontrola partition, deterministické
   katalogy a `continuous-diagnostic-v1`; ověřit R2 a odmítnutí R3 validation/test.
3. **Trigger log:** hook v `run`/`batch`, převod BIGJ instrumentace, neovlivnění
   obchodování a Python/native parita.
4. **Složky a triáž:** `equity.csv`, napojení `compare`, `focus`, run detailu
   a generovaného katalogu.
5. **Dashboard a studie:** stejné výsledky v UI a kontrolovaný předem zmrazený
   grid. Leaderboardový nástroj je samostatné volitelné rozšíření.

Každá fáze končí použitelným výsledkem a vlastní verifikací.
Historický import nenahrazuje chybějící walk-forward.

### Předem zmrazený grid

`idea` dnes kopíruje rodiče a zachovává plán/parametry/seed. `batch` izoluje běhy
a hlásí chyby. `focus` ukazuje párové foldy, risk, opakování a koncentraci.
Nevynucují však úplný předem deklarovaný grid ani plato.

Doplnit neměnný `study.json`: baseline, katalogy, konfigurace, maximální počet
konfigurací, ekonomický předpoklad, risk budget a pravidlo plata.
`idea --event-study` připraví draft; publikovanou studii zachytit jako artefakt
kandidátů. `batch --study` odmítne konfiguraci mimo seznam a vykáže všechny
položky včetně chybějících, selhaných a opakovaných běhů.
`focus` přidá eventové důvody a předem definované sousedství parametrů;
samotná scorecard nezmění výsledek na `advance`.

Grid odvodit před měřením z přibližného bodu zvratu:

```text
m_BE ≈ (10000 × doba_mimo_pásmo + náklady_vstupu_a_výstupu(Q)) / Q
```

Použít realisticky dostupné množství a cenu průchodu knihou, nikoli pouze
požadované loty a nominální spread. Interferenci s makerem ověřit párovým replayem.

### Leaderboard

Prototyp již uchoval R2 `series.json`, dekodér a originální HTML; při inspekci
byla uložená série bajtově shodná s `/tmp/qlb/series.json`. Na tento archiv odkázat.
Pro další kola lze přidat importér a úložiště
`experiments/evidence/leaderboards/<round>/<source-hash>/`: originál, kalibrace
os, dekodér, řada a kontrola finálních hodnot.

Leaderboard má 25s rozlišení a vlastní časovou osu, zde do 12000 s.
Jeho okna nespojovat timestampem s lokální 6000s R2 páskou.
Srovnání týmů patří do samostatné retrospektivní studie.

## 8. Následné experimenty a rozhodnutí

| Kandidát | Otázka |
| --- | --- |
| IFJ bo0036 a HB5 | Kolik vlastního PnL vzniká uvnitř/mimo eventy? Oddělit historický souvislý replay a společný WF. |
| Shock guard | Zlepšuje velké eventy nebo běžné MM? Jak drahá jsou spuštění mimo eventy? |
| IFJ stage 9 | Oddělit četnost triggerů, dobu nad pásmem, pokuty a maker interferenci. Při chybějícím logu označit instrumentovaný replay jako nové měření. |
| BIGJ oversize | Převzít všech 24 konfigurací i vypnutou kontrolu. Prototyp hlásí záporné souvislé výsledky a chybějící WF; nejde o ověřenou bránu. |
| R3 | Nejdřív train katalog a baseline anatomie; potom rozhodnout o přenosu mechanismu. |

Doporučené pořadí dalšího výzkumu: bo0036/HB5 a existující BIGJ evidence,
potom shock guard. Konkrétní nové replaye, číselné risk budgety a přenos na R3
vybereme společně před měřením. Tyto výzkumné volby neblokují infrastrukturu.

Nově registrované studie a běhy: Dominik Huml / `gpt-6.1-sol` / `high`.
Původní autorství a research historii zachovat. Implementovat ve vlastním worktree,
bez zápisů do hlavního checkoutu a bez submission do Arény.
