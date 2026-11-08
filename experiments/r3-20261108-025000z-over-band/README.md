# r3-20261108-025000z-over-band — vědomé držení inventáře nad ±100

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
| ID / kolo | r3-20261108-025000z-over-band / Round 3 |
| Člen týmu / model / reasoning effort | Padias / `claude-opus-5-5` / high (koordinace, báze); sweep agenti viz tabulka pokusů |
| Větev | `main` (sprintový režim jako `sprint/lane*`) |
| Vytvořeno / aktualizováno | 2026-11-08 02:50 UTC |
| Parent a zdroje | C003 `strategies/hybrid_mm_r3_regime_fv.py` (SHA-256 `f8857abc…`), [handoff skoků](../../research/r3_peaks_20261108/HANDOFF.cs.md), [R3 lessons](../../sprint/R3_LESSONS.md) |
| Baseline | `base.py` se všemi novými přepínači vypnutými. Lokální souvislý replay train [0, 3600) s dává **330 084,76**, stejně jako C003. Runner WF parity viz `parity_results.jsonl` |
| Experimentální kód | [`base.py`](base.py) (C003 + přepínače nad pásmem), [`local_run.py`](local_run.py), [`runner_client.py`](runner_client.py) |

## 1. Hypotéza

**Když strategie v některých situacích krátce překročí ±100 a zaplatí plochou penalizaci 10 000/s (10 za ms), vydělá na zisku z extra lotů víc, než na penalizaci ztratí. Proto bude WF PnL vyšší než u C003.**

C003 má medián |inv| = 100. Pásmo je tedy aktivní omezení prakticky po celou dobu a každý silný signál narazí na strop. Bod zvratu: `extra_loty × edge_ticků > 10 × doba_nad_pásmem_ms`. Při minimální reakci 5 ms stojí jedna epizoda nejméně ~50.

Scénáře (přepínače v `base.py`, výchozí stav vypnuto):

| Scénář | Přepínače |
| --- | --- |
| Měkké pásmo: kotace a takes do MAX_POS > 100, držení podle forecastu | `MAX_POS`, `OVR_HOLD_US`, `OVR_HOLD_PRED`, `UNW_UNDER` |
| Silné forecast takes přes pásmo | `OVR_TAKE_EXTRA`, `OVR_TAKE_TH`, `OVR_TAKE_GATED` |
| Pasivní kapacita přes pásmo, pohlcení sweepu | `CAP_EXTRA`, `GUARD_EXTRA` |
| Následování nebo fade skoku midu | `JS_JUMP`, `JS_DIR`, `JS_QTY`, `JS_EXTRA`, `JS_SLIP`, `JS_HOLD_US` |
| Následování nebo fade agresivního objemového burstu | `JS_VOL` + totéž |
| Volatilní momentum s cílem nad 100 | `VM_MODE=1`, `VM_POS>100`, `OVR_VM` |

- Kritérium úspěchu (pevně předem): runner 5-fold expanding WF ≥ +2 % proti paritě `base.py`, lepší ≥ 3/5 foldů a lokální souvislý train replay lepší v obou polovinách ([0, 1800), [1800, 3600)). Jinak `archive`.
- Data: Round 3 train [0, 3600) s; validation a test se neotvírají. Runner navíc spouští full-tape diagnostiku, ta ale není out-of-sample a výběr podle ní nesmí rozhodovat.

## 2. Co funguje a jak

Navrženo, zatím neověřeno. `_over(now)` nahrazuje okamžitý unwind: nad `BAND` drží inventář nejdéle `OVR_HOLD_US`, dokud jej podporuje forecast, nedávná událost nebo momentum cíl, a potom pošle IOC zpět na `BAND - UNW_UNDER`. `_js` posílá IOC při skoku midu nebo objemovém burstu v jednom callbacku.

## 3. Výsledky

### Runner baseline

`base.py` parity (job `daf7a60e8d92475e9ec91062ae7a2636`): WF **194 339,53**, foldy [27 601,5; 34 859,0; 65 071,0; 26 417,0; 40 391,0], penalizace 410.

### Hranice rentability pro takes blokované pásmem ([`scripts/blocked_edge.py`](scripts/blocked_edge.py))

C003 na train zaznamená 167 138 callbacků, kdy forecast chce take. U 165 026 z nich má na dané straně už plné pásmo (room ≤ 0). Simulace: IOC na touch v t (vyplní se v t+5 ms, pokud touch nezmizí), výstup IOC na protistranu v t+10+h ms. Edge na lot (round trip včetně spreadu):

| Výběr | 5 ms | 50 ms | 100 ms | 200 ms | 500 ms | 1 s |
| --- | --- | --- | --- | --- | --- | --- |
| všechny blokované | −1,01 | −0,86 | −0,64 | −0,27 | +0,48 | +1,15 |
| \|forecast\| > 2 | −0,98 | −0,64 | −0,22 | +0,50 | +2,03 | +3,75 |
| klidný režim | −0,99 | −0,92 | −0,80 | −0,58 | −0,17 | −0,05 |

Po deduplikaci na epizody (první blokace za 200 ms, n = 3 171) je čistý výsledek `X·edge − 10·(h+5)` kladný u **0–2 % epizod** pro X ∈ {100, 200, 500} a h od 5 ms do 1 s. Průměr je vždy záporný, od −200 do −9 980. Forecast, který C003 má, dává za 200 ms edge kolem +0,5 ticku na lot. Aby se 200 ms nad pásmem vyplatilo, potřebuje 200 lotů edge ~10 ticků na lot. **Over-band řízený forecastem je aritmeticky mrtvý.** Zaplatit se může jen událost s edge řádu desítek ticků na lot, například skrytý insert před skokem (+46/lot), pokud ji jde vidět s vysokou přesností.

### Konzultace s `gpt-6-astra` (codex, effort medium)

- **Kolo 1:** Astra navrhla 7 scénářů: pokračování po viditelném hlubokém insertu (a7), sweep přes stale touch s velkou velikostí a držením ≤ 50 ms (a8), pasivní výstup nebo odklad unwindu (#3, #6) a terminální likvidaci (#7). Pasivní výstup nemá co ušetřit, protože C003 dělá jen ~4 unwindy za 15 min a za hodinu platí penalizaci 889. Terminál jsme vynechali: konec foldu strategie nezná a markout na konci sweepuje hloubku.
- **Kolo 2**, s naměřeným breakevenem: „Žádný over-band scénář s edge ≥ 10 ticků na lot do 100 ms není těmito daty podložen.“ Skutečným omezením je samotné pásmo. Hodnotu, po které over-band šel, lze hledat jen v alokaci rozsahu [−100, 100]: rezerva pro silné signály (běžný strop 60–80, odemknout při |f| ≥ 2–3), progresivní práh outward takes `a + b(|q|/100)^p`, cílový inventář podle síly forecastu a uvolnění inventáře při slábnutí nebo stárnutí signálu. Podobné páky zkoušel sprint (bet D, lane X, [inventory-release](../r3-20261108-012300z-inventory-release/README.md)) a všechny ztrácely, protože držení ±100 vydělává. Rezerva s odemčením a progresivní práh zatím nebyly přesně testované.

### Průběžné pokusy

| UTC / run / commit | Člen / model / effort | Co jsme zkusili | Výsledek |
| --- | --- | --- | --- |
| 02:50 | Padias / `claude-opus-5-5` / high | báze, parita, smoke 15 min všech mechanismů | parita 330 084,76 = C003; smoke: dlouhé držení stojí 0,1–1,5 M penalizace / 15 min |
