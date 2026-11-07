# r0-20261107-115622z-cost-gated-ioc — Cost-gated IOC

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
| ID / kolo / autor | r0-20261107-115622z-cost-gated-ioc / playground / Codex |
| Vetva | `experiments/r0-20261107-115622z-cost-gated-ioc` |

| Vytvořeno | 2026-11-07 11:56:22 UTC |
| Parent | Nová implementace; technické kontrakty [02](../r0-20261107-114016z-order-lifecycle/README.md), [01](../r0-20261107-114016z-validation-harness/README.md); QI 04 a maker 03 dosud nezměřeny |
| Baseline | No-trade; sekundárně vlastní fixní passive QI comparator (pokud train dovolí ekonomický test) |
| Kód | [strategy.py](strategy.py), [zmrazená mapa + gate](runs/train-calibration-01/frozen_strategy.py), bez promotion |

## 1. Hypotéza

Pevný QI signál v silných bucketech predikuje executable pohyb po 5 ms latenci dostatečný k zaplacení vstupu a exitu; jednolotový IOC tak vydělá proti no-trade. QI je NEOVĚŘENÝ signál; zde provedeme vlastní timing/cost diagnostiku místo předpokládání výsledků 04/05.

Předem: q=1, H=90 (provozní max jeden lot inventory), jediný pending IOC, cooldown 10 ms, horizon h=250 ms od skutečného entry fillu. Exit: první public callback v/po fill+h, IOC na známém market best, bez tolerance, znovu při příštím callbacku po nefillu; žádný EOF timer. Nový vstup jen flat. Prázdná strana abstain. Entry limit decision market best, žádné zaručené plnění.

Train-only mapa: QI=(B-A)/(B+A) z agregovaného market-only L1. Orientované score s*QI v pěti pevných bucketech [-1,-0.6,-0.2,0.2,0.6,1]. Mapujeme signed mid(t+5ms+250ms)-mid(t+5ms) v tickách, odděleně také signed executable exit minus decision entry. Latency a exit oceňujeme konzervativně: pohyb do aktivace + half-spread vstupu/exitu + depth pro q=1, bez dvojího odečtení. Časová diagnostika používá poslední public stav v/před targetem, explicitní stáří a purge t+260ms na konci train. Sampling první callback po 10ms od předchozího sample, bez vážení event frequency. Min 100 train labels/bucket, buffer 0.25 tick; žádný grid. Mapa očekávaného mid pohybu, nákladů a přímých executable returns bude uložena.

Falsifikace: pokud žádný silný bucket (score>=0.6) nemá mean executable return>0.25 tick, nevstupovat do rozsáhlého validation/sweepu; archivovat train falsifikaci a ponechat technicky otestovaný IOC. Jinak jeden zmrazený threshold 0.25 tick, bez selection na validation. Kritérium promotion: přesný ledger, nulová penalty, kladné net PnL i delta v OBOU pozdějších blocích a součtu. Sekundární passive comparator má odlišnou exit/risk politiku, jeho rozdíl není samotná alpha.

Dáta: [split-plan.json](split-plan.json) převzatý před měřením z 03, shodný SHA-256/40–60–80 % hranice, 5s warmup. Bundled sample má nejasný původ a předchozí agregátní přístup, pouze development. Final 80–100 % zůstává rezervován a nebude spuštěn. Prefix replay od začátku, zero ledger před aktivací; score zahrnuje standard EOF drain, není continuous-live PnL. Žádný fit na validation. Není-li důkaz dostačující, archive bez promotion.

## 2. Co funguje a jak

Navržený, zatím neověřený: samostatná IOC strategie s private per-match ledgerem, rezervací sendů, uvolněním po FILLED/CANCELED/REJECTED, empirical tick mapping a pevným časovým exitem. Runtime bounded, bez pasivního overlaye. Ve strategii pouze povolené veřejné importy; offline fitting/diagnostika jsou zvláštní soubory.

Zdroje: plán 08; CORE_KNOWLEDGE.md §5–7/12; deep ranking #3, Risk reduction and IOC use, matice I; Gemini CG-IOC §3.5. Originály nezměněny; hashe budou v evidence. Technické testy používají skutečný engine: partial/canceled residual, unfilled/rejected, drift, self-trade skipping, sparse callbacks a EOF. Diagnostika odděluje signal hit rate od order fill probability a executable markout od midpoint labelu.

