# Audit a sjednocení experimentů — 7. 11. 2026

**25 z 25 nových nativních TRAIN běhů dokončeno; strict compare přijal společný kontext.** 34 vstupních konfigurací a zdrojů se mapuje na 25 unikátních zmrazených konfigurací. Zachováno všech 39 původních reportů v přesných archivech a inventarizováno 15 historických výzkumných reportů/protokolů. Snapshot auditu v 13:19 UTC zachytil původních 7 kohort, které se lišily daty, splity, prostředím nebo zdroji enginu; jejich čísla se nepovažují za jednu srovnatelnou tabulku.

[Protokol před přeměřením](PROTOCOL.cs.md) · [všechny aliasy a parametry](plan.json) · [nové skutečné výsledky a strict comparison](results.json) · [audit původních běhů](run-audit.md) · [audit 39 reportů](report-audit.json) · [15 historických reportů](legacy-reports.json).

Hlavní zjištění: původní výsledky nebyly jednou srovnatelnou sadou. Nyní má každá existující obchodní konfigurace nový společný replay a explicitní risk; chybějící analytické pokusy mají vlastní receipts. R31 je dokončen pro všechny tři seedy. Rezervované části nebyly tímto přeměřením otevřeny a žádná strategie se tímto auditem nepromuje.

Rozsah sjednocení je původních 39 reportů na main (nyní 40 včetně tohoto auditu). Závěrečná [inventura větví](BRANCH_INVENTORY.cs.md) našla v lokálně uložených remote refs dalších 38 historických ID; [index](branch-inventory.json) zachovává refs, commity a hashe zdrojů. Tyto další pokusy byly pouze zaindexovány, nikoli přeměřeny nebo sjednoceny. Synchronizaci a push řeší jiné vlákno; tento audit neprovádí fetch ani nové běhy z těchto refs.

## Společné podmínky

Dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, pouze TRAIN `[8661,7200000000)` µs, vždy 2 646 627 eventů. Backend `simulator._engine_native` byl ověřen ve workeru i výsledku každého běhu. Stejné execution zdroje, nativní binární hash, Python 3.13.15 a závislosti; detailní strict context je v `results.json`.

FIFO, latence 5 ms, public depth 20 ticků, fees 0, penalty-free pásmo ±100, hard potential limit 1000, penalty 10 000/s. Účet `flat-cold-start-market-history-eof-drain-v1`: market prefix bez strategie, nový účet/stav na začátku, warmup uvnitř úseku, původní EOF doběh a terminální sweep. Skutečný konec a execution config jsou u každého outcome.

Strategické cap10/cap20/cap95/cap100, quantity1/2/200 a exekuční politiky se záměrně liší. Společný engine neznamená shodný risk ani izolovaný přínos signálu. Parametry jsou explicitně rozepsány níže. `fills` počítá order IDs, `own_fill_events` matche, `traded_volume` lots. Drawdown a inventory kvantily jsou vzorkované; cykly nejsou nezávislé obchody. Runtime při 8 souběžných workerech není benchmark rychlosti. `pnl_se` se nepoužívá jako významnost.

## Všech 25 nových běhů

Δ T18 používá nový běh `20261107T132848879422Z-cbdb20ffbb1b`. Značky A001–A025 odkazují na neměnný plán; zkrácené názvy jsou původní aliasy, každý úplný run má odkaz na skutečný outcome. PnL/lot nulové baseline je N/A. Žádný řádek nebyl vybrán podle vítězného výsledku.

