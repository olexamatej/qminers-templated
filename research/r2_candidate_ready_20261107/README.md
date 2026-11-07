# HB5 + TSL0 + VOL21: lokální technická připravenost

2026-11-07. Dominik Huml / gpt-6.1-sol / low. Pouze lokální kontrola, bez submission. `submit_strategy.py` nebyl spuštěn.

Runtime a paměť na požadovaném train segmentu procházejí. Úplnou submission kompatibilitu nelze potvrdit: kandidát importuje `math`, které není v doslovném seznamu importů zadání. Repo připouští omezenou standardní knihovnu, ale úplný serverový allowlist neobsahuje. Kandidáta jsem kvůli tomuto rozporu neměnil.

| Kontrola | Výsledek | Evidence |
| --- | --- | --- |
| Python 3.13 | PASS | 3.13.15, lead `.venv/bin/python` |
| Jeden soubor ≤1 MiB | PASS | R1 fixed 30 467 B; R2 fit 30 706 B |
| Jedna BaseStrategy třída, konstruktor bez argumentů | PASS | AST, compile, skutečný loader obou souborů |
| Zakázaná jména/atributy, dunder mimo `__init__`, `.format` | PASS | `static.json`, žádný nález |
| Importy vůči doslovnému seznamu zadání | FAIL | `from math import ceil, floor, log1p, tanh` |
| Kompletní serverový sandbox | NEOVĚŘENO | Repo nemá kompletní lokální checker ani allowlist |
| 1 CPU | PASS | `taskset -c 18`, affinity `[18]` v obou procesech |
| Train replay <900 s | PASS | Reference 39,49 s; native 35,07 s, včetně startu Pythonu |
| Max RSS <2 GB | PASS | Reference 49 104 KiB; native 50 748 KiB |
| Pouze `[67,3600000000)` µs | PASS | 1 313 720 událostí; poslední 3 599 997 532 µs |
| Reference/native shoda | PASS | Přesně shodné všechny položky `result`, počet událostí |
| R2 kopie mění pouze COEF/INTERCEPT | PASS | Normalizované AST shodné; přepis pouze dvou assignment rozsahů |
| Nový fit / submission | NEPROVEDENO | Převzaty existující koeficienty, žádné odeslání |

## Rozsah a původ artefaktů

Lead checkout byl pouze čten: `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first`. Pozorovaný HEAD a hashe simulator zdrojů jsou v `provenance.json`; lead se během práce měnil jinými procesy. Vlastní checkout před prací: `t3/dffadebd`, HEAD `3e6313e42e681c9667c2e25d88ae52bfd4e41285`, čistý.

Originál: `experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py`, jeho byte-kopie je `candidate_vol21_r1fixed.py`. Oba replaye měří právě tuto původní R1 fixed variantu. Výstup `candidate_vol21_r2fit.py` byl kompilován a načten, ale nebyl samostatně replayován. Úkolem bylo provést dva replaye hlavního kandidáta, ne nové ekonomické vyhodnocení fitu.

Fit: `experiments/runs/20261107T200914766696Z-cacbe697918a/folds/5/fit.json`, zde byte-kopie `fit.json`. Jde o HB25 OLS posledního dostupného kauzálního fitu: trénovací prefix **`[67,3150000008)` µs**, nikoli celý train `[67,3600000000)`. První použitý feature timestamp 60 000 857 µs, poslední 3 148 992 910 µs, lookback 60 000 000 µs, label end offset 1 005 000 µs, 1 126 839 řádků, rank 26. Žádný nový fit nebyl proveden. Původní komentář o R1 byl zachován, aby se soubor lišil jen v COEF/INTERCEPT; rozhodující provenance je tento report a `fit.json`.

R2 fit SHA-256: `ed00d082c5c1eea72b68acc7052ac8867accb4c4efb8f4c5d0f7e070fef37886`.
R1 fixed SHA-256: `d0dd49d0312a65dbd86162713886daa742ea68f5e288e99d962bb9221577b495`.

## Měření a omezení závěru

| Backend | Celkový wall čas | Samotné sim.run | User CPU | Max RSS | Exit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python reference, QMINERS_PYTHON=1 | 39,49 s | 39,352 s | 39,02 s | 49 104 KiB | 0 |
| Native, QMINERS_PYTHON=0 | 35,07 s | 34,910 s | 34,79 s | 50 748 KiB | 0 |

Jeden běh na backend, postupně, bez logů a progressu. Nejde o opakovaný benchmark speedupu. CPU využití 98/99 %, proces je převážně omezen CPU. Před měřením load average 7,90/7,89/7,77, dostupných 14 CPU; sdílený stroj, souběžná práce jiných procesů nebyla zastavována. Paměť byla měřena pro celý proces, limit 2 GB nebyl vynucen. Čas zahrnuje simulator i callbacky; není predikcí přesného času na organizátorově stroji ani celé skryté pásce. Zde má reference přibližně 22,8násobnou rezervu vůči 900 s.

Shodný diagnostický výsledek: PnL 97 853, fills 5 863, volume 610 418, final inventory 100, penalty 500. Toto je in-sample technický replay, ne důkaz OOS výkonu. R2 fit používá budoucí data vůči začátku tohoto train segmentu, proto s ním netvrdíme kauzální train replay.

Nativní backend v lead prostředí při prvním ověření neaktivní (fallback). Zdroje `simulator/` a `build_native.py` byly byte-kopírovány do `/tmp/r2-ready-native`, tam přeloženy lead Pythonem. Hashe zdrojů byly porovnány s leadem. Backend byl v měřeném procesu explicitně assertován jako `simulator._engine_native`. Build do měřeného času nepatří. PYTHONPATH native měření musí mít `/tmp/r2-ready-native` před leadem, jinak jde o fallback. Kopie v `/tmp` není trvalá součást artefaktu.

Převzaty kontrolní podmínky z `finalization_tools/verify.py` (compile, jedna třída, velikost) a rozšířeny o AST zákazy v `prepare_and_check.py`. Celý nesouvisející synthetic suite nebyl spouštěn. `submit_strategy.py` byl pouze přečten a žádný checker neobsahuje. Kontrola AST není úplnou bezpečnostní emulací serveru.

## Reprodukce

Z kořene tohoto worktree; `L` označuje výše uvedený lead checkout. `prepare_and_check.py` obnoví kopie a statickou kontrolu z lead zdrojů, proto před opakováním ověřit jejich hashe. Přesné příkazy měření jsou také v `*.time.txt`.

```bash
L=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first
O=research/r2_candidate_ready_20261107
PYTHONDONTWRITEBYTECODE=1 "$L/.venv/bin/python" "$O/prepare_and_check.py"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$L" QMINERS_PYTHON=1 /usr/bin/time -v taskset -c 18 "$L/.venv/bin/python" "$O/replay.py" simulator.simulator
# Po překladu byte-kopie lead simulatoru v /tmp/r2-ready-native:
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/r2-ready-native:"$L" QMINERS_PYTHON=0 /usr/bin/time -v taskset -c 18 "$L/.venv/bin/python" "$O/replay.py" simulator._engine_native
```

`reference.json`, `native.json`, `*.time.txt`, `*.stderr.txt`, `static.json` a `parity.json` obsahují skutečné výsledky. Verification L0: reálný loader, přesný dvoukonstantový diff, dva omezené replaye a shoda výsledků. Nebyl vytvořen persistentní verification target ani změněn katalog kampaně.
