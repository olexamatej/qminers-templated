# C006 reducing-side hold — předregistrovaný grid

Dominik Huml / gpt-6.1-sol / medium.

Hypotéza z dodaného auditu: pasivní redukce inventáře proti souhlasné predikci ztrácí markout; při souhlasné predikci nad prahem proto stáhnout redukující stranu. Parent: `/home/dev/.t3/worktrees/qminers-templated/r3-sprint/experiments/r3-20261108-005800z-r2regime-transfer/strategy_C006.py`, SHA-256 `daf1eb821594fc10f7b3f60cc5ff218de4be8df4359ae8acfec5ca8995e4ec55`.

Předem daný grid: hold_off (0, False), hold030 (0.3, False), hold060 (0.6, False), hold090 (0.9, False), hold060calm (0.6, True). Jen konstanty odlišují varianty. Bez dalšího ladění a bez vlastního výzkumného verdiktu.

Mechanismus používá lokální `pred` po R3 residualu, případném clipu a přičtení `fv_signal` (pasivní fair/pull forecast). `self.pred` je uložen dříve, před FV, a zde se nepoužívá. C006 pro IOC používá `t_pred`, který se od pasivního forecastu může podle režimu lišit; IOC se nemění. Guard po IOC rozhodnutí a před `_side` nastaví redukující target na nulu. `_side` pak ruší existující běžné pasivní kotace a nevloží nové; objednávky druhu >=8 zůstávají chráněné původní logikou. Calm znamená `not gated`. Rušení podléhá původní 5ms latenci.

Ověření: L0, přesná off-parita sdíleného harnessu, všech pět konfigurací přes stejný harness. Statická kontrola potvrdila, že po odebrání dvou konstant a jednoho guardu jsou všechny soubory přesně C006; AST parsing všech pěti prošel. Hodnocení výhradně `/tmp/qm-paired/harness/eval_cand.py`: train [0,3600), validation [3600,4800), pět WF foldů; test [4800,6000) zakázán. Harness vyžaduje native engine a tiskne vlastní fixní verdict. Explicitní zadání nahrazuje obecný runner/registraci/merge workflow; žádná změna main, fetch, push ani submission.

Příkazy: `python3 /tmp/qm-paired/harness/eval_cand.py --name hold_off --cand <absolutní cesta>/hold_off.py --parity`; dále pro každé jméno `python3 /tmp/qm-paired/harness/eval_cand.py --name <jméno> --cand <absolutní cesta>/<jméno>.py --jobs 2`. Výsledky dokončeny 2026-11-08 02:21 UTC, do devíti minut od zahájení práce. Autoritativní receipts: `/tmp/qm-paired/harness/runs/<jméno>.summary.json`.

## Skutečné výsledky sdíleného harnessu

```text
PARITY hold_off: OK  val 103492.00 (C006 103492.00)  train 341238.56 (C006 341238.56)
```

| name | train | Δtrain | ΔH1 | ΔH2 | val | Δval | WF Σ | ΔWF | folds won | t60 (80 min) | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hold_off | 341239 | +0 | +0 | +0 | 103492 | +0 | 221018 | +0 | 0/5 | +0.00 | **FAIL** |
| hold030 | 315907 | -25332 | -18394 | -6938 | 103954 | +462 | 214311 | -6707 | 0/5 | -2.29 | **FAIL** |
| hold060 | 341239 | +0 | +0 | +0 | 103492 | +0 | 221018 | +0 | 0/5 | +0.00 | **FAIL** |
| hold090 | 341239 | +0 | +0 | +0 | 103492 | +0 | 221018 | +0 | 0/5 | +0.00 | **FAIL** |
| hold060calm | 341239 | +0 | +0 | +0 | 103492 | +0 | 221018 | +0 | 0/5 | +0.00 | **FAIL** |

Verdikty výše jsou doslovný výstup harnessu, bez vlastní změny kritérií. `hold_off` je paritní kontrola; FAIL v tabulce znamená nesplněné kladné zlepšení, nikoli selhání parity. `hold060`, `hold090` a `hold060calm` mají nulové rozdíly ve všech hlášených metrikách. C006 již používá `PULL_TH = 0.6`: při `pred > 0.6` stahuje sell a při `pred < -0.6` buy; nové prahy 0.6/0.9 se proto s existujícím pullem překrývají (nový guard má inkluzivní hranici). `hold030` mění chování v nižším pásmu a obdržel FAIL. Žádné dodatečné ladění, full tape ani test segment nebyly spuštěny.

Summary receipts jsou zachovány vedle tohoto reportu a odpovídají skutečným SHA-256 kandidátů. Plné curves a výsledky zůstávají v původním `/tmp/qm-paired/harness/runs/`. Nativní backend vynucuje assert v `run_curve.py`.

| Soubor | SHA-256 |
| --- | --- |
| `/home/dev/.t3/worktrees/qminers-templated/t3-637a82bf/research/r3x_hold/hold_off.py` | `a8dace6d51834614059c2a3984253b646ae25ccad60e6073ed5df805ff259536` |
| `/home/dev/.t3/worktrees/qminers-templated/t3-637a82bf/research/r3x_hold/hold030.py` | `2a8f2f5f59bd17e061ced2a7d98125f45851e344b6f057666d7d87deb2deea4a` |
| `/home/dev/.t3/worktrees/qminers-templated/t3-637a82bf/research/r3x_hold/hold060.py` | `66f9acced2e8c7c0b9b781936cb199c5e83d103b22759aef40199385afb655fa` |
| `/home/dev/.t3/worktrees/qminers-templated/t3-637a82bf/research/r3x_hold/hold090.py` | `4841e99c25080c673eb23893225b352dab84459fe5493ac9b457578241702d05` |
| `/home/dev/.t3/worktrees/qminers-templated/t3-637a82bf/research/r3x_hold/hold060calm.py` | `77fe3a9f4314349ecf5f5ba3e9069b2f8cb88ba346bdbea2a3dbc21bf038d61f` |

Implementační commit: `bc12c2598c830fd5ff421d0fc8e282235fc82d66`. Během přípravy se větev externě přejmenovala z `t3/637a82bf` na `t3/c006-hold-variants` a ve stejném adresáři souběžně vznikl `strategy_hold_off.py`; byl zachován a zahrnut do prvního commitu, ale není součástí hodnoceného gridu. Jeho obsah jsem neupravoval. Žádná historie nebyla přepisována.
