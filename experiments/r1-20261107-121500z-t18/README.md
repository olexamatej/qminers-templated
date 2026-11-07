# r1-20261107-121500z-t18 — Základní pasivní kotování

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.adapter.json) |
| Měření | [Hotovo](../runs/20261107T123924222920Z-86e76db35419/outcome.json) |
| Vyhodnocení | [Hotovo](coordinator-verification.json) |
| Začlenění | [Začleněno](coordinator-verification.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T123924222920Z-86e76db35419](../runs/20261107T123924222920Z-86e76db35419/outcome.json) | r1-20261107-121500z-t18-C001 | — | 362e8208 / train | Dokončeno | 2836 | 532 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Jednolotové kotování touch s omezením pozice může zachytit spread.

Mechanismus: Round 1 campaign T18: Základní maker. Mechanism and dependencies: D02, D05, D08, T17. Prior sample conclusions are not transferred.

Kritérium před měřením: Účet sedí; PnL proti T17, fill markout a koncová pozice; žádná penalizace. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T18; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

T18.prepare: [strategy.py](strategy.py) je samostatný soubor s přesnou kopií
D08 `order_core.py` z commitu `a2e80cb036ebbfe071a8400187680461ce1785f2`
a právě jednou no-argument `BaseStrategy` podtřídou. SHA-256 core:
`2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735`.
`OrderType` se importuje z veřejného `simulator.models` za nezměněným core.

Výchozí parametry: `quantity=1`, `position_limit=20`, `quote_offset=0`,
`refresh_us=100000`. Cena vychází z agregace veřejných orders podle ceny,
výhradně `owner == 'market'`. Buy kotuje nejlepší market bid minus offset,
sell nejlepší market ask plus offset. Žádný signál ani inventory skew.
Povolené parametry mají `0 < quantity <= position_limit <= 20`, nezáporný
outward offset a refresh; refresh 0 znamená každý public callback.

Nejvýše jedna vlastní objednávka na stranu, dvě celkem, včetně pending send
nebo cancel. Kapacita rezervuje všechny zbývající lots nezávisle pro každou
stranu. Partial fill ponechá residual na stejné ceně. Při nezměněné ceně se
queue priority nezahazuje; quantity se nedoplňuje modify příkazem.

Refresh je minimální rozestup rozhodnutí, nikoli timer: první public callback
je způsobilý a další až `now_us >= next_refresh_us`. Změněná cena odešle
cancel a tentýž callback nikdy nenahradí živou objednávku. Nový send čeká
na její terminal private potvrzení a další způsobilý public refresh. Například
send v 10 ms, změna market touch v 20 ms, cancel v 110 ms, potvrzení v
115 ms, replacement nejdříve v 210 ms při dostupném public callbacku.
Vyplněná objednávka se také doplní až při refresh. Chybějící market strana
nebo nekladná buy cena vyvolá cancel ihned i mezi refresh; prázdná strana
nový send nevyvolá. Druhá dostupná strana smí samostatně kotovat.

Private callback pouze volá core účetnictví, nikdy neposílá akce. EOF proto
neřetězí další příkazy: pending dávka doběhne, fills se zaúčtují, resting
orders zůstanou rezervované. Stav obsahuje nejvýše dvě order ID, skalární
čítače a refresh timestamp; neukládá historii. `send_count`, `cancel_count`
a `refresh_count` jsou čítače žádostí/rozhodnutí pro budoucí churn diagnostiku,
nikoli potvrzené cancely nebo přesný čas na trhu. Quote-time diagnostika
v této fázi není implementována.

### Ověření

L0 příklady + L2 omezené lifecycle historie ve skutečném nezměněném enginu:
[test_strategy.py](test_strategy.py) vždy načte finální standalone soubor
projektovým loaderem. Ověřuje market-only touch, oba směry, pending send,
partial fill při pending cancel, fill před cancel i cancel před market row
ve stejném čase, late reject, cold start s prefixem, EOF send/cancel/fill,
cap a stabilní quote bez zbytečných akcí. Čtyři deterministické historie
se seeds 11/23/47/101 mají každá 300 syntetických eventů; všechny obsahují
fills i cancely. Po každém callbacku se kontrolují worst-case expozice,
nejvýše jedno ID na stranu a přesné private účetnictví. Nezávislý součet
engine trade CSV musí souhlasit s cash/inventory/volume/počtem fill matchů;
po EOF rezervace souhlasí s resting user knihou.

Příkazy z kořene checkoutu:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r1-20261107-121500z-t18 -p test_strategy.py -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -v
git diff --check
git diff b1048b1 -- simulator experiment_tools
```

Python 3.13.15; engine 5 ms/FIFO/fee 0/public 20, limity 100/1000,
penalty 10000/s, účet `flat-cold-start-market-history-eof-drain-v1`.
Engine/runner se nemění. Všechny CSV jsou dočasné řízené fixtures;
původní Round 1 tape ani D02 ekonomické artefakty nebyly čteny.

### Artefakty

- `strategy.py`: standalone zdroj pro coordinator candidate registration.
- `candidate.json`: nepublikovaný C001 draft s explicitními parametry,
  `artifacts=[]`; strategie nepotřebuje pomocný runtime soubor.
- `test_strategy.py`: lokální unittest discovery harness; původní engine.
- `verification.txt`: skutečný stdout/stderr T18 checks.
- `verification.json`: schéma 1, kind technical-controlled-verification;
  command/exit/count výsledky, source hashe a omezení.
- `handoff.adapter.json`: schéma 1, T18.prepare, implementační commit,
  branch, změněné cesty, příkazy/výsledky, rozhraní a další krok.

## 3. Výsledky a rozhodnutí

TRAIN dokončen, technicky validní a předběžně supported na vývojovém úseku.
Kandidát `r1-20261107-121500z-t18-C001`, běh
[`20261107T123924222920Z-86e76db35419`](../runs/20261107T123924222920Z-86e76db35419/outcome.json).
Celých 2 646 627 train eventů, runtime 30.777 s. [Srovnání T17](compare-t17-train.json)
ověřilo shodný dataset/split/engine/environment/account: delta PnL **+2836**.
Cash 22942, terminal sweep markout −20106, pozice −2, penalty 0.
17 572 unikátních filled order ID i fill events/lots; quantity=1.
Vzorkovaný drawdown 532; abs inventory q95=19, maximum rekonstruované z fillů=20.
Koordinátor nezávisle rekonstruoval každý fill cash/inventory a ověřil SHA
skutečného zmrazeného zdroje: [verification](coordinator-verification.json).

PnL SE 957.28 není interval významnosti; 455 návratů/přechodů přes nulu není
455 nezávislých obchodů. Sekundové vzorky mohou minout intrasekundový propad.
Výsledek podporuje základní maker na train, nikoli unseen/private profitabilitu.
Validation ani test nebyly použity. Další test: R29/R30 nad stejným skutečným
ledgerem, continuous příspěvky tří pevných 40min bloků, expozice a fee stress;
navazující skutečné fill markouty 0.1/1/5s po přidělení event-stream slotu.
Žádný identický baseline replay se neopakuje.