| Konfigurace / původní označení | Nový run | PnL | Δ no-trade | Δ T18 | DD sampled | Penalty | Fills ID / matche / lots | PnL/lot | Koncová I | abs(I) q50 / q68 / q95 / q99.7 | Cash / terminal sweep | Cykly | Runtime s / exit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A001** r0-tracker-smoke-C001, T17 C001, T17 C002, INVENTORY-MM-AUDIT C000 | [20261107T132848833821Z-654d9030eca3](../../experiments/runs/20261107T132848833821Z-654d9030eca3/outcome.json) | 0 | 0 | -2836 | 0 | 0 | 0 / 0 / 0 | N/A | 0 | 0 / 0 / 0 / 0 | 0 / 0 | 0 | 12.710 / 0 |
| **A002** R26 C001 | [20261107T132848835463Z-cc24c0b33faa](../../experiments/runs/20261107T132848835463Z-cc24c0b33faa/outcome.json) | 2818 | 2818 | -18 | 514 | 0 | 11138 / 11138 / 11138 | 0.253008 | 12 | 9 / 13 / 19 / 20 | -117806 / 120624 | 347 | 33.976 / 0 |
| **A003** R27 C001 | [20261107T132848896713Z-2e98185139a4](../../experiments/runs/20261107T132848896713Z-2e98185139a4/outcome.json) | 4101 | 4101 | 1265 | 331 | 0 | 17119 / 17318 / 34190 | 0.119947 | 12 | 10 / 14 / 19 / 20 | -116523 / 120624 | 829 | 37.887 / 0 |
| **A004** R28 C001 | [20261107T132848897698Z-6a93523e1155](../../experiments/runs/20261107T132848897698Z-6a93523e1155/outcome.json) | 2041 | 2041 | -795 | 174 | 0 | 17175 / 17175 / 17175 | 0.118836 | 7 | 5 / 7 / 10 / 10 | -68323 / 70364 | 791 | 35.560 / 0 |
| **A005** R31 C001 | [20261107T132848879743Z-261d51694b32](../../experiments/runs/20261107T132848879743Z-261d51694b32/outcome.json) | -325 | -325 | -3161 | 833 | 0 | 4977 / 4977 / 4977 | -0.0653004 | 19 | 10 / 14 / 19 / 20 | -191313 / 190988 | 147 | 32.219 / 0 |
| **A006** R31 C002 | [20261107T132848878787Z-1b67b1b5244c](../../experiments/runs/20261107T132848878787Z-1b67b1b5244c/outcome.json) | 722 | 722 | -2114 | 788 | 0 | 4926 / 4926 / 4926 | 0.146569 | 0 | 11 / 14 / 19 / 20 | 722 / 0 | 160 | 36.660 / 0 |
| **A007** R31 C003 | [20261107T132848892309Z-bdc895d4cdb7](../../experiments/runs/20261107T132848892309Z-bdc895d4cdb7/outcome.json) | 8 | 8 | -2828 | 834 | 0 | 4971 / 4971 / 4971 | 0.00160933 | -5 | 10 / 14 / 20 / 20 | 50273 / -50265 | 133 | 30.378 / 0 |
| **A008** T18 C001 | [20261107T132848879422Z-cbdb20ffbb1b](../../experiments/runs/20261107T132848879422Z-cbdb20ffbb1b/outcome.json) | 2836 | 2836 | 0 | 532 | 0 | 17572 / 17572 / 17572 | 0.161393 | -2 | 10 / 14 / 19 / 20 | 22942 / -20106 | 455 | 35.912 / 0 |
| **A009** T19 C001 | [20261107T132901701673Z-63a5e91b11d7](../../experiments/runs/20261107T132901701673Z-63a5e91b11d7/outcome.json) | 2643 | 2643 | -193 | 765 | 0 | 2721 / 2721 / 2721 | 0.971334 | -5 | 8 / 11 / 19 / 20 | 52908 / -50265 | 76 | 35.442 / 0 |
| **A010** T20 C001, T20 C002 | [20261107T132919411406Z-0d3d2b8ce6e3](../../experiments/runs/20261107T132919411406Z-0d3d2b8ce6e3/outcome.json) | 1590 | 1590 | -1246 | 68 | 0 | 16440 / 16440 / 16440 | 0.0967153 | 2 | 3 / 4 / 5 / 7 | -18514 / 20104 | 1633 | 29.744 / 0 |
| **A011** T21 C001 | [20261107T132921276844Z-dd5cc10d31bd](../../experiments/runs/20261107T132921276844Z-dd5cc10d31bd/outcome.json) | 1077 | 1077 | -1759 | 644 | 0 | 2647 / 2647 / 2647 | 0.406876 | 13 | 8 / 13 / 19 / 20 | -129599 / 130676 | 75 | 39.210 / 0 |
| **A012** T22 C001 | [20261107T132922967042Z-77c77132171d](../../experiments/runs/20261107T132922967042Z-77c77132171d/outcome.json) | 227 | 227 | -2609 | 892 | 0 | 2120 / 2120 / 2120 | 0.107075 | 2 | 11 / 14 / 20 / 20 | -19877 / 20104 | 34 | 42.750 / 0 |
| **A013** INVENTORY-MM-AUDIT C001 | [20261107T132924619294Z-eeae043f0520](../../experiments/runs/20261107T132924619294Z-eeae043f0520/outcome.json) | 245851 | 245851 | 243015 | 899 | 0 | 17800 / 29853 / 1571277 | 0.156466 | 49 | 97 / 100 / 100 / 100 | -246697 / 492548 | 8133 | 21.012 / 0 |
| **A014** INVENTORY-MM-AUDIT C002, INVENTORY-MM-AUDIT C004 | [20261107T132925000872Z-c686eaefeacb](../../experiments/runs/20261107T132925000872Z-c686eaefeacb/outcome.json) | 87906 | 87906 | 85070 | 107 | 0 | 23200 / 26382 / 400634 | 0.219417 | 20 | 20 / 20 / 20 / 20 | -113134 / 201040 | 10069 | 27.348 / 0 |
| **A015** INVENTORY-MM-AUDIT C003 | [20261107T132925763523Z-7706c086cd9e](../../experiments/runs/20261107T132925763523Z-7706c086cd9e/outcome.json) | 130019 | 130019 | 127183 | 1071 | 0 | 11475 / 18629 / 1393512 | 0.0933031 | 2 | 63 / 100 / 100 / 100 | 109915 / 20104 | 9539 | 18.293 / 0 |
| **A016** MM-CAPACITY C001, MM-CAPACITY C003 | [20261107T132926978515Z-d59dc4308f35](../../experiments/runs/20261107T132926978515Z-d59dc4308f35/outcome.json) | 122225 | 122225 | 119389 | 306 | 0 | 11156 / 14107 / 593253 | 0.206025 | 11 | 26 / 37 / 56 / 83 | 11653 / 110572 | 9057 | 31.873 / 0 |
| **A017** MM-CAPACITY C002, MM-CAPACITY C004 | [20261107T132937288320Z-c3c5b3f016b0](../../experiments/runs/20261107T132937288320Z-c3c5b3f016b0/outcome.json) | 178899 | 178899 | 176063 | 604 | 0 | 13043 / 18197 / 885186 | 0.202103 | 0 | 37 / 57 / 95 / 95 | 178899 / 0 | 7325 | 35.590 / 0 |
| **A018** MM-CAPACITY C005, strategies/inventory_market_maker.py, experiments/r1-20261107-125907z-legacy-mm/current.py | [20261107T132944192393Z-3ba9500b369c](../../experiments/runs/20261107T132944192393Z-3ba9500b369c/outcome.json) | 245851 | 245851 | 243015 | 899 | 0 | 17800 / 29853 / 1571277 | 0.156466 | 49 | 97 / 100 / 100 / 100 | -246697 / 492548 | 8133 | 22.784 / 0 |
| **A019** T23 C001 | [20261107T132945745136Z-68c69d998921](../../experiments/runs/20261107T132945745136Z-68c69d998921/outcome.json) | -1006 | -1006 | -3842 | 1006 | 0 | 1898 / 1898 / 1898 | -0.530032 | 0 | 0 / 0 / 1 / 1 | -1006 / 0 | 949 | 12.229 / 0 |
| **A020** T24 C001 | [20261107T132949294571Z-9db90c46660d](../../experiments/runs/20261107T132949294571Z-9db90c46660d/outcome.json) | -2639 | -2639 | -5475 | 2639 | 0 | 4847 / 4847 / 4847 | -0.54446 | 1 | 0 / 1 / 1 / 1 | -12691 / 10052 | 2423 | 20.152 / 0 |
| **A021** strategies/as_market_maker.py | [20261107T132952500775Z-45ba715ee94f](../../experiments/runs/20261107T132952500775Z-45ba715ee94f/outcome.json) | 8297 | 8297 | 5461 | 212 | 0 | 3308 / 3323 / 16311 | 0.508675 | -3 | 6 / 9 / 15 / 20 | 38456 / -30159 | 715 | 23.727 / 0 |
| **A022** strategies/market_maker.py | [20261107T132958105785Z-860ffc2d38eb](../../experiments/runs/20261107T132958105785Z-860ffc2d38eb/outcome.json) | 178899 | 178899 | 176063 | 604 | 0 | 13043 / 18197 / 885186 | 0.202103 | 0 | 37 / 57 / 95 / 95 | 178899 / 0 | 7325 | 30.329 / 0 |
| **A023** strategies/signal_taker.py | [20261107T132959004155Z-7720d45cd1b5](../../experiments/runs/20261107T132959004155Z-7720d45cd1b5/outcome.json) | 2340 | 2340 | -496 | 3360 | 0 | 61 / 64 / 300 | 7.8 | -60 | 60 / 60 / 60 / 60 | 605520 / -603180 | 2 | 20.916 / 0 |
| **A024** strategies/trend_follower.py | [20261107T133000639356Z-9093b6b343bb](../../experiments/runs/20261107T133000639356Z-9093b6b343bb/outcome.json) | -410 | -410 | -3246 | 410 | 0 | 786 / 786 / 786 | -0.521628 | 0 | 0 / 0 / 0 / 1 | -410 / 0 | 393 | 11.130 / 0 |
| **A025** experiments/r1-20261107-125907z-legacy-mm/original.py | [20261107T133005855650Z-e73127a1a0c7](../../experiments/runs/20261107T133005855650Z-e73127a1a0c7/outcome.json) | 154944 | 154944 | 152108 | 922 | 0 | 16212 / 25430 / 1153760 | 0.134295 | 0 | 49 / 84 / 100 / 100 | 154944 / 0 | 7192 | 19.733 / 0 |

