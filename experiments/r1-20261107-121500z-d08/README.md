# r1-20261107-121500z-d08 — Správa objednávek

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](verification.json) |
| Vyhodnocení | [Hotovo](verification.json) |
| Začlenění | [Začleněno](verification.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Callbacky, pending cancel, partial fill a EOF neporušují účetní stav.

Mechanismus: Round 1 campaign D08: Správce příkazů. Mechanism and dependencies: D01. Prior sample conclusions are not transferred.

Kritérium před měřením: Řízené scénáře: cash/inventory přesně z fills, pending kapacita, warm-up, EOF; všechny povinné příklady projdou. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: D08; tracking: project_checks; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

Implementováno v [order_core.py](order_core.py), technické příklady v
[test_order_core.py](test_order_core.py). D08.prepare a D08.measure jsou zde pouze
řízené technické ověření; ekonomická páska se nečte. Politiku vlastní T18.

### Kontrakt pro T18

Zkopírovat celý `order_core.py` z commitu
`a2e80cb036ebbfe071a8400187680461ce1785f2` do výsledného samostatného souboru,
připojit právě jednu `BaseStrategy` podtřídu s bezargumentovým konstruktorem.
Neimportovat proměnlivý helper z experimentu. Minimální zapojení za zkopírovaným
core (ve výchozím stavu neposílá příkazy):

```python
class Strategy(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.core = OrderCore(position_limit=20, max_orders=40)

    def on_private_order_update(self, event):
        self.core.on_private(event)

    def on_order_book_change(self, snapshot, trades):
        pass  # T18 policy; quantity normally 1, handle empty book sides.
```

- `core.submit(self, OrderRequest(...)) -> str | None`: vrátí ID nebo lokálně
  odmítne bez odeslání. Každý send musí projít tímto rozhraním. Engine nejdříve
  vrací ID a až při aktivaci doručuje private callbacky; rezervace je tedy
  vytvořena před `ACCEPTED` i před synchronními fills.
- `core.cancel(self, id) -> bool`: odešle nejvýše jeden současný cancel na ID,
  i před acceptem. Pending cancel stále rezervuje celou zbývající quantity,
  partial fill ji sníží. `False` znamená neznámé/terminální ID nebo již pending
  cancel. Odeslané cancely se neopakují bez potvrzení/rejection.
- `core.on_private(event)`: zavolat ihned v private callbacku, před jakýmkoli
  dalším čtením účtu. Inventory a celočíselný cash se mění pouze z per-match
  `filled_quantity * fill_price`; veřejné trades účet nemění. `ACCEPTED`
  předchází matching, ale nemusí znamenat resting order.
- `core.capacity(side)`, `core.reserved(side)`: nezávislé rezervace obou stran
  včetně pending sends a pending cancels. Worst case je
  `[inventory - reserved(SELL), inventory + reserved(BUY)]`; protistranné
  objednávky nikdy neuvolňují kapacitu. Běžný cap je 20; test reálného rejectu
  záměrně používá core cap 2000 proti nezměněnému engine cap 1000.
- `core.orders`: jen aktuální ID se `side`, `price`, `remaining`, `accepted`,
  `cancel_pending`. Terminální fill/cancel/send rejection ID odstraní ihned.
  `CANCELED.remaining_quantity` je zrušený residual, nikoli živá rezervace.
  Max 40 ID a pevný počet čítačů, žádná historie fillů ani tombstones;
  callbacky mají práci omezenou počtem aktivních ID. Do mapy externě nezapisovat.
- Send rejection před acceptem (v tomto enginu bez message) uvolní rezervaci.
  Action rejection přijaté objednávky ji zachová; late cancel rejection po
  fillu je bezpečný i bez uloženého terminálního ID. Počítadla rozlišují
  `send_rejections` a `action_rejections`.

Sends/cancels plánovat pouze v public callbacku. Core private callbacky samy
neposílají příkazy: engine na EOF zpracuje jedinou pending dávku; nové řetězy
z private callbacků nemusejí doběhnout. Není potřeba EOF callback ani reset:
fills po posledním public snapshotu se zaúčtují a resting orders zůstávají
rezervované. EOF sám nezavírá inventory ani nezruší resting orders.

API vychází z `simulator/models.py`, `simulator/strategy.py` a
`simulator/simulator.py` (`submit_order`, `_activate_order`, `_activate_cancel`,
`_execute_taker`, `_notify_fill`, `run`). Engine/runner se nemění: 5 ms,
FIFO, fee 0 (engine nemá fee přepínač), public depth 20, engine limity 100/1000,
penalty 10000/s, účet `flat-cold-start-market-history-eof-drain-v1`.

### Reprodukce

Z kořene tohoto checkoutu:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r1-20261107-121500z-d08 -p test_order_core.py -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -p test_replay_windows.py -v
git diff --check
git diff c13159c -- simulator experiment_tools
```

Python 3.13.15; žádný cache restore, dataset scan, tracker běh, kandidátní
registrace ani síť. Řízené příklady vytvářejí vlastní dočasné syntetické CSV a
skutečný engine trade ledger. Ověření je L2 histories + L3 přesné pořadí
delayed akcí a private callbacků, nikoli paralelní vlákna nebo formální důkaz.

## 3. Výsledky a rozhodnutí

**Technický kontrakt ověřen:** 20/20 nových checks a 9/9 existujících replay
checks prošlo. Zahrnuto 206 vyčerpávajících omezených fill/cancel historií,
4 engine historie se seeds 11/23/47/101 po 300 market eventech a 1000
ukončených IOC objednávek bez retence jejich ID. V engine scénářích souhlasí
cash/inventory/filled volume/počet matchů s nezávisle sečteným skutečným trade
ledgerem, rezervace s resting user book a účet po každém private callbacku
s per-match referencí. Ověřeno pre-accept cancel, oba směry, partial IOC,
no-fill IOC, rejected IOC, partial fill při pending cancel, fill před cancel,
cancel před market row se shodným časem, self-trade prevention, cold start
s prefix trade a EOF drain bez následného public callbacku.

Detailní strojový handoff: [handoff.json](handoff.json); command výsledky a
source hashe: [verification.json](verification.json). Nový check vyvolá chybu
při neznámém fill ID nebo duplicitním partial fill místo tiché ztráty či
dvojitého zaúčtování. Engine však garantuje ordered once-only události;
libovolné out-of-order/duplicate doručování zde není podporovaný protokol.

**Závěr:** použitelný core pro zkopírování do T18, bez tvrzení o trading edge.
PnL na Round 1 nebylo měřeno; trading promotion zůstává pending. Původní
`strategy.py`/candidate draft zůstává starter, nikoli zmrazená T18 strategie.
Core nenabízí modify scheduling; přímé akce mimo kontrakt nejsou podporované
(confirmed `MODIFIED` a rejection přijatého ID zpracuje konzervativně).
Deployed server ani jeho sandbox nebyl ověřen; kopírovaný no-argument soubor
prošel lokálním loaderem. Další test: po integraci konkrétní T18 policy
zopakovat partial-fill/pending-cancel/EOF fixtures na přesných finálních
standalone bytes před koordinátorem povoleným train během.
