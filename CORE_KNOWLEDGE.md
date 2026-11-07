# Qminers Arena — core znalosti (HIGH PRIORITY)

Číst před vývojem, experimentem a submission. Jen zásadní soutěžní pravidla a skutečný kontrakt tohoto repozitáře. Obecná kvantová rešerše zůstává v `my-quant`; tento dokument je primární rozcestník pro aktuální hackathon.

## Aktualizace dat — 7. 11. 2026, commit 13bf260

- Týmový commit `13bf260` **nahradil** `data/sample.csv.gz`: nyní 2 000 000 eventů, čas 0,027441–5749,896405 s, gzip SHA-256 `adc91a0e8d02003c421f26b215069a7893f355d5ffc37a408ee6fcee31688b7f`.
- Není to původní syntetický starter s 53 758 řádky. Zdroj stažení, round a reálný/generovaný původ nového souboru nejsou v commitu doložené; **neodvozovat je z názvu sample**. Starý README popis a staré audit/split manifesty platí pro původní hash.
- [Recheck nových dat](research/data_recheck_20261107/REPORT.cs.md) a [HTML](research/data_recheck_20261107/overview.html) ověřují matching proti lokálnímu enginu. Pevná trendová sonda při 5 ms ztrácí ve všech časových blocích; výsledky původního starteru nelze přenášet. Jde o lokální výzkum, nikoli oficiální pravidla nebo private skóre.

## Zdroje a platnost

