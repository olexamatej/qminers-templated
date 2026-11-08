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

not run

### Průběžné pokusy

| UTC / run / commit | Člen / model / effort | Co jsme zkusili | Výsledek |
| --- | --- | --- | --- |
| 02:50 | Padias / `claude-opus-5-5` / high | báze, parita, smoke 15 min všech mechanismů | parita 330 084,76 = C003; smoke: dlouhé držení stojí 0,1–1,5 M penalizace / 15 min |
