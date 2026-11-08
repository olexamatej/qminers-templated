# r2-20261107-211500z-jump-risk — Předstih varování před skokem

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T212037043452Z-e62cc00f32fa](../runs/20261107T212037043452Z-e62cc00f32fa/outcome.json) | r2-jump-flow-edge | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 33448.5 | 26544.2 | 1225.48 | expanding-walk-forward-v1 / fit=unknown / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); unknown | 6689.7 | 891.961 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18803.16; F2: -15115.17; F3: 2302.53; F4: 11493.0; F5: 15965.0 |
| [20261107T212059732065Z-f52cdc44ba3e](../runs/20261107T212059732065Z-f52cdc44ba3e/outcome.json) | r2-jump-same-time-null | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 26496.4 | 27218.2 | 781.64 | expanding-walk-forward-v1 / fit=unknown / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); unknown | 5299.27 | 706.57 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17771.0; F2: -15629.17; F3: 1414.53; F4: 9992.0; F5: 12948.0 |
| [20261107T212101791592Z-2e4f717128dd](../runs/20261107T212101791592Z-2e4f717128dd/outcome.json) | r2-jump-baseline | Dominik Huml · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 31497.5 | 28184.2 | 1125.48 | expanding-walk-forward-v1 / fit=unknown / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); unknown | 6299.5 | 839.934 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18230.16; F2: -16090.17; F3: 546.53; F4: 11446.0; F5: 17365.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Člen: Dominik Huml; model `gpt-6.1-sol`; effort `xhigh`. Větev
`research/r2-jump-risk`, přidělený checkout; main jiného vlákna se nemění.
Parent: [information-first](../r2-20261107-193000z-information-first/README.md)
(report dostupný v sousedním research checkoutu, integrace koordinována).
Registrace před prvním měřením: `81ae4908`; koordinátor potvrdil začlenění
do main přes `12807501` (adaptovaná dokumentace `70b7dbe9`). Přidělená větev
a dirty main zůstaly zachované. Zdroje před ekonomikou: `c5758834`.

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

### Rozhodnutí, 2026-11-07 21:27 UTC

**H1 má omezenou podporu pro pokračování již rozběhnutého pohybu. Nemáme
důkaz spolehlivé předpovědi začátku skoku. Samotná 5ms latence nevysvětluje
většinu případů, kdy zkoušený flow alarm chybí.** Jedna pasivní cenová pojistka
zlepšila součet o 1 951, ale neodstranila ztrátový fold a zvýšila pokutu.
Rozhodnutí `archive` pro promotion této verze; mechanismus i pozitivní výsledek
uchovat. Žádný nový komplexní model ani další sweep se nespouští.

| Hypotéza | Epizody a nezávislost | Včasné varování | False alarms / duty | Net trading result | Riziko / omezení | Rozhodnutí |
| --- | --- | --- | --- | --- | --- | --- |
| H1: flow před první částí ≥2t/100ms pohybu | 170 nástupů v 173 clusterech; nezávislost neověřena | 29/170 při přesném HB25 flow kontraktu, 30 v původním all-callback recorderu | duty 5.06 %; 94.05 % alarmových časových vzorků nemá následný ≥2t pohyb | gate 33448.52 vs TSL0 31497.52 | nízké pokrytí, výběr mechanismu na exponovaném train | omezená podpora, nepovýšit |
| H1: flow před velkým diskrétním eventem | 52 clusterů ze 178 eventů; stejná páska, ne nové potvrzení | 22/52; pouze 3/52 bez čisté změny midu v předchozích 100 ms před prvním alarmem | stejný flow alarm | není samostatný ekonomický test | většina varování přichází během rozběhnutého pohybu | odložit silný jump-predictor claim |
| H2: alarm přišel pozdě kvůli 5ms latenci | stejných 52 clusterů | 1 pouze v posledních 5 ms, 6 až v aktuálním eventu; 23 bez alarmu | nejde o nový alarm | zero-latency / oracle nebyl spuštěn | omezeno na testovaný signál, nepřičítá celý PnL latenci | latence je reálná, dominance nepotvrzena |
| H3: mechanická ochrana pasivní ceny | 5 expanding oken, překrývající se fit prefixy | gate nepředpokládá hindsight | jedna strana o tick zpět při burstu | +1951 vs baseline, 4/5; +6952.16 vs random-side kontrola, 5/5 | kontrola nemá doložený shodný objem ani přesné časy aktivace v rozdílném matchingu; penalta +100 | uchovat malou pojistku, bez promotion |

