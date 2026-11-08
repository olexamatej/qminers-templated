# r3-20261108-005800z-r2regime-transfer

## Oprava doporučení 2026-11-08

Doporučení vráceno na **C003**; C006 je nepromovaný pokus (WF +1,85 % pod 2% prahem). Starší tvrzení a výsledky zůstávají historií. Interpretace připojena přes `experiment.py note` k běhům C003 a C006; [zdůvodnění a ověřovací replay](../../sprint/R3_CANDIDATE_CORRECTION.cs.md). Arena final se touto opravou nemění.


<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · claude-opus-5-5 · high; LufyCZ · gpt-6.1-sol · high; Padias · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T005746756268Z-dd4836e23554](../runs/20261108T005746756268Z-dd4836e23554/outcome.json) | r3-20261108-005800z-r2regime-transfer-C001 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T005753577807Z-54b02ed91e21](../runs/20261108T005753577807Z-54b02ed91e21/outcome.json) | r3-20261108-005800z-r2regime-transfer-C001 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 206293 | 9800 | 400 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41258.6 | 5501.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27186.0; F2: 41313.0; F3: 65228.0; F4: 27595.0; F5: 44971.0 |
| [20261108T010012657393Z-b7a8413552ad](../runs/20261108T010012657393Z-b7a8413552ad/outcome.json) | r3-20261108-005800z-r2regime-transfer-C003 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T010012750580Z-022af35ea69a](../runs/20261108T010012750580Z-022af35ea69a/outcome.json) | r3-20261108-005800z-r2regime-transfer-C002 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 215759 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43151.8 | 5753.58 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 29367.0; F2: 41698.0; F3: 69947.0; F4: 30001.0; F5: 44746.0 |
| [20261108T010055544009Z-4c0bf6e76e2b](../runs/20261108T010055544009Z-4c0bf6e76e2b/outcome.json) | r3-20261108-005800z-r2regime-transfer-C001 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 194266 | 9591 | 360.47 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38853.1 | 5180.42 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26332.53; F2: 33875.0; F3: 66271.0; F4: 25970.0; F5: 41817.0 |
| [20261108T010055546177Z-700a760cbf5e](../runs/20261108T010055546177Z-700a760cbf5e/outcome.json) | r3-20261108-005800z-r2regime-transfer-C003 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 194340 | 9421 | 410.47 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38867.9 | 5182.39 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27601.53; F2: 34859.0; F3: 65071.0; F4: 26417.0; F5: 40391.0 |
| [20261108T010247998253Z-36d494c4b062](../runs/20261108T010247998253Z-36d494c4b062/outcome.json) | r3-20261108-005800z-r2regime-transfer-C004 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 208133 | 9800 | 400 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41626.6 | 5550.22 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25967.0; F2: 41020.0; F3: 66873.0; F4: 29227.0; F5: 45046.0 |
| [20261108T010409476628Z-7e63ab1671eb](../runs/20261108T010409476628Z-7e63ab1671eb/outcome.json) | r3-20261108-005800z-r2regime-transfer-C005 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 215315 | 9624 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43063 | 5741.74 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26400.0; F2: 41075.0; F3: 71505.0; F4: 29836.0; F5: 46499.0 |
| [20261108T011356276907Z-7a706947599c](../runs/20261108T011356276907Z-7a706947599c/outcome.json) | r3-20261108-005800z-r2regime-transfer-C003-viewer-audit | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T011526221891Z-25726a202727](../runs/20261108T011526221891Z-25726a202727/outcome.json) | r3-20261108-005800z-r2regime-transfer-C001-viewer-audit | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 206293 | 9800 | 400 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41258.6 | 5501.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27186.0; F2: 41313.0; F3: 65228.0; F4: 27595.0; F5: 44971.0 |
| [20261108T012151773227Z-f1053e496927](../runs/20261108T012151773227Z-f1053e496927/outcome.json) | r3-20261108-005800z-r2regime-transfer-C006 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 221018 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44203.5 | 5893.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27643.53; F2: 44552.0; F3: 74093.0; F4: 28172.03; F5: 46557.0 |
| [20261108T012154912631Z-9f29bc71cb7b](../runs/20261108T012154912631Z-9f29bc71cb7b/outcome.json) | r3-20261108-005800z-r2regime-transfer-C007 | Dominik Huml · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 219582 | 9654 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43916.4 | 5855.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28205.0; F2: 43079.0; F3: 72361.0; F4: 27994.0; F5: 47943.0 |
| [20261108T020825448733Z-1c651cc70d69](../runs/20261108T020825448733Z-1c651cc70d69/outcome.json) | r3-20261108-005800z-r2regime-transfer-C008 | Padias · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 230187 | 3377 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 46037.3 | 6138.31 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27713.53; F2: 44522.0; F3: 83243.0; F4: 28151.03; F5: 46557.0 |
| [20261108T023241069590Z-5ee592ae5edc](../runs/20261108T023241069590Z-5ee592ae5edc/outcome.json) | r3-20261108-005800z-r2regime-transfer-X01 | Padias · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 220996 | 9212 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44199.1 | 5893.22 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27601.53; F2: 44383.0; F3: 74177.0; F4: 28856.03; F5: 45978.0 |
| [20261108T042003387518Z-f5d980ea2bee](../runs/20261108T042003387518Z-f5d980ea2bee/outcome.json) | r3-20261108-005800z-r2regime-transfer-C009 | Padias · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 223048 | 9624 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44609.6 | 5947.95 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28642.0; F2: 44232.0; F3: 72438.0; F4: 30648.0; F5: 47088.0 |
| [20261108T042048981207Z-03c29c6a7a0f](../runs/20261108T042048981207Z-03c29c6a7a0f/outcome.json) | r3-20261108-005800z-r2regime-transfer-C010 | Padias · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 223124 | 9624 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 44624.8 | 5949.98 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28372.0; F2: 44488.0; F3: 72822.0; F4: 30648.0; F5: 46794.0 |
| [20261108T042138327794Z-b42e65aa66bb](../runs/20261108T042138327794Z-b42e65aa66bb/outcome.json) | r3-20261108-005800z-r2regime-transfer-C011 | Padias · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 219135 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43827 | 5843.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 28000.0; F2: 42151.0; F3: 71988.0; F4: 29601.0; F5: 47395.0 |
| [20261108T042510988600Z-d97814de6898](../runs/20261108T042510988600Z-d97814de6898/outcome.json) | r3-20261108-005800z-r2regime-transfer-C012 | Padias · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 230409 | 3377 | 665.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 46081.7 | 6144.23 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27713.53; F2: 44544.0; F3: 83243.0; F4: 28351.03; F5: 46557.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: Dominik Huml / claude-opus-5-5 / high.