## 3. Výsledky po spuštění

**Train falsifikace i kontrolní CLI replay dokončeny; rozhodnutí archive.** Žádné validation ani reserved final trading výsledky nebyly otevřeny.

### Implementace a vzorec gate

[Samostatná strategie](strategy.py) má jedinou no-argument BaseStrategy subclass, IOC only, q=1, žádný maker overlay. `orders` drží nejvýše jeden pending IOC, rezervuje quantity okamžitě a uvolňuje až po terminal private eventu. Partial IOC fill a canceled residual nezablokují další obchod. Inventory/cash mění jen per-match privátní eventy. Cooldown 10ms nenahrazuje potvrzení.

Model sdružuje obě orientované strany do stejných pěti QI bucketů; runtime bere pouze score=abs(QI)>=0.6 a směr QI. Každá cell obsahuje (A,C,S,N): train průměr post-latency mid pohybu A, paired cost C, spread S a počet entry-fillable labels N. `edge_ticks = A - C - (current_spread - S)` a entry vyžaduje edge>0.25, N>=100 a train pass. QI itself není počet ticků. Žádný fitted parametr se nemění po train.

Pro směr s, decision entry limit P(t), nominální fill t+5ms a exit callback T>=t+255ms je přímý label `D=s*(market_exit(T+5ms)-P(t))`. `A=s*(mid(t+255ms)-mid(t+5ms))`, `C=mean(A-D)`. C zahrnuje obě strany spreadu a latency/reference drift jednou; další half-spread či exit cost neodečítáme. Dodatečných 0.25 ticku je bezpečnostní buffer. Jeden lot nemá slippage přes více cenových levelů, protože pozitivní integer top quantity vždy stačí na q=1; tuto mapu nelze použít pro větší speculative size bez nové depth kalibrace.

Mid targets používají poslední public stav v/před targetem, actions book stav před řádky přesně v activation timestampu. Activation a exit fillability se měří odděleně. Direct label používá horší/stejný decision entry limit i při příznivější reálné activation ceně (konzervativní). Exit label je první způsobilá market liquidation; limit může v realitě nefillnout a retry nastane později. Nejde o úplnou simulaci strategie ani slib plnění; takové tvrzení vyžaduje skutečné PnL. Counterfactual book je no-trade a ignoruje dopad našeho předchozího lotu. Vzhledem k zápornému výsledku se tato aproximace nepoužívá k promotion.

Exit v runtime: první dostupný callback >= skutečný first fill+250ms; opposite IOC na aktuálně známém market best bez adverse tolerance. Partial/unfilled exit se opakuje až po terminal potvrzení a cooldownu na dalším callbacku. Entry jen flat, žádný opposite-signal exit ani risk-valve overlay. EOF nic nepředpovídá; standardní engine drain může zanechat otevřenou inventory, kterou engine sweep oceňuje.

### Train timing / cost evidence

[calibration.json](runs/train-calibration-01/calibration.json): 175249 prospective decisions po 5s warmupu, 4 bez validních labels; obě orientace, 10ms spacing, purge t+260ms a odmítnutí exit aktivace za train hranicí. Žádné grid hledání, fixed horizon 250ms. Celý kauzální prefix knihy je obnoven. Data jsou již dříve viděný development sample, ne private holdout.

| Orientované QI score | Entry-fillable / prospective sides | Mid alpha po latenci | Paired cost | Executable return | Entry fill probability |
| --- | ---: | ---: | ---: | ---: | ---: |
| [-1,-0.6) | 50302 / 50321 | -0.1803 | 1.3262 | -1.5065 | 0.99962 |
| [-0.6,-0.2) | 71566 / 71587 | -0.0807 | 1.6545 | -1.7352 | 0.99971 |
| [-0.2,0.2) | 106553 / 106589 | 0.0001 | 1.7743 | -1.7741 | 0.99966 |
| [0.2,0.6) | 71509 / 71603 | 0.0811 | 1.6458 | -1.5647 | 0.99869 |
| [0.6,1] | 49897 / 50390 | 0.1830 | 1.3115 | -1.1286 | 0.99022 |