### Časová osa a label

Native no-order replay pouze train: 1 313 720 callbacků, 586 s neplatným/empty
book, **0 duplicitních timestampů v této pásce**. Kód je nemaže a syntetický
test pokrývá duplicity. Callback gap p50/p90/p99 = 1.794/6.375/14.036 ms.
Prahy prefixu: ≥1 tick/5ms, ≥2 ticky/100ms, ≥9 ticků/1s. Hodnocená četnost
forward labelu je 0.316/1.805/1.887 %. Není to pravděpodobnost příchodu
nezávislé epizody; překrývající se 5ms vzorky se sčítají.

Endpoint je poslední callback <= t+h, s označením invalid endpointu a purge
na hranicích foldů. Původní forward analýza nekontroluje každý vnitřní callback
na empty book; atomická analýza vyžaduje dvě sousední validní pozorování
a nepřemosťuje empty strany. První onset v původní analýze je první změna
midu po nejstarším kladném forward labelu. Doplňková atomická analýza začíná
až prvním jednoeventovým pohybem ≥2 ticky; tyto jmenovatele nejsou zaměnitelné.
Clustery spojují sousední případy vzdálené <=1s, mohou obsahovat pokračování
i změnu směru. Směr alarmu se porovnává se směrem prvního pohybu.

Původní flow recorder zahrnoval tržní trades i při invalid callbacku a měl
levý kraj 100ms okna uzavřený. Runtime HB25 invalid snapshot přeskočí a používá
`(t−100ms,t]`. Na 821 175 validních skórovaných callbackech se alarm lišil
v 875 případech (0.107 % všech callbacků). Přesná kontrola na znovupoužité
market cache mění 30 včasných warningů na 29, duty 5.15 % na 5.06 %.
Atomické počty 22/1/6/23 ani pokrytí ztrátových lotů se nemění. Původní
výsledky se nepřepisují. Viz [citlivost kontraktu](../evidence/r2-jump-risk/hb25-flow-sensitivity.json).

### Co skutečně signalizovalo a kde chybělo varování

Přesné HB25 flow dává správně směrovaný ≥2tick/100ms pohyb v 5.55 % alarmových
vzorků. Původní all-callback analýza měla 1 265 skoků ve směru a 97 proti
směru flow. To je podmíněná směrová informace, nikoli vysoká absolutní
přesnost jump labelu. Pro srovnatelné 100ms intervaly posunuté o 2/5/10s
bylo varování v 8/10/5 ze 169 kontrol oproti 29/170 onsetům. Posuny mohou
zůstat ve stejném režimu a nejsou nezávislé placebo replikace.

Queue alarm dal 29/170 včasných varování při duty 4.83 %, ale 97.08 %
alarmových vzorků nemělo velký forward pohyb. Úbytek queue 27/170, duty
5.17 %, 96.33 % bez skoku. Tato proxy porovnává touch objemy i po změně
cenové úrovně; nerozlišuje cancel vs insert a nepovažujeme ji za důkaz
skutečného vyčerpání stejné fronty. Žádný samostatný cancel-vs-insert model
nebyl vytvořen. Minulý 100ms pohyb včas varoval jen u 5/170, vždy po
dřívějším pohybu. Spread >2 u 22/170, ale posunutá bodová kontrola byla 20;
z tohoto první nástřelu nelze usuzovat na jeho přínos. Ekonomicky se testovalo
jen flow, ostatní mechanismy se neladily.

