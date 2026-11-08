# Zx4 — forecast škála a expert gate, bez zmeny politiky

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T205442515414Z-9d2c8e1ac981](../runs/20261107T205442515414Z-9d2c8e1ac981/outcome.json) | r2-20261107-205019z-zx4-forecast-scale-Zx4-off | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T205503134877Z-17e377eed0e4](../runs/20261107T205503134877Z-17e377eed0e4/outcome.json) | r2-20261107-205019z-zx4-forecast-scale-Zx4-on | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T205956338522Z-933548c836c0](../runs/20261107T205956338522Z-933548c836c0/outcome.json) | r2-20261107-205019z-zx4-forecast-scale-Zx4-off-v2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T210028104374Z-f54fdb36e6a6](../runs/20261107T210028104374Z-f54fdb36e6a6/outcome.json) | r2-20261107-205019z-zx4-forecast-scale-Zx4-on-v2 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / round | r2-20261107-205019z-zx4-forecast-scale / 2 |
| Člen / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Vetva | `experiments/r2-20261107-205019z-zx4-forecast-scale` |
| Parent | Pôvodný HB8; [Zx3](../r2-20261107-203925z-zx3-safe-reservation/README.md) safe varianta zamietnutá |
| Baseline | HB8 e1cfb6f5…c257; nový remote off kontrolný batch na identickom evaluátore |

## 1. Hypotéza

Tvrdenie podkladu o nafúknutej škále zatiaľ nie je výsledok. Izolovaný observer meria pôvodný HB8, bez alpha/risk zásahu. Inflation podporená iba ak v aspoň 4 foldoch s >=100 matured tail vzorkami abs(pred)>=0.9 priemerná abs(pred)>1.2× priemerný signed label (alebo signed label<=0). Málo vzoriek=inconclusive; žiadny parameter sa podľa diagnostiky nemení. Zhodnosť off/on je technická brána. Budget: 2 remote päťfoldové batche, 0 sweep.

R2 train SHA 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4, expanding 5/0.375, fixed celý HB8 available 67 µs, embargo0. Score intervaly zo Zx1. Kniha z prefixu, účet/features/online gate reset. Public dáta preskúmané, T1 not evaluated; validation/test/submission sa neotvárajú.

## 2. Čo funguje a ako

Navrhnuté: evaluator-side `--observe-forecast`, iba originálne `_features` a `_take` callbacks. Najviac 1 vzorka za 50ms na validnom market-only touch. Merané originálne base/U/blend/R výstupy, HB25 flow vs bounded-nonflow vs unbounded-nonflow príspevky, gate weight updates / region transitions, losses, takes/h podľa skutočného score času; per fold a absolútny 300s blok. U extra váhy majú 105 vstupov; neskracovať ich na 103.

Label mid(t+1.005s)−mid(t+0.005s), posledný platný market-only mid na endpoint vrátane všetkých same-timestamp market eventov. Mature iba keď callback čas striktne prekročí endpoint, EOF nedozreté vylúčiť/spočítať. Nejde o net fill markout. Flow príspevok nie je tvrdenie, že vstup je unbounded: pôvodné flow už často používajú tanh.

Scope: spoločný evaluátor/CLI, samostatný observer, compatibility source checks, focused tests. Stratégia ostáva byte-identická; oba nové candidate/run IDs zachytia zmenený evaluátor. Remote CLI používa existujúci experiment.py a izoláciu v Barbora2 alokácii.

## 3. Výsledky po spustení

**Diagnostic supported; technical observer accepted; no alpha promotion.** Runner vlastní kompaktné sidecary s run/fold/source identitou a definíciami. Ďalší krok Zx5 musí pripraviť celý skutočný 25+105 R/U fit kontrakt, nie HB25-only refit.

### Priebežné pokusy

| UTC | Člen / model / effort | Pokus | Výsledok |
| --- | --- | --- | --- |
| 2026-11-07T20:50:19.938069+00:00 | LufyCZ / gpt-6-astra / xhigh | Registrácia diagnostiky | not run |

### Initial complete batch and telemetry correction (before retry)

[Initial remote attempts](remote-runs-initial.json), [compatible comparison](compare-initial.json). All five result.json and pnl.csv files are identical off/on. Tail criterion is met in 5/5 folds (matured tail samples 514/739/646/439/461). However, schema-v1 `gate_switches` counts **every continuous expert_weight change**, not discrete state transitions. Preserve those values as weight updates only; do not relabel them as discrete expert switches.

Correct observer schema to separately report weight updates and transitions among exact weight regions 0 / (0,1) / 1. Registered repair budget: one new off and one new on five-fold remote batch on identical source and plan; no strategy tuning or expanded score interval. These add two attempts to the original budget, for four batches total. Current trading parent remains original HB8. Attribution LufyCZ / gpt-6-astra / xhigh.

Repair also includes two frozen first-score-window full-log diagnostic replays (off/on), committed before execution, to verify orders/trades byte-for-byte. No additional score interval or strategy tuning.

### Corrected complete remote evidence

[All corrected runs](remote-runs-v2.json), [compatible comparison](compare-v2.json), [frozen order/trade log parity](log-parity-v2.json), [remote provenance](remote-provenance-v2.json). Four complete five-fold batches total (including the initial metric-naming repair), plus two frozen first-window diagnostic replays. All economic runs used the existing experiment.py on Barbora2 in the existing runner sandbox. No local economic replay.

| Fold | Matured tail samples | Mean abs prediction | Mean signed move | Weight updates / region transitions | Takes/h | EOF excluded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 514 | 1.6464 | -0.4407 | 894 / 10 | 232.00 | 19 |
| 2 | 739 | 1.4310 | 1.0609 | 0 / 0 | 448.00 | 19 |
| 3 | 646 | 1.5109 | 1.0728 | 0 / 0 | 200.00 | 19 |
| 4 | 439 | 1.6903 | 1.0729 | 0 / 0 | 80.00 | 19 |
| 5 | 461 | 1.7169 | 0.5445 | 0 / 0 | 56.00 | 19 |

All five result.json and pnl.csv files match off/on exactly: aggregate PnL 9324.23, penalty 437.77, worst fold -25763, max sampled fold drawdown 41813. Full first-score-window orders.csv/trades.csv hashes match too. Batch runtime off=29.0069s, on=24.1490s, relative overhead=-16.75% in one remote pair; this is noisy wall-clock evidence, not a stable callback-cost estimate.

The predeclared tail-scale criterion is supported in 5/5 folds. These are sampled signed mid moves, not net fill markouts; observations overlap and are not independent. Metrics per 300s block, component moments, losses and exact source hashes remain in runner fold sidecars. T1 not evaluated. Original frozen HB8 stays the trading parent; no strategy activation or submission. Next small step: Zx5 complete causal fit recipe for the audited 25+105 contract, followed by a separately registered Zx6 refit measurement.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:00Z | LufyCZ / gpt-6-astra / xhigh | Two corrected five-fold batches + frozen off/on log parity | Diagnostic supported; no policy change |