## Explicitní parametry a risk

| Konfigurace | Explicitně rozlišený risk a parametry strategie |
| --- | --- |
| A001 | No-trade; žádné příkazy, params `{}`. |
| A002 | `position_limit=20`; `quantity=1`; `quote_offset=0`; `refresh_us=500000` |
| A003 | `position_limit=20`; `quantity=2`; `quote_offset=0`; `refresh_us=100000` |
| A004 | `position_limit=10`; `quantity=1`; `quote_offset=0`; `refresh_us=100000` |
| A005 | `buy_probability=0.4994279994279994`; `position_limit=20`; `quantity=1`; `quote_offset=0`; `refresh_us=100000`; `seed=11`; `sell_probability=0.5007150620673875` |
| A006 | `buy_probability=0.4994279994279994`; `position_limit=20`; `quantity=1`; `quote_offset=0`; `refresh_us=100000`; `seed=23`; `sell_probability=0.5007150620673875` |
| A007 | `buy_probability=0.4994279994279994`; `position_limit=20`; `quantity=1`; `quote_offset=0`; `refresh_us=100000`; `seed=47`; `sell_probability=0.5007150620673875` |
| A008 | `position_limit=20`; `quantity=1`; `quote_offset=0`; `refresh_us=100000` |
| A009 | `position_limit=20`; `quantity=1`; `quote_offset=1`; `refresh_us=100000` |
| A010 | `position_limit=20`; `quantity=1`; `quote_offset=0`; `refresh_us=100000` |
| A011 | `position_limit=20`; `quantity=1`; `quote_offset=0`; `refresh_us=100000` |
| A012 | `position_limit=20`; `quantity=1`; `quote_offset=0`; `refresh_us=100000` |
| A013 | `edge=0.5`; `improve=1`; `lot_size=200`; `max_orders=3`; `max_position=100`; `skew=0.0` |
| A014 | `edge=0.5`; `improve=1`; `lot_size=20`; `max_orders=3`; `max_position=20`; `skew=0.0` |
| A015 | `edge=0.5`; `improve=1`; `lot_size=200`; `max_orders=3`; `max_position=100`; `skew=0.02` |
| A016 | `params.edge=0.25`; `params.flatten_above=1000`; `params.flatten_to=0`; `params.flow_halflife_s=0.6`; `params.flow_skew=0.0`; `params.hard_limit=95`; `params.imbalance_weight=0.0`; `params.inventory_skew=0.05`; `params.level_step=1`; `params.levels=1`; `params.max_improve=0`; `params.pull_imbalance=1.0`; `params.quote_size=60`; `params.regrow=false`; `params.requote_ticks=1`; `params.shrink_imbalance=1.0`; `params.shrink_to=1`; `params.soft_limit=50` |
| A017 | `params.edge=0.25`; `params.flatten_above=1000`; `params.flatten_to=0`; `params.flow_halflife_s=0.6`; `params.flow_skew=0.0`; `params.hard_limit=95`; `params.imbalance_weight=0.0`; `params.inventory_skew=0.01`; `params.level_step=1`; `params.levels=2`; `params.max_improve=0`; `params.pull_imbalance=1.0`; `params.quote_size=95`; `params.regrow=false`; `params.requote_ticks=1`; `params.shrink_imbalance=1.0`; `params.shrink_to=1`; `params.soft_limit=80` |
| A018 | `EDGE=0.5`; `IMPROVE=1`; `LOT_SIZE=200`; `MAX_ORDERS=3`; `MAX_POSITION=100`; `SKEW=0` |
| A019 | `cooldown_us=1000000`; `flow_us=5000000`; `hold_us=1000000`; `momentum_us=1000000`; `position_limit=20`; `quantity=1`; `sample_us=100000`; `threshold_ticks=2` |
| A020 | `cooldown_us=1000000`; `deviation_ticks=2`; `history_us=60000000`; `hold_us=1000000`; `max_spread_ticks=2`; `position_limit=20`; `quantity=1`; `sample_us=100000`; `warmup_us=60000000` |
| A021 | `params.flow_halflife_s=0.6`; `params.flow_skew=0.0`; `params.gamma=0.02`; `params.hard_limit=95`; `params.imbalance_weight=0.0`; `params.k=1.0`; `params.markout_halflife_fills=20.0`; `params.markout_horizon_s=1.0`; `params.markout_widen=1.0`; `params.max_half_spread=10.0`; `params.max_improve=1`; `params.min_half_spread=1.0`; `params.quote_size=5`; `params.requote_ticks=1`; `params.sigma2_prior=1.0`; `params.soft_limit=50`; `params.tau_s=2.0`; `params.vol_halflife_s=60.0`; `params.vol_sample_s=0.5` |
| A022 | `params.edge=0.25`; `params.flatten_above=1000`; `params.flatten_to=0`; `params.flow_halflife_s=0.6`; `params.flow_skew=0.0`; `params.hard_limit=95`; `params.imbalance_weight=0.0`; `params.inventory_skew=0.01`; `params.level_step=1`; `params.levels=2`; `params.max_improve=0`; `params.pull_imbalance=1.0`; `params.quote_size=95`; `params.regrow=false`; `params.requote_ticks=1`; `params.shrink_imbalance=1.0`; `params.shrink_to=1`; `params.soft_limit=80` |
| A023 | `params.buffer=1.0`; `params.lookback=20`; `params.max_position=60`; `params.sample_s=1.0`; `params.scale=1.0`; `params.signal="mean_reversion"`; `params.size=5` |
| A024 | Frozen source: IOC `quantity=1`, nejvýše jeden in-flight order, zákaz stejné strany dvakrát za sebou; vlastní inventory cap není v politice definován (platí engine risk). Konstruktor `{}`. |
| A025 | `EDGE=0.5`; `IMPROVE=1`; `LOT_SIZE=100`; `MAX_POSITION=100`; `SKEW=0` |

