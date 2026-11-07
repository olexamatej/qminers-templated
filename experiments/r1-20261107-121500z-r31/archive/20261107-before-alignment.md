# r1-20261107-121500z-r31 — Srovnání s náhodným filtrem

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.prepare.json) |
| Měření | Vynecháno |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T130603288941Z-dba617f14733](../runs/20261107T130603288941Z-dba617f14733/outcome.json) | r1-20261107-121500z-r31-C001 | 362e8208 / train | Dokončeno | -325 | 833 | 0 |
| [20261107T130604053025Z-0ba359797640](../runs/20261107T130604053025Z-0ba359797640/outcome.json) | r1-20261107-121500z-r31-C002 | 362e8208 / train | Dokončeno | 722 | 788 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Informace ze signálu pomůže více než prosté omezení obchodování.

Mechanismus: Round 1 campaign R31: Náhodný filtr. Mechanism and dependencies: T18, T21. Prior sample conclusions are not transferred.

Kritérium před měřením: Kauzální náhodný filtr s předem danými seedy 11/23/47 a přibližně stejnou aktivitou z train; všechny výsledky. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: R31; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

R31.prepare připravuje samostatný `RandomizedMakerStrategy` v [strategy.py](strategy.py).
Parent je přesný T18 zdroj z commitu `43532f0bdfd8b2ffdf3c98eaee08f519d9a07256`;
SHA-256 parent souboru `dfb587c0b8068b6db20463c1c93cca06c12255bd21a8841dcfc69060dc6e0732`.
D08 core z `a2e80cb036ebbfe071a8400187680461ce1785f2` je byte-identický prefix;
SHA-256 `2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735`.
Žádný runtime import experimentu/helperu. Pouze veřejné `simulator.models`
a `BaseStrategy`; integer xorshift32 nepřidává import standardní knihovny.
Lokální AST kontrola není důkaz přijetí deployed sandboxem.

Výchozí T18 parametry zůstávají `quantity=1`, `position_limit=20`,
`quote_offset=0`, `refresh_us=100000`. Nové explicitní parametry jsou
`seed=11`, `buy_probability=0.5`, `sell_probability=0.5`.
**Obě pravděpodobnosti 0.5 jsou pouze draft; nejsou kalibrované ani vybrané
měřením.** Seed je unsigned 32-bit integer. Předem plánované budoucí varianty
jsou všechny tři seeds **11 / 23 / 47** se stejnými centrálně kalibrovanými
pravděpodobnostmi. `candidate.json` je pouze nepublikovaný draft pro seed 11;
koordinátor později vytvoří a registruje všechny tři přesné kandidáty.

První public callback je refresh, další při `now_us >= next_refresh_us`.
Na každém refresh se provede právě jeden xorshift32 krok pro každou stranu,
v pořadí buy/sell. Počáteční stav je `(seed XOR 2654435769) or 1` pro buy,
`(seed XOR 608135816) or 1` pro sell; xorshift posuny jsou 13/17/5,
mask 4294967295, uniform draw `state / 4294967296`, eligibility `draw < p`.
Stavy zůstávají 32-bit; neukládá se historie. RNG kroky se provedou i při
chybějícím touch, pending cancel, nedostatku kapacity nebo p=0/1. Private
callbacky a public callbacky mezi refresh RNG ani eligibility nemění.

Cena a lifecycle jsou T18: agregovaný market-only touch; vlastní orders
nejsou signál. Neschválená strana na refresh pošle nejvýše jeden cancel.
Schválená beze změny ceny ponechá queue priority. Pending send/cancel a
resting residual vždy rezervují kapacitu; návrat eligibility před potvrzením
cancelu nikdy nevytvoří další order na stejné straně. Replacement až po
terminal potvrzení a dalším refresh. Chybějící touch ruší ihned i mezi refresh.
Private callback pouze účtuje core; EOF pouze doběhne pending akce.

### Rozhraní čítačů pro T21 kalibraci

- `refresh_count`: každý způsobilý public decision refresh, i při prázdné knize.
- `opportunity_count[Side.BUY/SELL]`: refresh s platnou kladnou target cenou
  na příslušné straně, **před** kontrolou inventory, live/pending order a kapacity.