Znovupoužité **R2-refit** TSL0 logs měly 405 pasivních matchů / 35 571 lotů
s nepříznivým pohybem midu ≥2 ticky během následujících 100 ms. Flow alarm
v posledním callbacku <=fill−5ms pokrývá 2 236 lotů, **6.29 %**. Alarm někdy
v předchozích 100ms pokrývá přibližně 15–18 % těchto matchů podle foldu,
ale takový krátký alarm nemusel zůstat aktivní do fillu. Celkem 31 pasivních
matchů / 3 937 lotů mělo ≥2tick nepříznivou změnu midu v samotném fill eventu;
časný flow alarm pokryl 852 těchto lotů. Tyto dvě loss definice nejsou stejné
množiny. Stav před fill-triggering eventem pochází z předchozího callbacku,
nikoli z pozdějšího snapshotu se stejným timestampem. Neodpárované časy jsou
označené. Použití market-only flow vedle skutečného replaye je kauzální proxy;
nemodeluje přesně kontrafaktuální matching po našich cancels.

### Jediný ekonomický mechanismus

TSL0 + při `abs(flow100)>=507` ustoupí ohroženou pasivní kotací o 1 tick,
případně ji neobnoví, pokud překročí stávající MAX_DEPTH. Forecast, takes,
pozice a engine limity zůstávají v registrovaném kontraktu. Žádný ideální
hindsight withdrawal. `_features` AST je shodné se podporovaným HB25 adaptérem.
Kontrola používá **stejné pravidlo** burstu, ale stranu volí deterministický
hash 100ms bloku se seedem 73129. Behaviorální test prokazuje, že změna seedu
mění skutečně kotovanou stranu; různé seedy nebyly vydávány za měřené pokusy.

Oprava označení po prvním výsledku: název `same-time-null` znamená shodnou
aktivaci na shodném vstupním flow, nikoli doloženou shodu alarmů v rozdílných
shared-book replays. Není volume-matched: kontrola zobchodovala o 3.1 % méně
lotů než gate. Výsledek tedy nesplňuje silnější důkaz, že zisk pochází právě
z předpovědi skoku a nelze jej vysvětlit jinou účastí/stranou obchodování.

| Varianta | F1 | F2 | F3 | F4 | F5 | Net PnL | Loty | Pokuta | Největší fold DD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TSL0 baseline | 18230.16 | −16090.17 | 546.53 | 11446.00 | 17365.00 | 31497.52 | 548824 | 1125.48 | 28184.17 |
| flow edge | 18803.16 | −15115.17 | 2302.53 | 11493.00 | 15965.00 | 33448.52 | 540172 | 1225.48 | 26544.17 |
| random-side kontrola | 17771.00 | −15629.17 | 1414.53 | 9992.00 | 12948.00 | 26496.36 | 523475 | 781.64 | 27218.17 |

Gate−baseline = [+573,+975,+1756,+47,−1400]; +6.19 % v součtu, −1.58 % lotů.
Efekt není jen F2, největší kladné delta je F3. Obě párová kritéria z registrace
vyšla, ale jde o vývojový výběr na stejných train datech. Robustnost není
prokázaná a horší F5 i vyšší penalta zůstávají. Žádné srovnání s headline
K1 ani tvrzení o jeho platném matchingu zde neprovádíme.

### Dodatečný výslovný požadavek: full tape i měřený úsek

Po původním train-only cyklu uživatel výslovně požaduje také souvislý replay
**celé veřejné R2 pásky `[67,5999996014)` us**, vedle jednotlivých WF foldů
a jejich součtu. [Výjimka v evidenci](../evidence/r2-jump-risk/full-tape-authorization.json)
opravňuje tento veřejný replay a nemění expanding optimalizaci ani nedává
souhlas ke competition submission. Celá páska je exponovaná vývojová evidence,
nikoli nezávislý holdout. Starší věty o neotevírání validation/test výše popisují
původní schválený rozsah před tímto novým pokynem.