Úplné zdroje a aliasy jsou v [plánu](plan.json); každý run má vlastní `request.json`, `source/`, `metadata.json`, `result.json` a `outcome.json`. Prázdný konstruktor neznamená chybějící strategické konstanty; kde jsou v dataclass/class constants, tabulka je uvádí.

## Analytické a technické experimenty

Tyto kontroly se neslévají s tradingovým PnL. Společným relevantním podkladem jsou kauzální D02 train artefakty. Jejich historický market-only Python producent má původní nezávislé FIFO ověření; použití artefaktů netvrdí, že producent byl znovu spuštěn novým nativním enginem. Grid labely, event study a skutečný fill markout se uvádějí odděleně.

| Experiment | Konkrétní receipt | Stav a omezení |
| --- | --- | --- |
| D01 | [ROUND1_SPLITS.cs.md](../../experiments/ROUND1_SPLITS.cs.md) | Původní metadata a hranice zachovány; tato kontrola není ekonomické měření. |
| D02 | [summary.json](../../experiments/r1-20261107-121500z-d02/summary.json) | Původní nezávisle FIFO ověřený D02 producent a jeho train artefakty zachovány; nový trading engine se nevydává za znovu změřený původní producer. |
| D03 | [results.measure.json](../../experiments/r1-20261107-121500z-d03/results.measure.json) | Původní train časování zachováno; čekání na další callback není skutečná private aktivace. |
| D04 | [d04-summary.json](diagnostics-d04-native/d04-summary.json) | Nová nativní TRAIN rekonstrukce a D04 analýza dokončena; spojeno všech 2 646 627 eventů a 225 286 matchů. |
| D05 | [results.measure.json](../../experiments/r1-20261107-121500z-d05/results.measure.json) | Původní train spread/depth evidence zachována; event-time a grid váhy se nemíchají. |
| D06 | [train-analysis.json](../../experiments/r1-20261107-121500z-d06/train-analysis.json) | Původní popisná train volatilita/ACF zachována; překrývající labely nejsou nezávislé příležitosti. |
| D07 | [d07.json](diagnostics-results-v3/d07.json) | Nově změřen event study, s oddělenými vahami eventů/objemu, missing a purge na 40min hranicích. Nejde o strategii po 5ms exekuci. |
| D08 | [verification.json](../../experiments/r1-20261107-121500z-d08/verification.json) | Řízené lifecycle ověření je technická evidence; ekonomická páska pro D08 není potřebná. |
| S09 | [analysis-result.json](../../experiments/r1-20261107-121500z-s09/analysis-result.json) | Původní train touch evidence zachována. Párové srovnání s OFI obsahuje S11, nikoli rozdíl samostatných tabulek. |
| S10 | [s10.json](diagnostics-results-v3/s10.json) | Nově změřen touch versus top-k depth na společných příkladech a horizontech; rozdíl není PnL. |
| S11 | [analysis-d02-train-v1.json](../../experiments/r1-20261107-121500z-s11/analysis-d02-train-v1.json) | Původní párové S11/S09 měření na společné masce zachováno; neprokázalo převahu OFI nad touch. |
| S12 | [s12.json](diagnostics-results-v3/s12.json) | Nově změřen podepsaný agresivní objem na 0.1/1/5s cílech a třech train blocích. |
| S13 | [train-analysis.json](../../experiments/r1-20261107-121500z-s13/train-analysis.json) | Původní train momentum evidence je dostupná přímo v artefaktu; původní prázdný text výsledků ji neinterpretoval. |
| S14 | [s14.json](diagnostics-results-v3/s14.json) | Nově změřena kauzální reversion feature včetně warmup, missing a skupin spreadu; bez tradingového PnL. |
| S15 | [s15.json](diagnostics-results-v3/s15.json) | Nově změřen expanding OLS: touch versus touch plus cancel/replenishment. Jde o postupné hodnocení uvnitř train, nikoli rezervovanou validation. Malý MSE přínos není potvrzená obchodní výhoda. |
| S16 | [s16.json](diagnostics-results-v3/s16.json) | Nově změřeny signály na společné masce ve spread/volatility skupinách. Volatility median je popisné rozdělení daného train bloku, nikoli kauzálně fitovaný predikční klasifikátor. |

