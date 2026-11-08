# R3 stale quote cancellation — předregistrace

Dominik Huml / gpt-6.1-sol / medium.

Hypotéza: rušení pasivních kotací po nepříznivém pohybu mid omezí adverse selection.
Parent: C006, zdroj `/home/dev/.t3/worktrees/qminers-templated/r3-sprint/experiments/r3-20261108-005800z-r2regime-transfer/strategy_C006.py`.

Pevný grid: stale_off (0,100 ms), s1h100 (1 tick,100 ms), s1h300 (1,300 ms), s2h100 (2,100 ms), s2h300 (2,300 ms). Okno vždy 250 ms. Žádné další ladění. Jediným evaluátorem je `/tmp/qm-paired/harness/eval_cand.py`; verdikt určuje jeho pevné pravidlo. Povolen train [0,3600), validation [3600,4800) a pět train WF foldů; test [4800,6000) se nespouští.

Monotónní fronty uchovávají maxima mid a −mid ze snapshotů s platným market bid/ask. Levá hranice okna je zahrnuta. Každý další trigger prodlouží zákaz kotací o hold od daného callbacku. Zákaz používá stávající `_side` s nulovým targetem: ruší jen běžné pasivní kotace, příkazy ponechává v evidenci se stavem cancel-sent až do privátního potvrzení. Takes, unwind i jejich existující nastavení rizika zůstávají stejné.

Ověření L0: vypnutá parita a všechny předepsané konfigurace ve sdíleném harnessu. Parita prošla; všechny čtyři aktivní varianty dokončeny s verdiktem FAIL ze sdíleného harnessu.

## Skutečné výsledky

PARITY stale_off: OK  val 103492.00 (C006 103492.00)  train 341238.56 (C006 341238.56)

| name | train | Δtrain | ΔH1 | ΔH2 | val | Δval | WF Σ | ΔWF | folds won | t60 (80 min) | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s1h100 | 332672 | -8567 | -4106 | -4461 | 116959 | +13467 | 217787 | -3231 | 2/5 | +0.41 | **FAIL** |
| s1h300 | 329927 | -11312 | -2295 | -9017 | 116055 | +12563 | 208717 | -12301 | 1/5 | +0.08 | **FAIL** |
| s2h100 | 338556 | -2683 | -1773 | -910 | 108266 | +4774 | 219650 | -1368 | 1/5 | +0.43 | **FAIL** |
| s2h300 | 336895 | -4344 | -2370 | -1974 | 108179 | +4687 | 218218 | -2800 | 0/5 | +0.07 | **FAIL** |

Verdikty výše jsou doslovný výstup harnessu, bez vlastního rozhodovacího pravidla. `stale_off` sloužil podle zadání pouze pro paritu. Všechny procesy skončily s kódem 0. Harness `run_curve.py` ověřuje aktivní nativní engine. Syntaxe všech pěti souborů a rozdíly pouze ve dvou grid konstantách ověřeny přes AST a normalizované zdroje; nejde o samostatný evaluator. Samostatný syntetický test cancel-latency nebyl spouštěn.

Incumbent SHA-256: `daf1eb821594fc10f7b3f60cc5ff218de4be8df4359ae8acfec5ca8995e4ec55`. Implementace měřená z commitu `f9751930`. Příkazy, stdout a původní summary JSON jsou v `evidence/`; kompletní křivky zůstávají ve sdíleném `/tmp/qm-paired/harness/runs/`.

Cancel není okamžitý: původní 5ms latence a možnost mezitímního fillu zůstávají. Stávající `OVERSUB`/`TAKE_OVERSUB` C006 se nemění; cancel-sent objednávky zůstávají v evidenci, ale rodičovské replace sizing může jejich expozici záměrně ignorovat. Neplatný či jednostranný book zachovává původní cancel-all a nevytváří nový mid vzorek.

Kandidáti a SHA-256:

```text
/home/dev/.t3/worktrees/qminers-templated/t3-450ebcea/research/r3x_stale/s1h100.py  5f768e8585c9f474d25e82bc5ce5845b7ba36361eb256dceda265a2cec3239d6
/home/dev/.t3/worktrees/qminers-templated/t3-450ebcea/research/r3x_stale/s1h300.py  72340e6ee23ff8f7ba8326bc47b4c78cd44e246c47e0a8fa6cdd3def567b5684
/home/dev/.t3/worktrees/qminers-templated/t3-450ebcea/research/r3x_stale/s2h100.py  23b7b7e498d5fab78325328e744a976f02ed2f0bc474f7b43cf9638ca439e923
/home/dev/.t3/worktrees/qminers-templated/t3-450ebcea/research/r3x_stale/s2h300.py  5b3b789d97d002d7c4e2528010581df06eca7dd6f6ded97874038596745195b7
/home/dev/.t3/worktrees/qminers-templated/t3-450ebcea/research/r3x_stale/stale_off.py  e40475626e855fa8d1978cb3469e6a177fff44e368a0a2e743538846e74d5aa9
```
