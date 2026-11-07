# R30M — skutečné fill markouty z replay logů

Předregistrace nové revize analytické evidence R30; parent T18 a R30.
Pouze TRAIN [8661,7200000000)us, dataset362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.
Vstupy skutečné immutable tracker request/outcome a ignorované fills/book_deltas logy,
žádný nový replay ani zdrojová tape. Výsledek not run.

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