- `eligible_count[side]`: taková opportunity schválená náhodným filtrem.
- `missing_touch_count[side]`: refresh bez platné target ceny;
  `opportunity_count[side] + missing_touch_count[side] == refresh_count`.
- `send_count`, `cancel_count`: skutečně vydané požadavky, nikoli eligibility
  nebo potvrzené cancely. Core obsahuje inventory/cash/fill/capacity counters.

T21 byl při přípravě v tomto i coordinator checkoutu stále starter bez
čítačů. Proto **shoda s finálním T21 rozhraním není ověřena**. Koordinátor
musí sladit stejné denominátory, refresh/market-only/price validity pravidlo
a zachycení counterů z reálné instance; frozen runner countery automaticky
nepublikuje. Poté z autorizovaného T21 TRAIN vezme pro každou stranu
`p_side = T21 eligible_count[side] / T21 opportunity_count[side]`.
Nulový denominator je chybějící předpoklad, nikoli implicitní 0.5.
Pokud T21 používá jiný denominator, je nutná explicitní úprava/review před
registrací kandidátů. Žádné počty ani pravděpodobnosti zde nebyly měřeny.
Shodná eligibility míra nezaručuje shodné fills, čas v trhu nebo churn;
R31 required_evidence proto stále vyžaduje pozdější srovnání skutečné aktivity
všech tří seedů bez výběru vítězného seedu.

### Technické ověření

L0 příklady a L2 omezené lifecycle historie v nezměněném enginu.
[test_strategy.py](test_strategy.py) načítá finální standalone bytes skutečným
projektovým loaderem. Obsahuje převzaté T18 kontroly s p=1 a nové příklady:
repeatability a odlišnost seeds 11/23/47; p=0/1 a samostatné strany; refresh
throttle; missing-side counters; změna eligibility během pending cancelu;
fill před cancel potvrzením a late reject. Čtyři generované historie
11/23/47/101 mají každá 300 syntetických market eventů, p=0.5, quantity=1.
Po každém callbacku se kontroluje nejvýše jedno ID na stranu, pending worst-case
expozice a přesné účtování; nezávislý trade CSV součet souhlasí s core i enginem.

Příkazy z kořene checkoutu (všechny fixtures jsou syntetické):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r1-20261107-121500z-r31 -p test_strategy.py -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -v
git diff --check
git diff --exit-code 06aebd1 -- simulator experiment_tools
```

Python 3.13.15. Engine 5ms/FIFO/fee0/public20,
account `flat-cold-start-market-history-eof-drain-v1` beze změny.
Artefakty: standalone source, unpublished candidate draft, unittest harness,
`verification.txt`, `verification.repository.txt`, `verification.prepare.json`
a `handoff.prepare.json`. Hashes a přesné výsledky jsou v posledních dvou JSON.

## 3. Výsledky a rozhodnutí

**R31.prepare prepared / pending:** 24/24 lokálních technických checks PASS; 37/37 projektových checks PASS
(36.797 s; existující Dash deprecation warnings). Whitespace check PASS,
engine/runner diff prázdný.
Při předání této přípravy ještě neproběhlo měření na trhu. Aktuální stav je v generované části nahoře. Žádná originální tape, ekonomické artefakty,
cache, TRAIN replay, validation, final, submission ani publikování nebyly použity.
Žádný fake tracker run ani PnL. Engine/runner ani cizí experiment nejsou měněny.
Hypotéza a backlog ekonomická evidence zůstávají beze změny.

Limity: finite synthetic fixtures nejsou formální důkaz; deployed sandbox
není ověřen; T21 kalibrace a counter compatibility čekají na koordinátora.
5ms cancel latency zachovává riziko fillu po rozhodnutí filtr deaktivovat.
Náhodné schválení na příštím refresh negarantuje reálnou přítomnost v knize.

Jediný další test: po sladění T21 counterů a centrálním výpočtu TRAIN
pravděpodobností koordinátor zmrazí všechny tři seedy a autorizuje jejich
TRAIN srovnání s T21/T18/T17, včetně skutečné aktivity, ledgeru a penalty;
nevybírat seed podle PnL. Do té doby se draft nepoužije jako kalibrovaná kontrola.