Nové `diagnostics-results-v3` jsou finální receipts; předchozí neúplné diagnostické pokusy jsou zachovány v ignorovaných logs a původní reporty v přesných archivech. V3 opravuje D07 purge na 40min hranicích a práci s chybějícím aktuálním mid; S15 fit čeká také na skutečné uplynutí horizontu. Každý výstup nese vstupní/source hashe a missing/purge počty. S16 používá popisné rozdělení podle volatility daného bloku; nejde o live kauzální režimový model. S15 postupné vnitrotrain hodnocení není rezervovaná validation.

## Závěry a zbývající rozsah

Všechny tři plánované R31 seedy 11/23/47 jsou nyní skutečně přehrány; původní dva seedy zůstávají historií. Pravděpodobnosti jsou původní zmrazené parametry, ne nové ladění. Všechny varianty se reportují, žádný seed se nevybírá podle PnL.

R25 má samostatné latency stress receipts mimo jednotnou 5ms kohortu; R32 je explicitně retrospektivní srovnání jednotlivých změn na již pozorovaném train, nikoli factorial rozklad kombinované strategie. Konkrétní stav a odkazy jsou níže. Certified-pnl zůstává koncept bez kompletního dokázaného oracle certifikátu; netvrdíme dokončené ekonomické měření této odlišné otázky.

