# R2: Hidden Markov Model a deset ablací režimové kalibrace

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [hmm-018e4f1c7f9e4cf080cc15d17a666ad6](../runs/hmm-018e4f1c7f9e4cf080cc15d17a666ad6/outcome.json) | r2-20261107-225600z-hmm-regimes-baseline | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 177456 | 3211 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35491.2 | 4732.16 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34091.0; F2: 53013.0; F3: 41812.0; F4: 23765.0; F5: 24775.0 |
| [hmm-0350e6cd52d24acc9cdab432e9f05a28](../runs/hmm-0350e6cd52d24acc9cdab432e9f05a28/outcome.json) | r2-20261107-225600z-hmm-regimes-a09_no_flow_depth | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 170846 | 3101 | 257.71 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34169.3 | 4555.9 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34790.29; F2: 53570.0; F3: 36274.0; F4: 21150.0; F5: 25062.0 |
| [hmm-160c40c92a03409ab1fed9a8a49e10be](../runs/hmm-160c40c92a03409ab1fed9a8a49e10be/outcome.json) | r2-20261107-225600z-hmm-regimes-a10_two_states | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 171204 | 3101 | 100 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34240.8 | 4565.44 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 35149.0; F2: 54046.0; F3: 36260.0; F4: 20603.0; F5: 25146.0 |
| [hmm-293d08cfc669404fa58c395eb4da0537](../runs/hmm-293d08cfc669404fa58c395eb4da0537/outcome.json) | r2-20261107-225600z-hmm-regimes-a02_iid | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 170738 | 3101 | 339.31 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34147.5 | 4553.01 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34841.0; F2: 54065.0; F3: 36166.0; F4: 20280.0; F5: 25385.69 |
| [hmm-2f298f9cd3af42dca49206f0ab51c0f3](../runs/hmm-2f298f9cd3af42dca49206f0ab51c0f3/outcome.json) | r2-20261107-225600z-hmm-regimes-full | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 170758 | 3101 | 339.31 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34151.5 | 4553.54 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34816.0; F2: 54475.0; F3: 36174.0; F4: 20338.0; F5: 24954.69 |
| [hmm-351191d3e35a4a8dae71bd41adf2e08d](../runs/hmm-351191d3e35a4a8dae71bd41adf2e08d/outcome.json) | r2-20261107-225600z-hmm-regimes-a04_no_intercept | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 168880 | 3101 | 389.31 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33775.9 | 4503.46 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 35018.0; F2: 53276.0; F3: 36136.0; F4: 19650.0; F5: 24799.69 |
| [hmm-3d1b31b8f2f0453291025e40557636f5](../runs/hmm-3d1b31b8f2f0453291025e40557636f5/outcome.json) | r2-20261107-225600z-hmm-regimes-a07_takes_only | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 171339 | 3101 | 389.31 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34267.7 | 4569.03 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34713.0; F2: 54226.0; F3: 36513.0; F4: 20874.0; F5: 25012.69 |
| [hmm-4026e70b9b2d4374acf5b4605fbc027f](../runs/hmm-4026e70b9b2d4374acf5b4605fbc027f/outcome.json) | r2-20261107-225600z-hmm-regimes-a08_no_price | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 172039 | 3101 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34407.8 | 4587.71 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 35164.0; F2: 53459.0; F3: 37399.0; F4: 21707.0; F5: 24310.0 |
| [hmm-4ceac2d843a54e6b9a2f55a12e57e1fd](../runs/hmm-4ceac2d843a54e6b9a2f55a12e57e1fd/outcome.json) | r2-20261107-225600z-hmm-regimes-a01_one_state | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 176718 | 3101 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35343.6 | 4712.48 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34328.0; F2: 52990.0; F3: 41370.0; F4: 23356.0; F5: 24674.0 |
| [hmm-58437190477f4a889ff3e707c92d5187](../runs/hmm-58437190477f4a889ff3e707c92d5187/outcome.json) | r2-20261107-225600z-hmm-regimes-a03_hard | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 170220 | 3101 | 442.29 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 34043.9 | 4539.19 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34672.0; F2: 53523.0; F3: 36136.02; F4: 20460.0; F5: 25428.69 |
| [hmm-afa3bcb90de94608b0ac80afe44ae516](../runs/hmm-afa3bcb90de94608b0ac80afe44ae516/outcome.json) | r2-20261107-225600z-hmm-regimes-a05_no_gain | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 176030 | 3211 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35206 | 4694.13 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34266.0; F2: 52627.0; F3: 41671.0; F4: 22920.0; F5: 24546.0 |
| [hmm-c30db118112e44d7b36daf9b0a1ce5d2](../runs/hmm-c30db118112e44d7b36daf9b0a1ce5d2/outcome.json) | r2-20261107-225600z-hmm-regimes-disabled | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 177456 | 3211 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35491.2 | 4732.16 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34091.0; F2: 53013.0; F3: 41812.0; F4: 23765.0; F5: 24775.0 |
| [hmm-d503b12d60314dc4b5aa0b1361e2e639](../runs/hmm-d503b12d60314dc4b5aa0b1361e2e639/outcome.json) | r2-20261107-225600z-hmm-regimes-a06_passive_only | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 176790 | 3211 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35358 | 4714.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34058.0; F2: 53215.0; F3: 41479.0; F4: 23523.0; F5: 24515.0 |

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