| Varianta | Souvislá celá R2 `[67,5999996014)` us | WF součet `[1350000041,3600000000)` us |
| --- | --- | ---: |
| TSL0 baseline | **unavailable** — remote API neumí souvislý/full replay | 31497.52 |
| flow edge | **unavailable** — stejný blocker | 33448.52 |
| random-side kontrola | **unavailable** — stejný blocker | 26496.36 |

**Součet pěti resetovaných foldů není full-tape PnL.** Všechny uvedené foldy
jsou samostatné replaye s novým účtem a vlastními objednávkami; jejich zisky
nejsou rozdíly PnL z jednoho souvislého replaye. Přesné `[start,end)` us:
F1 `[1350000041,1800000032)`, F2 `[1800000032,2250000024)`,
F3 `[2250000024,2700000016)`, F4 `[2700000016,3150000008)`,
F5 `[3150000008,3600000000)`. Každý používá kauzální prefix refit a tržní
historii pro rekonstrukci knihy; hodnoty každého foldu jsou v tabulce výše.

Nová kontrola runneru: `GET /health` HTTP 200, R2 hash, expanding5/.375,
16/32 aktivních slotů. Ověřený `origin/main:runner/service.py` má pouze
`POST /jobs`, `GET /jobs/<id>` a `GET /health`, přičemž worker vždy spouští
train expanding `experiment.py run`. Není doložený header ani endpoint pro
full/continuous režim. Další upload by proto pouze znovu spustil WF.
Požadavek na skutečnou podporu byl předán koordinátorovi; žádný full replay
se neobchází lokálním během nebo vložením vedlejší simulace do strategie.

Předem zvolený požadovaný full protokol: zmrazit všechny tři politiky se
stejným konečným `hb25-ols-v1` fitem pouze na R2 train `[67,3600000000)` us,
potom jeden souvislý účet přes celou pásku při standardních engine settings.
Fit část je v takovém full replayi in-sample. Je to jiná metrika než 5 refitů
a resetů, baseline dostane identický fit/replay plán. Tento full fit ani
replay zatím neproběhl; žádné historické full PnL s R1 vahami se nedosazuje.

[Strojový ekonomický přehled](../evidence/r2-jump-risk/economic-summary-v2.json)
obsahuje u každé varianty oba povinné údaje, přesné intervaly, reset/continuous
režim, dataset SHA, identitu nahraného zdroje a porovnatelnou baseline.
Klient `remote.py poll` nyní vždy vypisuje i ukládá oba bloky. Full PnL zůstává
`null` s konkrétním důvodem; 3/3 testy nového reportingu prošly.

### Evidence, skutečné meze a reprodukce

Ekonomika: pouze autorizovaný HTTP runner volající `experiment.py run`,
5 expanding foldů init .375, reset účtů, tržní prefix pro rekonstrukci knihy,
kauzální HB25 refit. Zvolený plán je [economic-plan.json](economic-plan.json).
Lokální testy ověřily podporovaný fit kontrakt; server potvrdil native backend,
stejná skórovaná okna a 5ms/20tick/±100/1000/10000 nastavení. Baseline přesně
reprodukuje parent 31497.52. **Původní serverový worker request/build a
skutečné per-fold fit.json zatím nebyly staženy.** Shoda PnL je nenahrazuje.

| Role | Remote job | Centrální run / výsledek |
| --- | --- | --- |
| baseline | `d2757e527f504c69bc0d28f8056c1505` | [20261107T212101791592Z-2e4f717128dd](../runs/20261107T212101791592Z-2e4f717128dd/outcome.json) |
| flow gate | `28d1d1eb218c407c81e8e4fa48d913a1` | [20261107T212037043452Z-e62cc00f32fa](../runs/20261107T212037043452Z-e62cc00f32fa/outcome.json) |
| kontrola | `8136da6dc29e47418b130d234dffbd6e` | [20261107T212059732065Z-f52cdc44ba3e](../runs/20261107T212059732065Z-f52cdc44ba3e/outcome.json) |

