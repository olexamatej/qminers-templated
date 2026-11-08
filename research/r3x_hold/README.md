# C006 reducing-side hold — předregistrovaný grid

Dominik Huml / gpt-6.1-sol / medium.

Hypotéza z dodaného auditu: pasivní redukce inventáře proti souhlasné predikci ztrácí markout; při souhlasné predikci nad prahem proto stáhnout redukující stranu. Parent: `/home/dev/.t3/worktrees/qminers-templated/r3-sprint/experiments/r3-20261108-005800z-r2regime-transfer/strategy_C006.py`, SHA-256 `daf1eb821594fc10f7b3f60cc5ff218de4be8df4359ae8acfec5ca8995e4ec55`.

Předem daný grid: hold_off (0, False), hold030 (0.3, False), hold060 (0.6, False), hold090 (0.9, False), hold060calm (0.6, True). Jen konstanty odlišují varianty. Bez dalšího ladění a bez vlastního výzkumného verdiktu.

Mechanismus používá lokální `pred` po R3 residualu, případném clipu a přičtení `fv_signal` (pasivní fair/pull forecast). `self.pred` je uložen dříve, před FV, a zde se nepoužívá. C006 pro IOC používá `t_pred`, který se od pasivního forecastu může podle režimu lišit; IOC se nemění. Guard po IOC rozhodnutí a před `_side` nastaví redukující target na nulu. `_side` pak ruší existující běžné pasivní kotace a nevloží nové; objednávky druhu >=8 zůstávají chráněné původní logikou. Calm znamená `not gated`. Rušení podléhá původní 5ms latenci.

Ověření: L0, přesná off-parita sdíleného harnessu, všech pět konfigurací přes stejný harness. Statická kontrola potvrdila, že po odebrání dvou konstant a jednoho guardu jsou všechny soubory přesně C006; AST parsing všech pěti prošel. Hodnocení výhradně `/tmp/qm-paired/harness/eval_cand.py`: train [0,3600), validation [3600,4800), pět WF foldů; test [4800,6000) zakázán. Harness vyžaduje native engine a tiskne vlastní fixní verdict. Explicitní zadání nahrazuje obecný runner/registraci/merge workflow; žádná změna main, fetch, push ani submission.

Příkazy: `python3 /tmp/qm-paired/harness/eval_cand.py --name hold_off --cand <absolutní cesta>/hold_off.py --parity`; dále pro každé jméno `python3 /tmp/qm-paired/harness/eval_cand.py --name <jméno> --cand <absolutní cesta>/<jméno>.py --jobs 2`. Výsledky zatím nezměřeny. Autoritativní receipts: `/tmp/qm-paired/harness/runs/<jméno>.summary.json`.
