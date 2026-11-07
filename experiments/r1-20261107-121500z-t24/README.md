# r1-20261107-121500z-t24 — Obchodování na návrat ceny

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.adapter.json) |
| Měření | Čeká |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Silný návrat překoná spread a latenci.

Mechanismus: Round 1 campaign T24: Taker návrat. Mechanism and dependencies: D08, S14. Prior sample conclusions are not transferred.

Kritérium před měřením: Stejný risk a srovnatelné držení jako T23; všechny cykly včetně koncové pozice. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T24; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

Připraveno pouze **T24.prepare**. [strategy.py](strategy.py) začíná přesnými
bytes D08 `order_core.py` z commitu
`a2e80cb036ebbfe071a8400187680461ce1785f2` (SHA-256
`2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735`),
za nimi je jediná `BaseStrategy` podtřída `TakerReversalStrategy`.
Soubor je samostatný, konstruktor funguje bez argumentů; proměnlivý experiment
helper neimportuje. Candidate draft ani registry se nemění.

### Pevná politika a výchozí parametry

| Parametr | Default | Význam |
| --- | --- | --- |
| `deviation_ticks` | 2 | Absolutní rozdíl aktuálního mid proti minulé střední ceně; rovnost stačí |
| `history_us` | 60000000 | Klouzavé okno vzorků `[now-60s, now)` |
| `sample_us` | 100000 | Absolutní mřížka 100 ms, as-of poslední známá kniha |
| `warmup_us` | 60000000 | Čekání od prvního měřeného public callbacku |
| `hold_us` | 1000000 | Od prvního skutečného vstupního fillu do první možné exit intention |
| `cooldown_us` | 1000000 | Minimálně 1 s po skutečném návratu do flat nebo nevyplněném/rejected vstupu |
| `quantity` | 1 | Vstupní počet lots; žádné přidávání do otevřené pozice |
| `position_limit` | 20 | Worst-case cap včetně pending reservations; parametr nesmí přesáhnout 20 |
| `max_spread_ticks` | 2 | Největší povolený spread pro vstup |

Mid nad mean znamená SELL IOC na bid, mid pod mean BUY IOC na ask.
Mean používá pouze grid body striktně před aktuálním časem, včetně finální
pozorované knihy při shodném starším timestampu. Nejnovější snapshot nejdříve
uzavře minulou historii, teprve potom se může stát zdrojem budoucích vzorků.
Výpočet používá celočíselný `bid+ask`, sum a count; žádné zaokrouhlení hranice
2 ticků ani fit. Chybějící strana znamená missing sample, nikoli future backfill;
mean vynechá missing vzorky a bez jediného platného vzorku nevstupuje. V intervalu
bez callbacku zůstává poslední známá kniha as-of platná. Při defaultu je uchováno
nejvýše 600 vzorků; po velké časové mezeře se staré grid body rovnou přeskočí.

Jediná pending intention blokuje všechny další sends. Při otevřené pozici
policy po 1 s od fillu posílá IOC na opačný touch v přesné skutečné residual
quantity. Exit spread filtr nepoužívá. Chybějící exit touch znamená čekání;
nevyplněný, partial nebo rejected exit se opakuje až z dalšího public callbacku
po ukončení předchozí intention. Hold se při neúspěšném exitu neresetuje.
Private callback nejprve účtuje přes D08, potom mění pouze časování; nikdy
neposílá ani neruší příkazy. Veřejné trades účet nemění.

Výchozí risk/hold odpovídají zadání T23: IOC1, cap20, hold1s, cooldown1s,
stejný D08 účet. Přesné porovnání obou finálně zmrazených kandidátů a jejich
cyklů je úkol koordinátora; zdejší T23 na base je stále starter. Prefix knihy
rekonstruuje nezměněný runner před cold startem; feature warmup je až uvnitř
měřeného okna. EOF drain může vyplnit poslední IOC, bez nových private chains.
Otevřená koncová pozice zůstává účtovaná a engine ji oceňuje proti market
likviditě; politika nepředstírá automatické uzavření na EOF.

Engine beze změn: 5 ms/FIFO/fee0/public20, limity 100/1000 a penalty10000/s,
účet `flat-cold-start-market-history-eof-drain-v1`. Parametry lze explicitně
předat runneru, ale tato příprava nedělá sweep ani nezakládá dalšího kandidáta.

### Technické ověření

Použito feature-verification L0 + L2: řízené skutečné engine historie,
nezávislé sčítání engine trade ledgeru, kontrola účtu po každém private callbacku,
worst-case rezervace po každé události, nezávislá as-of reference a změna
syntetického suffixu. [test_strategy.py](test_strategy.py) je lokálně spustitelná
experimentová sada, hlavní discovery v `tests/` ji automaticky nenačítá.

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r1-20261107-121500z-t24 -p test_strategy.py -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -v
git diff --check
git diff b1048b1 -- simulator experiment_tools
```

## 3. Výsledky a rozhodnutí

**25/25 T24 checks a 37/37 projektových checks PASS**, bez skips.
Technické scénáře ověřují oba směry a přesnou 2tick hranici, 60s warmup,
1s hold od aktivace fillu, cooldown boundary, chybějící knihu, spread,
pending intention, no-fill IOC, partial vstup/exit, opakovaný exit,
rejection recovery, cold start, EOF residual i EOF vyplnění posledního IOC,
causal mean včetně stejných timestampů a expirace, změnu suffixu a bounded
historii po dlouhé mezeře. Čtyři generované engine historie mají seeds
11/23/47/101, vždy 80 změn knihy; default pozice nepřekročila 1 lot.

Partial scénář používá `quantity=3` pouze jako technický fixture; default IOC1
nemůže mít celočíselný partial fill. Rejection scénář jednou injektuje odmítnutí
do engine risk predicate, zbytek skutečného accept/reject/private zpracování
zůstává nedotčený. Default cap20 a jedna intention proti engine cap1000
přirozený reject negenerují. První běh měl 20/21 PASS: no-fill retry fixture
nechtěně rozšířil spread na 3, takže vstup správně blokoval spread filtr;
fixture byl opraven a sada rozšířena. Projektová sada vydala pouze existující
Dash DataTable deprecation warnings. Projektové testy používají izolované
syntetické registry/fixtures a mocked síť, žádné campaign run IDs.

Při předání této přípravy ještě neproběhlo měření na trhu. Aktuální stav je v generované části nahoře. Žádná původní páska, cache ani
D02 bulk artefakt nebyly otevřeny; žádný train/validation/final campaign běh,
kandidátní registrace, submission, síťové sdílení nebo PnL tvrzení.
S14.measure je pending; povolení T24.measure a zmrazení/registrace kandidáta
patří koordinátorovi. D02 provenance je dostupná z již ověřených summary a
coordinator-verification, ale T24.prepare ji ekonomicky nespotřebovává.

Evidence: [verification.prepare.json](verification.prepare.json).
Předávka tohoto pokusu: [handoff.adapter.json](handoff.adapter.json).
Omezení: konečné řízené historie nejsou důkaz všech stavů, sandbox serveru
nebyl spuštěn, skutečný runtime a přínos nejsou změřeny. Další test po splnění
závislostí a výslovném povolení: zmrazený train-only paired run proti T17 a
T23 se stejným účetním režimem, cap/hold, úplným fill ledgerem a koncovou pozicí.
