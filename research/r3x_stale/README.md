# R3 stale quote cancellation — předregistrace

Dominik Huml / gpt-6.1-sol / medium.

Hypotéza: rušení pasivních kotací po nepříznivém pohybu mid omezí adverse selection.
Parent: C006, zdroj `/home/dev/.t3/worktrees/qminers-templated/r3-sprint/experiments/r3-20261108-005800z-r2regime-transfer/strategy_C006.py`.

Pevný grid: stale_off (0,100 ms), s1h100 (1 tick,100 ms), s1h300 (1,300 ms), s2h100 (2,100 ms), s2h300 (2,300 ms). Okno vždy 250 ms. Žádné další ladění. Jediným evaluátorem je `/tmp/qm-paired/harness/eval_cand.py`; verdikt určuje jeho pevné pravidlo. Povolen train [0,3600), validation [3600,4800) a pět train WF foldů; test [4800,6000) se nespouští.

Monotónní fronty uchovávají maxima mid a −mid ze snapshotů s platným market bid/ask. Levá hranice okna je zahrnuta. Každý další trigger prodlouží zákaz kotací o hold od daného callbacku. Zákaz používá stávající `_side` s nulovým targetem: ruší jen běžné pasivní kotace, příkazy ponechává v evidenci se stavem cancel-sent až do privátního potvrzení. Takes, unwind i jejich existující nastavení rizika zůstávají stejné.

Ověření L0: vypnutá parita a všechny předepsané konfigurace ve sdíleném harnessu. Výsledky zatím nezměřeny.