Toto je reprodukce a srovnatelné měření na známém train. Nejde o statistický důkaz, private skóre ani nové povýšení strategie. Dřívější validation expozice v mm-capacity zůstává hlášena; dřívější celopáskový přístup je nyní doložen zachovanou provenance a zachycenými zdroji z c7aeb3f: hash odpovídá přesnému Round 1 a poslední zpracovaný market čas dosahuje konce pásky. Jde o historickou expozici rezervy, která vyvrací týmovou unseen garanci. Tato kontrola nečetla testové ekonomické výsledky ani raw tape. Podrobnosti: [audit expozice](EXPOSURE_AUDIT.cs.md) a [strojový receipt](exposure-audit.json). Neměnný manifest a splity zůstaly zachovány. Tento audit neotevřel validation, test, final ani soutěžní submission.

## Ověření a reprodukce

```bash
.venv/bin/python -m unittest discover -s research/experiment_alignment_20261107 -p test_alignment.py -v
.venv/bin/python -m unittest discover -s research/experiment_alignment_20261107 -p test_diagnostics.py -v
.venv/bin/python research/experiment_alignment_20261107/build_report.py
python experiment.py catalog --check
```

Kontroly alignment ověřují přesné bajty všech 39 archivů, strukturu a odkazy reportů, manifest, všechny aliasy a konkrétní request/outcome společné kohorty. Výsledky běhů nejsou odhadnuty z testů. Cesty v byte-identických archivech zůstávají původní a vyhodnocují se vůči původnímu adresáři experimentu.

