# Jednotné přeměření experimentů — 7. 11. 2026

Cíl: dohledat všechny pokusy, zachovat původní tvrzení a znovu změřit existující obchodní politiky v jediném prostředí. Neprovádíme nový tuning ani výběr na validation/test.

- Dataset: `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; pouze train `[8661,7200000000)` µs, přesně 2 646 627 událostí.
- Účet: `flat-cold-start-market-history-eof-drain-v1`, cash/inventory 0, market prefix bez callbacků, strategie se zahřívá uvnitř úseku, EOF doběh a terminální sweep zachovány.
- Engine: aktuální zachycené zdroje a nativní sestavení, backend ověřen uvnitř workeru. CPython a všechny závislosti shodné. Jedno vlákno BLAS/OMP. Souběžnost běhů ovlivňuje runtime; runtime není benchmark rychlosti.
- Podmínky: FIFO, latency 5 ms, public depth 20 ticků, žádné fees, penalty-free ±100, rejection limit 1000, penalty 10 000/s. Parametry strategie zůstávají explicitní léčbou; cap10/cap20/cap100 a quantity1/2/200 nejsou stejný risk a nesmějí se vydávat za izolovaný signál.
- Metriky obchodování: PnL, delta vůči no-trade a maker T18, sampled drawdown, penalty, unique filled order IDs, fill matches, lots, terminal inventory, abs inventory quantiles, terminal markout, uzavřené cykly, runtime/exit status. PnL/lot je doplňková normalizace, ne důkaz výhody. No-trade má PnL/lot `null`.
- Analýzy: společný kauzální D02 train artefakt, pokud je relevantní; horizonty 0.1/1/5 s, 40min bloky, purge podle skutečného času zdroje labelu. Predikční diagnostika nemá smyšlené PnL. Technická kontrola nemá ekonomickou výkonnost. Změněný mask/support se uvádí explicitně.
- Archivace: původní reporty v jejich `archive/20261107-before-alignment.md`; runner records a původní analytické JSON se nemění. Nové candidate/run ID pro každou měřenou konfiguraci, duplicity stejných parametrů/seedu/zdroje sdílí jeden nový run přes explicitní mapování.
- Kritérium dokončení: všechny reporty mají typ, původ a stav, všechny proveditelné již existující obchodní konfigurace nový dokončený train běh nebo zachovanou konkrétní chybu; strict `compare` přijme společnou cohort, katalog a cílené kontroly projdou. Chybějící implementace není dokončený experiment.

Původní hypotézy se po výsledcích nepřepisují. Nové měření ověřuje reprodukci a srovnatelnost, nikoli unseen edge. Rozpory v dřívější expozici rezervy se evidují; tento audit rezervu neotevírá.
