# r1-20261107-121500z-t21 — Filtrování kotací podle poměru objemů

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.prepare.json) |
| Měření | [Hotovo](../runs/20261107T125520781258Z-7582baa6c91c/outcome.json) |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T125520781258Z-7582baa6c91c](../runs/20261107T125520781258Z-7582baa6c91c/outcome.json) | r1-20261107-121500z-t21-C001 | — | 362e8208 / train | Dokončeno | 1077 | 644 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Omezení kotace proti signálu odstraní nepříznivé filly.

Mechanismus: Round 1 campaign T21: Maker imbalance filtr. Mechanism and dependencies: T18, S09. Prior sample conclusions are not transferred.

Kritérium před měřením: Delta PnL proti T18, stejné limity; srovnat také R31, markouty a podíl času s kotací. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T21; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

T21.prepare: standalone `TouchImbalanceMakerStrategy` kopíruje T18 z implementačního commitu `43532f0bdfd8b2ffdf3c98eaee08f519d9a07256`, source SHA-256 `dfb587c0b8068b6db20463c1c93cca06c12255bd21a8841dcfc69060dc6e0732`. D08 core je přesný bajtový prefix (SHA-256 `2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735`). Žádný import do jiného experimentu.

Pevná konfigurace draftu: quantity=1, position_limit=20, quote_offset=0, refresh_us=100000. Threshold je pevně 0, bez fitu a bez konstruktorového parametru. Agregace bere jen `owner='market'` na nejlepší market ceně každé strany; vlastní ani hlubší objemy signál netvoří. `imbalance=(bid_qty-ask_qty)/(bid_qty+ask_qty)`: buy dovoleno při >=0, sell při <=0, rovnost dovoluje obě. Chybějící market strana znamená missing signál a zákaz obou stran, i když zůstává vlastní likvidita.

Ceny a refresh zachovávají T18. První callback a potom nejdříve po 100 ms dovolí nový send; stejná cena nemění frontu. Zakázaná strana se ruší ihned při public callbacku i mezi refreshi. Pending send, resting zbytek i pending cancel rezervují stejnostranný risk; nejvýše jeden ID na stranu, celkem dva. Nová kotace čeká na terminální potvrzení a refresh. Private callback pouze účtuje přes nezměněný core. Fills mohou předběhnout cancel; reject cancelu neruší živou rezervaci. Engine 5 ms/FIFO/fees=0/public depth=20 a flat-cold-start-market-history-eof-drain-v1 beze změn.

`eligibility_counts` má 15 pevných celočíselných položek, saturovaných na 2^63-1, stejně jako policy `send_count`, `cancel_count`, `refresh_count`. Obsahuje callbacks/missing/positive/negative/ties, per-side eligible callbacks a eligible refreshes, send/cancel requests a capacity-blocked pokusy. Pro pozdější R31 lze z existující instance strategie odečíst eligible refreshes / refresh_count (chybějící signál se počítá do jmenovatele) a ověřit skutečný počet requests; není nutná změna enginu. Callback podíly jsou vážené událostmi. **Nejde o potvrzený quote-time, časový podíl kotace ani potvrzené akceptace.** Runner tyto atributy automaticky neukládá; koordinátor musí jejich extrakci připojit k autorizované diagnostice a skutečný quote-time počítat z lifecycle logů. Žádné řady událostí se ve strategii neuchovávají.

Ověření: 20/20 lokálních synthetic checks; směry, ties, missing, market-only touch agregace, 49 párů kladných objemů se škálováním a záměnou stran, defaulty, exact core, pending send/cancel a EOF races, cancel rejection, obě risk hranice, 4 seedované historie po 300 událostech s nezávislým ledger účtováním. 2/2 izolované behaviorální mutace zachyceny; původní i obnovené kontroly procházejí. První dvoustranný případ maskoval chybu pending cancelu max_orders=2; doplněn jednostranný návrat signálu, který ji detekuje. 37/37 projektových checks prochází. Příkazy, hashe a omezení: [verification.json](verification.json); příprava a předání: [handoff.prepare.json](handoff.prepare.json).

## 3. Výsledky a rozhodnutí

Při předání této přípravy ještě neproběhlo měření na trhu. Aktuální stav je v generované části nahoře. T21.prepare připraveno k registraci koordinátorem; candidate.json je pouze explicitní draft. Žádná páska Round 1 nebyla otevřena, cache obnovena ani economic replay/validation/test/submission spuštěna. Žádné PnL ani výhoda se netvrdí. Syntetické testy nejsou ekonomická evidence.

T21 backlog stále vyžaduje delta PnL proti T18 se stejným riskem, R31 srovnání, fill markouty a skutečný podíl času s kotací. Prepare nic z toho neměří. Další test: koordinátor po registraci přesných bajtů a splnění DAG závislostí autorizuje TRAIN měření proti T18 se stejným prostředím, zachytí eligibility/action counters a lifecycle quote-time pro R31. Validation zůstává zavřená. Zdrojové request/outcome budou patřit trackeru.

### TRAIN skutečný běh

{"candidate": "r1-20261107-121500z-t21-C001", "run": "20261107T125520781258Z-7582baa6c91c", "status": "completed", "metrics": {"abs_inventory_q50": 8, "abs_inventory_q68": 13, "abs_inventory_q95": 19, "abs_inventory_q997": 20, "breach_penalty": 0.0, "cash": -129599, "closed_position_cycles": 75, "drawdown_sampled": 644.0, "fills": 2647, "inventory": 13, "mark_price": 10052.0, "own_fill_events": 2647, "pnl": 1077.0, "pnl_se": 890.9445208346784, "terminal_markout": 130676.0, "traded_volume": 2647}, "runtime": 38.88146834098734}

Účet každého fillu nezávisle rekonstruován: coordinator-verification.json. Srovnání v research/round1_execution_20261107/compare-maker-train.json. Nepovýšit: PnL i sampled DD horší než T18. Další test R31 matched eligibility, markouty; prediction není execution PnL.
