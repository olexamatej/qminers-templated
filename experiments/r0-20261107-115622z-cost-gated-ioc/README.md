# r0-20261107-115622z-cost-gated-ioc — Cost-gated IOC

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r0-20261107-115622z-cost-gated-ioc / playground / Codex |
| Vetva | `experiments/r0-20261107-115622z-cost-gated-ioc` |
| Stav / rozhodnutí | planned / pending |
| Vytvořeno | 2026-11-07 11:56:22 UTC |
| Parent | Nová implementace; technické kontrakty [02](../r0-20261107-114016z-order-lifecycle/README.md), [01](../r0-20261107-114016z-validation-harness/README.md); QI 04 a maker 03 dosud nezměřeny |
| Baseline | No-trade; sekundárně vlastní fixní passive QI comparator (pokud train dovolí ekonomický test) |
| Kód | strategy.py (zatím neimplementován), bez promotion |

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

**not run**. Hypotéza, protokol a falsifikační pravidlo zapsány před kódem/meráním.

### Reprodukce a důkazy

Budou uloženy neměnné runs se snapshoty, source/data/lock/engine hashi, nastavením 5ms/20ticks/100/1000/10000, code commit, stdout/stderr/exit/runtime a originálními výsledky. Žádné submission ani push. Private repo/antoninkriz Read zatím neověřeno.

### Průběžné pokusy

| UTC / pokus | Výsledek |
| --- | --- |
| 2026-11-07 11:56:22 / registrace | not run |
