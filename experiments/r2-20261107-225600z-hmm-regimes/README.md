# R2: Hidden Markov Model a deset ablací režimové kalibrace

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r2-20261107-225600z-hmm-regimes / 2 |
| Parent koordinátor | Dominik Huml / gpt-6.1-sol / xhigh |
| Větev | experiments/r2-20261107-225600z-hmm-regimes; tři úzké paralelní implementace |
| Registrace | 2026-11-07 22:56 UTC před fitem a měřením |
| Parent | IFJ jump-k2 + FAIR_K0.7, SHA03a46317e4158b23f84b2a0737db89d08252359d8e38191bdf4463c9ea6b0b0c |
| Baseline | Historické177456WF /481670.05full; nově přeměřit identickým runnerem |
| Specifikace | [CONTRACT.md](CONTRACT.md) |

## 1. Hypotéza

Pokud se vztah krátké predikce a budoucí ceny mění mezi latentními režimy trhu, kauzální HMM s per-state kalibrací zlepší stejného maker-takera. Deset ablací oddělí přechodovou paměť, měkkou nejistotu, intercept/gain, exekuční kanály, skupiny emisí a počet stavů. Samostatný Hidden Markov Model v předchozích výzkumech nebyl nalezen; Yx52 je neprovedená registrace, IFJ režimové thresholdy nejsou tento model.

Fit pouze původní R2 prefix do1350s, runtime dopředný filtr bez smoothingu. Five expanding train folds/.375, fixed fit dostupný před prvním scored oknem. Risk/size/latency a exekuce parenta stejné. Plný model může prohrát; reportovat všech deset variant. Úspěch komponenty>=2%,4/5párových výher a limity v kontraktu; cíl30k jen podle skutečného výsledku.

## 2. Mechanismus a ověření

Navržený nový3state diagonal-Gaussian HMM se šesti veřejnými příznaky, aktualizace50ms a stavově podmíněná affine korekce forecastu. Emise/normalizace/kalibrace se fitují jen v prefixu. Přesná data, rovnice, parametry a všech deset zásahů jsou před měřením zmrazené v kontraktu.

Feature-verification L0/L1: skutečná disabled order/fill parita, posterior a extrémní vstupy, prefix/suffix kauzalita, runtime/offline shoda, oddělení passive/take kanálu. Native engine zůstává nezměněný. Baseline+disabled+full+10ablací se měří souběžně na autorizovaném remote runneru. Žádné competition submission ani nové otevření holdoutu. Celá veřejná R2 už je exponovaná; full metrika bude výslovně unavailable, pokud nevznikne přesný skutečný replay.

## 3. Skutečné výsledky

Not run. Fit ani ekonomické výsledky nejsou při registraci dostupné. Rozhodnutí pending.

| UTC | Člen / model / effort | Pokus | Skutečný výsledek |
| --- | --- | --- | --- |
| 22:56 | Dominik Huml / gpt-6.1-sol / xhigh | Zmrazení baseline, HMM kontraktu a10ablací před paralelní implementací | not run |
