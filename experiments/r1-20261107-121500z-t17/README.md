# r1-20261107-121500z-t17 — Strategie bez obchodů

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-luna · xhigh. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](../runs/20261107T122828140921Z-bffc725b80ee/outcome.json) |
| Vyhodnocení | [Hotovo](../runs/20261107T122828140921Z-bffc725b80ee/outcome.json) |
| Začlenění | [Začleněno](../runs/20261107T122828140921Z-bffc725b80ee/outcome.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T122828140921Z-bffc725b80ee](../runs/20261107T122828140921Z-bffc725b80ee/outcome.json) | r1-20261107-121500z-t17-C001 | — | 362e8208 / train | Dokončeno | 0 | 0 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Prázdná strategie dává nulový účet.

Mechanismus: Round 1 campaign T17: No trade. Mechanism and dependencies: D08. Prior sample conclusions are not transferred.

Kritérium před měřením: PnL=cash=inventory=penalty=own_fill_events=0 na příslušném splitu. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: T17; tracking: runner; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

T17.prepare dokončeno a nezávisle ověřeno koordinátorem: 2 syntetické testy skutečného enginu prošly. [Handoff](handoff.json), [testy](test_analysis.py). Strategie je byte-identická starter template (SHA-256 f6513d77cd9d83a6e5f8ab817ea196aa678b5ec6431f287872724da76ed9d2f3). V řízeném replayi cash/inventory/PnL/penalty/fills/volume přesně 0. Jde jen o technickou kontrolu; Round 1 měření čeká na D08. Engine 5 ms, FIFO, explicitní fees 0, public depth 20; flat-cold-start-market-history-eof-drain-v1. Pending cancel rezervuje kapacitu až do potvrzení.

## 3. Výsledky a rozhodnutí

completed / archive (technická baseline, žádná obchodní výhoda). [Request](../runs/20261107T122828140921Z-bffc725b80ee/request.json), [outcome](../runs/20261107T122828140921Z-bffc725b80ee/outcome.json), [zmrazený source](../runs/20261107T122828140921Z-bffc725b80ee/source/experiments/r1-20261107-121500z-t17/strategy.py). Celý train: 2 646 627 eventů. PnL=0, cash=0, inventory=0, penalty=0, fills=0, own_fill_events=0, traded_volume=0, sampled drawdown=0. Účetní kontrola supported; nejistota o obchodní výhodě se zde nehodnotí. Runtime 15.733 s, actual_end_us=last_market_event_us=7199997241. Kandidát r1-20261107-121500z-t17-C001; engine5ms/FIFO/fees0/public20, flat-cold-start-market-history-eof-drain-v1. Žádný validation/test. Další test: T18 vůči této baseline při shodném kontextu.