## Hypothesis

Pokud nahradím joint6 souborem r2-regime (strategies/hybrid_mm_r2_regime.py), zlepší se R3 train WF PnL proti joint6.

Mechanism: r2-regime má oddělený volatilní stav s takes bez post-change wait; na R3 je ~75 % edge ve volatilním režimu.

Baseline: [request](../runs/20261108T004901115046Z-62e7e4d6021b/request.json), [outcome](../runs/20261108T004901115046Z-62e7e4d6021b/outcome.json). Frozen strategy SHA-256: `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': 3, 'max_penalty': None, 'max_drawdown': None}; unset risk budgets use baseline values; unset min_wins means ceil(0.6 * folds). No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: baseline.py zůstává bajtově joint6 (1d9c33c2) a musí reprodukovat 165590.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Not run. Decision: pending. Draft is not registered. The copied source has no new behavior until edited.

Register this report on main before measurement; develop on `experiments/r3-20261108-005800z-r2regime-transfer`. Publish hypothesis and both candidate drafts after implementing; preserve all attempts. Keep baseline.py unchanged. If evaluator identity changed, run this matched baseline and use its new run ID in focus; never relax comparison checks to reuse an incompatible score.

```bash
python experiment.py run --config experiments/configs/r3-20261108-005800z-r2regime-transfer-baseline.json --fit fixed --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us 0
python experiment.py run --config experiments/configs/r3-20261108-005800z-r2regime-transfer-C001.json --fit fixed --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us 0
python experiment.py focus --baseline 20261108T004901115046Z-62e7e4d6021b --min-gain-pct 2.0 --min-gain 0.0 --min-wins 3
```

## Výsledky sprintu (2026-11-08, Dominik Huml · claude-opus-5-5 high lead, gpt-6.1-sol high workers)

R3 train, 5 expanding foldů, fit fixed. Kompletní tabulky všech pokusů včetně neúspěchů: [sprint/README.md](../../sprint/README.md).

| Kandidát | Mechanismus | WF Σ | Verdikt |
|---|---|---:|---|
| baseline (joint6, run 62e7e4d6021b) | Matyasův R2 regime-IFJ | 165 590 | reference |
| C001 r2-regime | volatilní stav s takes | 206 293 | +24.6 %, 5/5 foldů |
| **C003** insert-price FV (w 0.5, filtr) | FV z cen nových orderů ve volatilních takes + pasivní skew/pull | **217 012** | **incumbent**, +5.2 % vs C001, 4/5 |
| C002 FV bez filtru | — | 215 759 | plato potvrzuje C003 |
| C004 pasivní guard | touch-only + předzvěst skoku | 208 133 | NE (+0.9 %) |
| C005 C003 + guard | — | 215 315 | NE, nesčítá se |
| HB25 refit per fold | — | 194 266 / 194 340 | NE |

Uzavřeno bez zisku: follow trigger (−10k…−40k), rekalibrace režimu, rozšíření FV. C003 je v `strategies/hybrid_mm_r3_regime_fv.py` a `strategies/active.json`.

## Celopáskové přehrání C006 a C007 (2026-11-08)

Padi142 / `gpt-6.1-sol` / `high`. Uživatel výslovně zadal „spust celopasku pro tyhle a pushni do mainu“ se screenshotem C006 (WF 221018) a C007 (WF 219582). Před měřením: přesně dva souvislé replaye zmrazených kandidátů, bez změny parametrů, refitu nebo dalšího výběru. Jde o doplnění výsledků již registrovaného experimentu, bez změny strategie, proto evidence vzniká přímo na `main`.

Zdrojové běhy: C006 [`20261108T012151773227Z-f1053e496927`](../runs/20261108T012151773227Z-f1053e496927/request.json), SHA-256 `daf1eb821594fc10f7b3f60cc5ff218de4be8df4359ae8acfec5ca8995e4ec55`; C007 [`20261108T012154912631Z-9f29bc71cb7b`](../runs/20261108T012154912631Z-9f29bc71cb7b/request.json), SHA-256 `73625a7e45f145a89b716140067d97ed8955a5c01bad94353e65260a5865c066`. Použije se zachycený zdroj každého běhu, původní parametry `{}`, seed 0 a uložené koeficienty od začátku pásky; první trénovací prefix proto zahrnuje fit data a není OOS.

Data: celý Round 3, SHA-256 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`, 2412805 eventů, `[1095,5999994334)` µs. Jeden nový účet a studený stav strategie od prvního eventu, bez resetů a bez ořezu, s EOF drain. Native engine, public depth 20, latency 5 ms, limity 100/1000, penalty 10000/s. Validation a test byly již dříve otevřené; tento replay je opět používá a není potvrzením na nedotčeném holdoutu. WF výsledky se nemění a s celopáskovými výsledky se nesčítají.

