# r2-20261107-211500z-jump-risk — Předstih varování před skokem

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Člen: Dominik Huml; model `gpt-6.1-sol`; effort `xhigh`. Větev
`research/r2-jump-risk`, přidělený checkout; main jiného vlákna se nemění.
Parent: [information-first](../r2-20261107-193000z-information-first/README.md)
(report dostupný v sousedním research checkoutu, integrace koordinována).
Registrace 2026-11-07 před prvním měřením; předání do main koordinátorovi.

## 1. Hypotéza

H1: Před velkým krátkým pohybem existuje dostupné varování, které nynější
politika nevyužívá. H2: varování vzniká až uvnitř 5ms send/cancel latence.
H3: předstih není spolehlivý; pomůže jen mechanické omezení tail risk.
Žádná z těchto možností není předem považována za pravdivou.

Pouze R2 train `[67,3600000000)` us, SHA-256
`88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.
Validation/test se neotevírají. Data jsou dříve exponovaná vývojová evidence.
První market-only diagnostika: horizonty 5ms, 100ms, 1s. Prahy velkého pohybu
jsou p99 absolutního returnu na pravidelné 5ms mřížce počátečního prefixu
`[67,1350000041)` us, nejméně 1 tick; definice nepoužívá PnL.
Budoucí endpoint = poslední pozorování s časem <= t+h; endpointy přes hranice
prefixu/foldů se purgují. Duplicity timestampů zůstávají v callback pořadí.
První hlavní label je 100ms pohyb; 5ms a 1s jsou předem vybrané diagnostiky.
Epizody jsou sloučeny při vzdálenosti <= 1s; nejsou nezávislými replikacemi.

Omezené mechanismy: nejlepší queue/depth nerovnováha a její 100ms úbytek,
agresivní 100ms flow, minulý 100ms směrový pohyb, spread. Bez nového obecného
toxicity modelu, VOL21 sweepu nebo fixních historických R1 vah.
Jednoduché alarmy: prefixem určené horní 5% kvantily směrových score;
budoucí foldy neslouží pro výběr prahů. Vykázat time duty, event precision,
coverage epizod a včasnost 5ms před prvním diskrétním pohybem, nikoli až
před koncem forward labelu. Zvlášť odlišit již proběhlou část skoku.

Ekonomika až po diagnostice: nejvýše dva kandidáti + matched baseline,
HTTP runner, 5 expanding foldů init .375, kauzální `hb25-ols-v1` refit každého
prefixu; účty resetovány. Standard 5ms / 20 ticks / ±100 / 1000 / 10000 za s.
Baseline TSL0 refit (31497.52 podle parent evidence), znovu na stejném plánu.
Kritérium: kandidát zlepší součet i >=4/5 párových foldů proti baseline a
jednoduché statické nebo participation-matched kontrole. Výsledek z omezení
objemu sám nedokazuje predikci. Bez včasného signálu jen mechanická ochrana.

## 2. Mechanismus a ověření

Navržený, zatím neověřený. Čistá market-only simulace bez našich objednávek,
20tick public snapshot; prázdné strany/invalid mid a tail censor explicitní.
Čas t = callback po tržním eventu. Cancel účinkuje nejdříve v t+5000us.
Existující fill logy jsou ovlivněné strategií: markout proti čistému midu je
diagnostika, není realizovaný PnL ani přesný kontrafaktuál exekuce.

Feature-verification: pravidlo kauzality a duplicate timestamps / riziko úniku
budoucnosti / malé syntetické hraniční příklady + audit reálné časové osy;
u gate skutečná HTTP ekonomika a kontrola stejného causalfit contractu.

## 3. Skutečné výsledky

Not run. Rozhodnutí `pending`. Výsledky do centrální evidence `experiments/runs/`;
velké cache v ignorovaných `logs/r2_jump_risk/`.

| UTC / pokus | Člen / model / effort | Výsledek |
| --- | --- | --- |
| registrace před měřením | Dominik Huml / gpt-6.1-sol / xhigh | not run |