## Diagnostiky skutečných nových běhů

R29 fee stress a R30 continuous blokové příspěvky jsou hotové pro všech 25 běhů; konkrétní receipt pro každý run je v [indexu](trading-diagnostics/index.json). R30M event-time fill markout 0.1/1/5 s byl změřen pro šest předem uvedených politik (T18, T20, inventory cap100/cap20, current a legacy). U zbývajících 19 politik není tato dodatečná diagnostika změřena; základní tradingové metriky jsou kompletní pro všech 25. Markout není PnL ani market-wide alpha.

Hypotetický fee 0.1/lot mění T18 2836 na 1078.8, T20 1590 na -54 a inventory cap20 87906 na 47842.6. Jde o postprocessing nezměněných fillů, nikoli nový engine run s fees.

R25: **completed**, [r25.json](risk-checks/20261107T133411022787Z-a47cb2b24790/r25.json).

R32: **completed**, [r32-v2.json](risk-checks/20261107T133411022787Z-a47cb2b24790/r32-v2.json).

R25 používá stejný T18 source/params a pouze záměrně mění latenci 5→10/20/25/50 ms; nepatří do strict 5ms comparison. PnL postupně 2836/2813/2640/2260/1967, penalty vždy 0: původní 10/20ms podmínka je podpořena pouze na známém train. R32 ukazuje všech osm kontrol/variant bez dodatečného výběru; autoritativní r32-v2.json opravuje textovou délku OFI okna na 100ms, původní neměnný r32.json a mechanism-correction.json zůstávají zachovány. Změna size na2 zvedla absolutní PnL, nikoli izolovaný signál.

## Zachycené nativní sestavení

[Archiv native payload](native-artifacts.tar.gz) a [hashy/ABI manifest](native-artifacts.json) zachovávají čtyři původní binární moduly a jejich build manifest sdílené všemi 25 snapshots. ABI je CPython 3.13/Linux x86_64. Pro obnovení chybějících ignored binárních souborů konkrétního snapshotu použij:

```bash
tar -xzf research/experiment_alignment_20261107/native-artifacts.tar.gz -C experiments/runs/<run-id>/source/
```

Jiné sestavení/prostředí vyžaduje nový candidate/run; starý důkaz se nepřepisuje. Archiv ani hash sám neprokazují správnost modelu nebo přenos na jiný systém.

## Souběžná validation jiného workflow

Během auditu byla do main začleněna samostatná [validation.decision.json](../round1_execution_20261107/validation.decision.json) podle [frozen protokolu](../round1_execution_20261107/validation.frozen.json): C004, T20 a no-trade, vybrán C004. Jde o jiný split a původní execution cohort; tyto tři výsledky nevstupují do společného 25řádkového TRAIN srovnání a tento audit je znovu nepřehrává. Neplatí tedy globální tvrzení, že tým validation nikdy neotevřel. Existující výběr se tímto auditem nepřepisuje. Tvrzení frozen protokolu o předchozí expozici je třeba číst spolu s hlášenou mm-capacity expozicí a auditovaným původem.

Úplné mapování všech diagnostických receipts: [trading-diagnostics/index.json](trading-diagnostics/index.json).