Dokončeno bez chyby (exit 0), oba replaye dohromady 673.84 s. [Příkaz, prostředí a protokol](full-tape/c006-c007-provenance.json), [verze závislostí a kontroly](full-tape/c006-c007-environment.json), [stdout](full-tape/c006-c007-stdout.log), [dashboardové vazby](whole-dataset-results.json).

| Kandidát / důkaz | Celá páska PnL | Penalty | Fills (order IDs) | Objem | Konečná pozice |
| --- | ---: | ---: | ---: | ---: | ---: |
| [C006](full-tape/r3-20261108-005800z-r2regime-transfer-C006.json) | 565994.56 | 865.44 | 8020 | 982702 | 100 |
| [C007](full-tape/r3-20261108-005800z-r2regime-transfer-C007.json) | 547208.76 | 939.24 | 8034 | 985948 | 100 |

Rozhodnutí: uložit požadovanou deskriptivní evidenci; žádná změna strategie ani nová propagace. Obě konfigurace mají kladné full-tape PnL, ale jde o prozkoumanou veřejnou pásku včetně fit dat. Dashboard obě hodnoty přiřazuje k původním běhům podle datasetu, zdrojového hashe, parametrů a seedu; WF PnL zůstává samostatné.

| UTC / pokus | Člen / model / effort | Akce | Výsledek |
| --- | --- | --- | --- |
| 2026-11-08 / celá páska C006 a C007 | Padi142 / gpt-6.1-sol / high | Dva výslovně povolené souvislé native replaye | C006 565994.56; C007 547208.76 |

## Viewer checklist audit (2026-11-08)

[Diagnostic report](../../research/r3_viewer_checklist_20261108/README.md): two native
observer replays reproduce all ten original C001/C003 fold PnL curve hashes. C003 improves
aggregate maker/taker one-second markouts, but spends 74.4% of observed time at |inventory|
≥100, shares both losing minute blocks with C001, and gets 62.3% of its incremental PnL
from F3. Cancellation-race causality remains unknown. No policy change, tuning,
validation/test access or promotion. LufyCZ / gpt-6.1-sol / high.


### Celá páska Round 3 (výslovně povolená uživatelem, 2026-11-08)

Na pokyn uživatele („run cela paska for all of these“) byly kandidáty tohoto experimentu (C001–C005) souvisle přehrány přes celou pásku Round 3 (jeden účet, 2 412 805 eventů, nativní simulátor, `exchange-simulator` execution config) pomocí [tools/replay_full_tape.py](../../tools/replay_full_tape.py) nad zachyceným zdrojem každého běhu (hash ověřen). Validation i test jsou tím prozkoumané, nejsou už nedotčeným holdoutem a výsledek nelze použít jako výběr na nedotčených datech. Padias / claude-sonnet-5-5 / high. Důkazy: [full-tape/](full-tape/), [whole-dataset-results.json](whole-dataset-results.json). Součet foldů a souvislý replay jsou různé účty.

| Kandidát | Celá páska PnL |
| --- | ---: |
| r3-20261108-005800z-r2regime-transfer-C005 | 555821.76 |
| r3-20261108-005800z-r2regime-transfer-C004 | 529674.76 |
| r3-20261108-005800z-r2regime-transfer-C003 | 546432.76 |
| r3-20261108-005800z-r2regime-transfer-C001 | 508398.17 |
| r3-20261108-005800z-r2regime-transfer-C002 | 548361.76 |