Všechny cenové sloupce jsou ticks/lot. Nejsilnější bucket nedosahuje predeclared direct return>0.25 tick; `pass_train_gate=false`. Proto [frozen_strategy.py](runs/train-calibration-01/frozen_strategy.py) obsahuje fitted mapu, ale `enabled=False`. Žádný bucket nemá kladný return; positive-return hit rate je 0, což není totéž jako ~99% fillability. Strong first-exit fillability je 99.87%; mean staleness mid pozorování v latency targetu 2.368ms a horizon targetu 3.109ms. Fitted mean mid MAE 0.2513 je dokonce horší než zero predictor MAE 0.1989; to je in-sample diagnostika, nikoli validační test.

### Technická evidence

[12/12 kontraktů prošlo](runs/contracts-01/stderr.txt), [příkaz](runs/contracts-01/command.txt), [hash/provenance](runs/contracts-01/provenance.md). Skutečný engine ověřuje unfilled a rejected nové IOC, partial fill + canceled residual + následný order, drift v 5ms, vlastní opposite LIMIT skipping, EOF fill bez dalšího public callbacku, exit v prvním způsobilém callbacku, failed exit retry, sell ledger, limit reservations a empty/default abstain. Calibration testy ověřují purge, exact-time pre-row activation versus mid labels, tick units a jediné započtení cost. Po každém public/private callbacku kontrolují engine ledger parity a worst-case H, nikoli pouze konečný stav.

[measure.py](measure.py) používá ověřený prefix CLI harness 01, ukládá skutečně spuštěné snapshoty a originální result/metadata/curve. [diagnostics.py](diagnostics.py) při druhém replayi vyžaduje shodu všech CLI result fields a ledger/risk invarianty, ukládá requests, fill quantity, adverse entry drift, waiting, turnover, round trips a sampled executable markouts včetně missing/EOF. Metriky hit rate a fill probability mají různé denominátory. Taker quantity čte z privátních matchů včetně EOF; tento experiment posílá pouze IOC, maker qty je 0.

Synthetic round trip: buy 1@102 v 6000us; první exit callback 300000us, sell 1@100 až EOF drain v 305000us; cash=-2, inventory=0, penalty=0, taker quantity=2. Entry drift=0, entry fill probability=1, realized round-trip hit rate=0, sampled executable markout=-2 při public timestampu 300000us. Exit markout za EOF je missing. Tyto fixtures kontrolují integraci, ne ekonomický edge.

### Reprodukce a důkazy

Neměnné runs obsahují snapshoty, source/data/lock/engine hashe, nastavení 5ms/20ticks/100/1000/10000, code commit, stdout/stderr/exit/runtime a u CLI originální result/metadata/curve. Žádné submission ani push. Private repo/antoninkriz Read zatím neověřeno.

### Průběžné pokusy

| UTC / pokus | Výsledek |
| --- | --- |
| 2026-11-07 11:56:22 / registrace | not run |


### Skutečné CLI výsledky a rozhodnutí

| Okno / role / run | PnL | Δ vs matched no-trade | Penalty | Fills / volume | Inventory / abs q95 | Runtime s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Synthetic [baseline](runs/20261107T121113-a2d7c26fb0/result.json) | 0 | — | 0 | 0 / 0 | 0 / 0 | 0.470 |
| Synthetic [IOC control](runs/20261107T121114-d623e21855/result.json) | -2 | -2 | 0 | 2 / 2 | 0 / 1 | 0.346 |
| Train [no-trade](runs/20261107T121149-2ecf5cf9df/result.json) | 0 | — | 0 | 0 / 0 | 0 / 0 | 28.499 |
| Train [calibrated abstain](runs/20261107T121243-f3e59a3a6e/result.json) | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 49.620 |

Runtime je lokální wall čas harnessu (hash/prefix/CLI), samostatná observer replay diagnostika je navíc. Žádné server benchmark tvrzení. Calibration observer trval 34.339s. Synthetic zdroj úmyslně obsahuje příliš optimistickou známou mapu pro ruční lifecycle/CLI kontrolu; není fitted candidate. Train candidate používá skutečnou mapu a `enabled=False`. Jeho PnL=0 je ověření abstention, žádný obchodní edge. Všechny čtyři CLI běhy mají nezávisle ověřenou přesnou shodu VŠECH result fields a privátního ledgeru.