- **[Getting Started, 7. 11. 2026](docs/Algo%20Trade%20Arena%20Getting%20Started.pdf)**: přečten celý text všech 51 slidů; níže jsou odkazy na čísla stran PDF. Soubor z přílohy je totožný s verzí staženou z repozitáře (SHA-256 `e0c145376b08d27b3185b406d3d6014bd433d3c8aeb73e918b525ec7743634d8`).
- **[Dashboard Info](https://arena.qminers.com/dashboard/info)**: úplný text dodal uživatel 7. 11. 2026; přihlášená stránka nebyla nezávisle ověřena. Zdroj soutěžního scoringu, limitů, historie a harmonogramu.
- **[README](README.md), [simulátor](simulator/simulator.py), [CLI konfigurace](simulator/main.py), [modely](simulator/models.py), [submit CLI](submit_strategy.py)**: ověřeno čtením zdrojů na commitu `3414b72` po fetch + fast-forward dne 7. 11. 2026. Neznamená ověření nasazeného serveru. Rozpory jsou výslovně uvedeny níže.

## Povinné minimum: historie, soukromí, pravidla

- Tým musí mít **privátní Git repo** vytvořené z template, ne veřejný fork. Oficiální starter: <https://github.com/QminersOrg/qminers-algo-arena> (PDF s. 4).
- Přizvat tým a GitHub účet **`antoninkriz` s Read přístupem**, ideálně před 1. kolem. Nastavení tohoto repa ani pozvánka zde nejsou ověřené.
- Při aktivní práci **commit nejméně každých 30 minut**, i bez zlepšení. Uložit i neúspěšné experimenty se stručným „co jsme zkusili → výsledek“.
- **Žádný squash, rebase ani force-push.** Organizátoři kontrolují skutečný průběh výzkumu všech týmů.
- Užitečné mechanismy zachovat pro další kola za parametrem/flagem; nemazat jen kvůli neúspěchu v jednom kole.
- Každý tým pracuje samostatně. Nesdílet kód, strategie ani výsledky mezi týmy; nežádat pomoc mimo tým na fórech či v chatech. Dotazy organizátorům přes Discord. **AI asistenti jsou povoleni.** Porušení pravidel nebo pokus obejít sandbox znamená diskvalifikaci.

## Data a první spuštění

```bash
uv sync
uv run python -m gzip -d data/sample.csv.gz
uv run exchange-simulator --strategy strategies/trend_follower.py --backtest data/sample.csv --log-dir logs/sample --progress
uv run backtest-explorer --log-dir logs/sample
```

- `uv` zajistí Python 3.13. Simulátor čte **nekomprimovaný CSV**, `.gz` nejdřív rozbalit (PDF s. 6–8).
- `sample.csv` je **1 syntetická hodina trendujících cen**, 53 758 řádků dle prezentace; slouží k rozběhání kódu. PnL na sample není důkaz fungování na reálných kolech. README výslovně říká, že soutěžní kola jsou zaznamenaná tržní data a vypadají jinak. PDF s. 43 také uvádí sample na webu: původ každého staženého souboru určit zvlášť.
- Pro každé kolo stáhnout „Download public backtest data“ z dashboardu do `data/`; nezaměňovat s přibaleným sample.
- `--no-logs` ponechá `result.json` a sekundovou `pnl.csv`, výrazně zrychluje běh. Explorer potřebuje **plné logy**; standardně běží na <http://127.0.0.1:8050> (PDF s. 8, 39–41).
- Explorer: bid/ask + vlastní fills, synchronizovaný PnL graf, kniha a event log v kliknutém čase. Při propadu PnL kontrolovat fills, následný pohyb ceny a `Add Failed` / `Cancel Failed`.

## Kontrakt trhu a strategie

**Jeden anonymizovaný instrument**, ceny v celých tickách, objemy v celých lotech. Pevný market tape nereaguje na strategii; vlastní objednávky ale vstupují do stejné knihy a ovlivňují matching (PDF s. 10, 17–19).

CSV: `Time,Operation,OrderId,Side,Volume,Price,Lifespan`. `Time` v sekundách, `Operation` = Insert/Cancel, `Side` = B/A (buy/sell), `Lifespan` G = LIMIT, F = IOC. Tape neobsahuje samostatné fill eventy: trades vznikají matchingem.

- **Price-time priority**: lepší cena první, na stejné ceně FIFO. Fill za cenu odpočívajícího maker orderu.
- **LIMIT**: zkříží dostupné protější objednávky v limitu; zbytek se zařadí na konec fronty. **IOC**: totéž, ale nevyplněný zbytek se zruší. Agresivně naceněný IOC nahrazuje market order.
- Market objednávky mohou vyplnit naše objednávky; naše objednávky mezi sebou neobchodují. **Žádné poplatky**, ale crossing spreadu a markout stále stojí peníze (PDF s. 20–28).
- `send_order`, `cancel_order` i `modify_order` mají **5 ms latenci**. Provedou se před prvním market eventem s časem ≥ odeslání + 5 ms. Skutečné čekání tedy může být delší.
- Pořadí každého řádku: aktivace splatných vlastních příkazů → market event → `on_order_book_change`. Vlastní fill notifikace se volají synchronně během matchingu (PDF s. 29–32).
- **Odeslaný cancel ≠ potvrzený cancel.** Objednávka může mezitím dostat fill; inventory počítat z fills, kapacitu i z dosud živých/pending orders.

Jedna `.py` strategie, jedna třída odvozená z `BaseStrategy`, konstruktor bez argumentů. Lokální loader při více třídách vybírá první abecedně; spoléhat na to při submission není vhodné.

| Rozhraní | Význam |
| --- | --- |
| `on_order_book_change(snapshot, trades)` | Po každém market eventu, aktuální kniha a trades od minula, včetně market–market trades |
| `snapshot.bids`, `snapshot.asks` | Jednotlivé objednávky, nejlepší ceny první; `.price`, `.quantity`, `.owner` (`market`/`user`) |
| Public depth | Default **20 ticků od nejlepší ceny na každé straně**, nikoli 20 objednávek nebo 20 obsazených cenových hladin |
| `Trade.book_side` | Strana pasivního makera: `ask` znamená agresivní nákup (+flow), `bid` agresivní prodej (−flow) |
| `on_private_order_update(event)` | Jen vlastní orders; order id, status, fill price/quantity a remaining quantity; událost pro každý fill |
| `send_order(OrderRequest(side, price, quantity, order_type))` | ID vrací hned; akceptace a matching až po latenci |
| `cancel_order(id)` | Zrušení vlastní resting objednávky po latenci |
| `modify_order(id, new_quantity)` | Pouze zmenšení vlastní resting objednávky; drží místo ve frontě |
| `now_us()` | Simulační čas v mikrosekundách |

Stavy: `ACCEPTED`, `PARTIALLY_FILLED`, `FILLED`, `CANCELED`, `MODIFIED`, `REJECTED`. IOC zbytek končí `CANCELED`. Neznámý modify se dle zdroje ignoruje, neplatný cancel se rejectuje. Stav strategie musí zpracovat i neúspěšný příkaz (PDF s. 33–34).

## Risk a PnL: dvě různé hranice

Při přijetí příkazu se kontroluje `abs(I + s*(R + q)) > 1000` → **REJECTED**. `I` je podepsaná inventory, `s` +1 buy / −1 sell, `R` vlastní resting quantity na stejné straně, `q` nový objem.

Už při **`abs(I) > 100`** se účtuje **10 000 peněžních jednotek za sekundu** po přesný čas překročení. Přesně ±100 je bez penalizace. Hard limit 1000 není bezpečná obchodní inventory (PDF s. 35).

`PnL = cash + markout(inventory) − breach_penalty`

Markout není midpoint: dlouhou pozici hypoteticky prodá do resting **market bids**, krátkou nakoupí z market asks, od nejlepší ceny hlouběji. Vlastní objednávky se nepočítají. Zbytek nad dostupnou hloubku se ocení poslední swept cenou, při prázdné protistraně poslední trade cenou (zdroj `_mark_out_value`; PDF s. 36 ukazuje sweep příklad).

`result.json` obsahuje mimo jiné PnL, cash, inventory, mark price, penalty, traded volume, fills a `pnl_se`. Lokální `pnl_se` je `stdev(sekundových přírůstků PnL)*sqrt(n)`, nikoli důkaz statistické významnosti nebo edge.

## Submission a vítězství

- **1 Python soubor ≤1 MiB; 1 CPU, 2 GB RAM, limit 15 minut, bez sítě.**
- Python 3.13; povolené balíky dle README: numpy 2.5.4, pandas 3.0.6, scipy 1.18.1, scikit-learn 1.9.1. Ze simulátoru jen veřejné `simulator.models` a `simulator.strategy.BaseStrategy`.
- Statická kontrola zakazuje mj. `os`, `sys`, `io`, `pathlib`, `socket`, `subprocess`, threading/introspection/import mechanismy; `open`, `eval`, `exec`, `getattr`, `type`, dunder atributy a `str.format`. PDF výslovně připouští `__init__`. Příklady nejsou kompletní allowlist (PDF s. 37, Dashboard Info).
- **10 submissions na kolo**, současně pouze jedna evaluace. Veřejná evaluace běží na stejném public datasetu a ověřuje běh v sandboxu; výsledek soutěže určuje **private backtest** po uzávěrce.
- Default final je poslední úspěšný submission; do uzávěrky lze vybrat jiný. Neúspěch nepřepíše fungující final. **Výběr final vždy zkontrolovat v dashboardu.**
- 4 kola s rostoucí obtížností. Po kole se zveřejní private leaderboard; po 4. kole až závěrečné vyhlášení/Discord.
- Celkové pořadí: **`0.8*z1 + 1.0*z2 + 1.0*z3 + 1.2*z4`**, kde `zr` standardizuje private PnL vzhledem k týmům v daném kole. Týmy s PnL ≤0 nebo bez final se vynechají z výpočtu průměru a odchylky a skórují jako PnL 0. Není tím řečeno, že jejich `z` je 0. Degenerované případy (např. nulová odchylka) dodaný text neřeší.

### Nově stažené submit CLI

`python3 submit_strategy.py strategies/<strategy>.py` vyžádá token skrytým promptem nebo použije `QMINERS_TOKEN`. Požádá o upload URL, nahraje soubor a založí evaluaci. Token necommitovat. Pokud o něj agent potřebuje požádat, použije soukromý secret nástroj.

Zdroj sám neprovádí samostatnou volbu final; serverový default final z Dashboard Info tím není vyvrácen. Při timeoutu nejdřív zkontrolovat dashboard, neopakovat naslepo: může vzniknout duplicitní evaluace. Lokální CLI nekontroluje limit 1 MiB ani neprokazuje průchod sandboxem. **V rámci ingestu nebyl proveden žádný submission.**

## Důležité rozpory a omezení

1. **Trend follower se může po prvním nevyplněném IOC zaseknout.** PDF s. 49 při `CANCELED`/`REJECTED` nastavuje `_order_in_flight = False` a obrací stranu. `strategies/trend_follower.py` na `3414b72` stranu obrací, ale busy příznak neresetuje. Výsledek uvedený na slidu (PnL 1878, 305 fills) není ověřený výsledek aktuálního souboru. Tento ingest chybu v kódu neopravuje.
2. PDF zkráceně říká „20 levels“; skutečná konfigurace a feed používají **20 ticků hloubky**. Počet jednotlivých orders může být větší.
3. PnL je skóre jednoho backtestu (PDF), ale **celkový vítěz se určuje váženými standardizovanými private PnL** (Dashboard Info).
4. Výzkumné reporty nejsou další oficiální pravidla. Již analyzovaný celý dataset nelze zpětným rozdělením vydávat za zcela neviděný test. Pro trénink/tuning rozdělovat časově a zabránit úniku budoucnosti; konkrétní protokol připravuje samostatný výzkum.

## Harmonogram podle Dashboard Info

Časy jsou přepsané ze zdroje; timezone v dodaném textu není uvedena. PDF identifikuje událost jako 7. listopad 2026, IMPAKT, MFF UK Praha.

| Den | Čas | Program |
| --- | --- | --- |
| Sobota | 08–09 / 09–09:30 / 09:30–10:30 | Registrace / zahájení / workshop |
| Sobota | 10:30–12 / 12–13 | Playground / oběd |
| Sobota | **13–18** | **Kolo 1** |
| Sobota | 18–19 | Večeře |
| Sobota → neděle | **19–00** | **Kolo 2** |
| Neděle | 00–01 | Coffee break |
| Neděle | **01–06** | **Kolo 3** |
| Neděle | 06–07 | Snídaně |
| Neděle | **07–12** | **Kolo 4** |
| Neděle | 12–13 / 13–14 | Oběd / závěrečné vyhlášení |