**Rozhodnutí: archive této HMM implementace. Všech13evaluací a65foldů dokončeno, žádná z10ablací baseline nepřekonala.** Původní `not run` při registraci zůstává v historickém commitu0449c50c.

Fresh baseline177456 přesně reprodukuje historickou kontrolu. Disabled má shodné všechny fold metrics i všech pět SHA-256 PnL křivek. Plný3state HMM dal170757.69, tedy **-6698.31 (-3.77%)**. Nejlepší enabled varianta je passive-only176790, tedy-666 (-0.38%). Žádný contribution gate ani cíl+30000 splněn nebyl. Incumbent se nemění; nic není promoted a žádná competition submission neproběhla.

[Úplná tabulka všech13variant](remote/results.md), [strojová evidence včetně všech65foldů](remote/results.json) a [nezávislé ověření součtů/hashů/parity](economic-verification.json). Exact source každého uploadu je v [uploads/manifest.json](uploads/manifest.json); centrální request/source/outcome/remote-response records jsou v `../runs/hmm-*` a odkazuje na ně generovaný katalog výše. Live job IDs jsou v [remote/remote-jobs.json](remote/remote-jobs.json).

### Co ablace říkají

- Paměť Markovových přechodů má zde malý ekonomický příspěvek: full170757.69 proti IID170737.69, rozdíl pouhých20. To není důkaz, že emise nebo všechny možné HMM jsou zbytečné.
- Jediný stav s globální kalibrací dosáhl176718, o5960.31 více než plný HMM, stále-738 proti původní baseline. Více stavů této kalibraci nepomohlo. Dva stavy171204 také baseline neporazily.
- Největší degradace souvisí s aplikací korekce na taker cestu. Passive-only ztrácí666, takes-only6117.31. V plném HMM vzniká většina ztráty ve F3/F4: paired deltas proti baseline jsou `[725,1462,-5638,-3427,179.69]`. Kanálové příspěvky nejsou aditivní, protože se mění účet a další filly.
- Full gainy stavů byly přibližně0.9584/1.1055/1.1055, intercepty0.0135/0.0260/0.0055. Pouhé malé přeskalování forecastu tedy stačilo změnit exekuci. Offline stavová kalibrace nezaručuje lepší PnL.
- Žádná varianta nemá naměřený full-tape výsledek. Ověřené remote API umí standardní train foldy; součet foldů za full nevydáváme. Historických481670.05 patří přesné baseline a jinému souvislému účtu, nikoli HMM.

### Fit, kauzalita a technické kontroly

