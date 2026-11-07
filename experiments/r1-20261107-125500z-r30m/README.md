# R30M — skutečné fill markouty z replay logů

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Campaign experiment without a recorded delegate; coordinator model and effort assumed.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | Čeká |
| Měření | Čeká |
| Vyhodnocení | Čeká |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Předregistrace nové revize analytické evidence R30; parent T18 a R30.
Pouze TRAIN [8661,7200000000)us, dataset362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.
Vstupy skutečné immutable tracker request/outcome a ignorované fills/book_deltas logy,
žádný nový replay ani zdrojová tape. Při registraci měření ještě neproběhlo. Aktuální stav je v generované části nahoře.

Předem zmrazená diagnostika: h=100000/1000000/5000000us;
sign(fill_side)*(market_mid_at_fill_plus_h-fill_price), perlot i perfill;
as-of stav po všech událostech se stejným timestampem, bez extrapolace po actual_end.
Tři pevné bloky [8661,2400000000),[2400000000,4800000000),[4800000000,7200000000).
Budoucí target zůstává ve stejném bloku; vyřazení na hranici a missing rozlišit.
Nezávislé množství vzorků není počet fillů;60s časové cluster uncertainty.
Market-owned kniha ze skutečného běhu obsahuje vliv našich exekucí.
Mid markout není obchodní PnL; terminal sweep převzít a ověřit podle enginu.
Riziko, fees0,5ms FIFO a account se nemění; validation/test zavřené.

Přístup pouze do vlastního experimentového adresáře; coordinator registruje/integruje.
