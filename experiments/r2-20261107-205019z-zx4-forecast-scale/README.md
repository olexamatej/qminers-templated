# Zx4 — forecast škála a expert gate, bez zmeny politiky

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

Navrhnuté: evaluator-side `--observe-forecast`, iba originálne `_features` a `_take` callbacks. Najviac 1 vzorka za 50ms na validnom market-only touch. Merané originálne base/U/blend/R výstupy, HB25 flow vs bounded-nonflow vs unbounded-nonflow príspevky, gate switches, losses, takes/h podľa skutočného score času; per fold a absolútny 300s blok. U extra váhy majú 105 vstupov; neskracovať ich na 103.

Label mid(t+1.005s)−mid(t+0.005s), posledný platný market-only mid na endpoint vrátane všetkých same-timestamp market eventov. Mature iba keď callback čas striktne prekročí endpoint, EOF nedozreté vylúčiť/spočítať. Nejde o net fill markout. Flow príspevok nie je tvrdenie, že vstup je unbounded: pôvodné flow už často používajú tanh.

Scope: spoločný evaluátor/CLI, samostatný observer, compatibility source checks, focused tests. Stratégia ostáva byte-identická; oba nové candidate/run IDs zachytia zmenený evaluátor. Remote CLI používa existujúci experiment.py a izoláciu v Barbora2 alokácii.

## 3. Výsledky po spustení

**NEPOTVRDENÉ / not run.** Rozhodnutie pending. Runner vlastní kompaktné sidecary s run/fold/source identitou a definíciami. Ďalší krok Zx5 musí pripraviť celý skutočný 25+105 R/U fit kontrakt, nie HB25-only refit.

### Priebežné pokusy

| UTC | Člen / model / effort | Pokus | Výsledok |
| --- | --- | --- | --- |
| 2026-11-07T20:50:19.938069+00:00 | LufyCZ / gpt-6-astra / xhigh | Registrácia diagnostiky | not run |