HMM se fitoval pěti nezávislými procesy jen na existujícím neutrálním prefixu. Dataset/cache/source hashe i původní recorder jsou v [fit/fit-request.json](fit/fit-request.json) a frozen `fit/source/`. Celkem25459prefixových řádků,24323emisních fit observations a24310kalibračních labels. Poslední label končí1349790808us, před1350s i poslední známou změnou midu. Žádná scored-fold data nešla do fitu. Standardizace je fitnutá pouze na emisním prefixu, calibration weights používají forward filtr; runtime nepoužívá smoothing ani Viterbi.

18training/runtime testů prošlo při integraci. Runtime pracovník navíc ověřil svých10testů v Python i native enginu; collector má19HTTP/receipt testů včetně resumability, kapacity, partialfailures a nejednoznačnéhoPOST. Parent porovnal všechny skutečně fitnuté modely s runtime přes všech25459prefixových bodů: největší rozdíl posterioru2.11e-15. [integration-verification.json](integration-verification.json) zachovává všech11výsledků.

IID má zdokumentovaný rozdíl v prvním před-warmup kroku: training helper použil uniform prior, runtime occupancy prior. Od druhého kroku jsou shodné; aplikace korekce i calibration začínají až po60s, takže tento rozdíl nemění obchodní výsledky ani kalibrační labels. Ověření runtime explicitně používá jeho occupancy prior už při prvním kroku. Artifacty se kvůli této neekonomické cold-start odlišnosti nepřepisovaly.

Ekonomické receipts jsou klientské kopie vrácených serverových outcomes, nikoli původní serverové request/source bundles. Remote evaluator build hash ani raw curves API neexportuje; API vrací curve hashes a fold metriky. Environment a přesný plán tedy nemají plnou serverovou provenance. Pokus o oficiální `experiment.py compare` nad těmito klientskými records skončil `KeyError: plan_sha256`, protože serverový plan hash není dostupný. Tabulka je párové srovnání této HTTP dávky, nikoli výsledek úspěšného striktního compare; chybějící provenance jsme nevymýšleli ani nedoplňovali zpětně. Fresh control/disabled parity a shodný protocol/dataset/fold boundaries podporují vnitřní párové srovnání této dávky; nejde o nezávislou statistickou replikaci nebo soukromé competition score.

### Reprodukce

`fit_models.py --cache <neutral-prefix.npz> --out <fit-dir> --workers 5` vytvoří přesně11modelů. `build.py --models fit/models.json --out uploads --baseline baseline.py` vytvoří13samostatných souborů. `run_remote.py --sources uploads --out remote --member <member> --model <model> --effort <effort>` čte soukromouURL pouze z prostředí `RUNNER_URL`. Stejná manifest/out kombinace resumuje existující jobs; nejednoznačný upload se automaticky neopakuje. JSON a doslovné CLI v requestrecords jsou autoritou pro konkrétní běh.

Zachované alternativy jsou nové reusable mechanismy pro další explicitní hypotézu. Tato dávka nevyvrací každou jinou definici HMM, ale neopravňuje k tvrzení o zlepšení ani k nekonečnému stejnému parametrovému gridu.

| UTC | Člen / model / effort | Pokus | Skutečný výsledek |
| --- | --- | --- | --- |
| 22:56 | Dominik Huml / gpt-6.1-sol / xhigh | Zmrazení baseline, HMM kontraktu a10ablací před paralelní implementací | not run |

| 23:04 | Dominik Huml / gpt-6-astra / high | Prefix fit a11modelů; trainer42b5b3a2/8554b2e4 | 8unit tests, fit/source/cache correspondencePASS; bez ekonomiky |
| 23:04 | Dominik Huml / gpt-6-astra / high | Standalone forward runtime33f8514b a13sourcegenerator | 10testůPython/nativePASS; bez uploadu |
| 23:08 | Dominik Huml / gpt-6-astra / high | Resumable parallel collector4bea2638 | 19HTTP/receipt testsPASS; žádný skutečný upload pracovníkem |
| 23:10 | Dominik Huml / gpt-6.1-sol / xhigh | Actual-model integration,13frozen uploads,13remoteevals/65foldů | baseline=disabled177456, full170757.69,0/10ablací lepších nežbaseline; archive |