**Rozhodnutí: archive, bez promotion.** Strong-bucket executable return -1.1286 ticku selhal už v train testu proti předem požadovaným +0.25 ticku. Nepouštíme speculative IOC validation ani grid. Pozitivní delta ve dvou pozdějších blocích nebyla dosažena ani měřena; žádné robustní/private profitability tvrzení. Secondary passive comparison je **not run** podle predeclared early-stop; nemáme měřený maker 03 a tento neúspěšný signál ho neopravňuje přeskočit. Pokud nové údaje prokážou cost-paying signal, nový experiment musí před validation doplnit zmrazený passive comparator se stejným signálem a explicitní odlišnou risk/exit politikou. CLI helper má primární candidate/no-trade rozhraní, ne implementovaný sekundární passive comparator. Risk ventil 07 je odlišný mechanismus a tento výsledek ho nepotvrzuje ani nevyvrací.

Pro integraci 12: [handoff.json](handoff.json), raw samostatný [strategy.py](strategy.py), [fitted numeric mapping](runs/train-calibration-01/calibration.json), [frozen standalone artifact](runs/train-calibration-01/frozen_strategy.py), flags a exit výše. Zachovat ledger, abstention gate a diagnostiku; nezapínat spekulativní IOC na základě tohoto testu. Větší quantity vyžaduje nový depth-cost fit. Žádný soubor není povýšen do strategies/.

### Reprodukce

Po merge z hlavního checkoutu:

```bash
cd /home/metju/qminers-templated
exp=experiments/r0-20261107-115622z-cost-gated-ioc
PYTHONPATH=. .venv/bin/python "$exp/test_strategy.py"
PYTHONPATH=. .venv/bin/python "$exp/measure.py" smoke
# Nový neměnný run ID, starý nepřepisovat:
PYTHONPATH=. .venv/bin/python "$exp/calibrate.py" train-retest-01
PYTHONPATH=. .venv/bin/python "$exp/measure.py" train --calibration train-retest-01
```

`measure.py validation` odmítne tuto zamítnutou mapu. Reserved final není v CLI tohoto experimentu podporován. Zdrojový hash dat a chronologické hranice se ověřují proti split-plan.json; musí existovat originální lokální sample na uvedené absolutní cestě (původ/round neznámý). Lokální prostředí Python 3.13, lockfile hash a engine hash jsou v každém provenance. Původní CLI command.txt obsahují absolutní cesty do zachovaného worktree; na jiném stroji změnit kořeny a použít nové run ID.

První calibration provenance měl chybný archived path v doplňkovém `command` poli; skutečný `command.txt` je správný. Původní source/evidence zůstaly nezměněné a [reproduction note](runs/train-calibration-01/reproduction-note.md) vysvětluje cestu. Commit 1d1f4fc opravuje pouze toto pole, výpočty i strategy source jsou stejné jako při kalibraci. CLI snapshoty jsou z 1d1f4fc; prvotní calibration z 309169c. Testové zdroje jsou v contracts-01, spouštěcí příkaz používá jejich hashově ověřený původní path kvůli repository-relative harness importu.

### Průběžné pokusy a evidence

| Pokus | Skutečný výsledek |
| --- | --- |
| Registrace 27a0695 / merge 7b31877 | hypotéza, hranice a early-stop před kódem |
| Implementace 309169c | standalone IOC, tick mapping, train observer; 11 testů pass |
| train-calibration-01 | 175249 decisions; strong-bucket alpha +0.1830, direct return -1.1286; gate false |
| 1d1f4fc | CLI/observer diagnostika, exit retry test; 12 tests pass; oprava metadata command path |
| [contracts-01](runs/contracts-01/provenance.md) | 12/12 pass, engine ledger/risk parity, zero penalty |
| Synthetic CLI pair | ručně očekávaná delta -2, obě CLI/API parity prošly |
| Train CLI pair | skutečná gate abstain: PnL 0 vs 0, zero volume/penalty, obě CLI/API parity prošly |

Zdrojové deep/Gemini reporty a plán byly pouze čteny, zůstávají originální. SHA-256 jsou v [calibration provenance](runs/train-calibration-01/provenance.json). Core §5–7/12 odpovídá ověřeným engine kontraktům; nenalezen nový rozpor ani nové organizer pravidlo. Private repo/antoninkriz Read access nadále neověřeno. Žádný push, submission ani final-selection změna.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