[Remote map](../evidence/r2-jump-risk/remote-map.json) uchovává job→run→upload
SHA, frozen upload, skutečná vrácená settings/fold results a výslovně chybějící
fit evidence. Raw HTTP receipts a response jsou v centrálním `experiments/evidence/`.
`experiments/runs/` obsahují označené `remote-http-client-receipt-v1`, ne
předstírané plné worker archivy. `experiment.py compare` je správně odmítl:
`Remote HTTP receipts lack original worker provenance; a verified comparison
is unavailable`. Tabulka výše je deskriptivní porovnání HTTP výsledků.

Read-only SSH stat na konkrétní job selhal: pro `login2.barbora2.it4i.cz`
není trusted ED25519 host key. Kontrola hostitele nebyla obejita. V tomto
checkoutu není funkční `barbora2` alias. [Záznam chybějícího exportu](../evidence/r2-jump-risk/worker-export-gap.json)
obsahuje konkrétní tři joby a bezpečný rozsah exportu; secret, native-cache ani
data se nestahují. Capability URL zůstala jen v souboru `/tmp` s módem 600.

Diagnostické zdroje a hashované vstupy:
[market](../evidence/r2-jump-risk/market-diagnostic/provenance.json),
[fills](../evidence/r2-jump-risk/fill-diagnostic/provenance.json),
[atomic](../evidence/r2-jump-risk/atomic-diagnostic/provenance.json).
Velká no-order cache zůstává ignorovaná v `logs/r2_jump_risk/market_train.npz`.
Převzatá toxicity cache se nezměnila. Žádný nový R1 replay, validation/test,
submission, přerušení cizího jobu nebo změna cizího campaign runtime neproběhla.

Feature verification: `python -m unittest discover -s tests -p
test_jump_risk_gate.py -v`: **6/6 PASS**. Ověřuje jednu ohroženou stranu,
podprahovou neutralitu, expiraci na přesné 100ms hranici, HB25 fit contract,
skutečný vliv placebo seedu a trailing index při duplicitách. Dále prošlo 12/12 testů katalogu; [záznam ověření](../evidence/r2-jump-risk/verification/result.json). Full native
ekonomika má 15/15 dokončených foldů podle HTTP receipts. Katalog je generovaný,
diagnostiky nejsou vydávány za benchmarkové runner batch.

| UTC / pokus | Člen / model / effort | Výsledek |
| --- | --- | --- |
| registrace před měřením | Dominik Huml / gpt-6.1-sol / xhigh | not run |
| 21:15 market-only diagnostic | Dominik Huml / gpt-6.1-sol / xhigh | prefix prahy a první včasná coverage; 0 orders / 0 PnL |
| 21:17 fill/control diagnostic | Dominik Huml / gpt-6.1-sol / xhigh | časná coverage ztrátových lotů jen 6.29 % |
| 21:20–21:21 tři HTTP joby | Dominik Huml / gpt-6.1-sol / xhigh | 15/15 foldů; gate +1951, slabý efekt, bez promotion |
| 21:22 atomic diagnostic | Dominik Huml / gpt-6.1-sol / xhigh | 22/52 včas, jen 3 bez předchozího čistého mid pohybu |
| 21:27 flow-contract sensitivity | Dominik Huml / gpt-6.1-sol / xhigh | all-callback→HB25 mění 30 na 29 onsetů, hlavní rozhodnutí stejné |
| ověření a chyby přípravy | Dominik Huml / gpt-6.1-sol / xhigh | první doctor bez cache a native nebyl ready, opraveno; chybný test import opraven; diagnostické složky přesunuty z runner namespace do evidence; verified compare a SSH export zůstávají blokované skutečnou mezerou v provenance |
