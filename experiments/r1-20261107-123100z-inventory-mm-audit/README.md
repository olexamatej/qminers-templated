# r1-20261107-123100z-inventory-mm-audit — Audit týmového InventoryMarketMaker na Round 1 train

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-123100z-inventory-mm-audit / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-123100z-inventory-mm-audit` |
| Stav / rozhodnutie | `planned` / `pending` |
| Vytvorené / aktualizované | 2026-11-07 12:31 UTC |
| Parent a zdroje | [`strategies/inventory_market_maker.py`](../../strategies/inventory_market_maker.py), SHA-256 `ff12c8d5…dc3507f`, commit `d8f7e02` (LufyCZ), merge `f57626b`. Bez reportu a bez měření; komentář „selected on the original training windows“ odkazuje na starou pásku `dd4e00…`, jejíž výsledky se nepřenášejí. Odpovídá kampaňovým uzlům T17/T18/T20/R27, ale nepřebírá jejich vlastnictví. |
| Baseline | T17 no-trade: kopie `strategies/template_strategy.py` (SHA-256 `f6513d77…d9d2f3`) jako kandidát C000 na identickém splitu/enginu/prostředí |
| Experimentálny / povýšený kód | `experiments/r1-20261107-123100z-inventory-mm-audit/strategy.py` na větvi / none |

## 1. Hypotéza

**Pokud InventoryMarketMaker kotuje na touch (s jednotickovým zlepšením při spreadu ≥3) s pozicí omezenou na ±100 včetně všech pending objednávek, pak na Round 1 train dosáhne kladného PnL proti no-trade bez penalizace, protože zachytí spread rychleji, než ztrácí na adverse selection a terminálním sweepu.**

- Predikční cíl: žádný model; čisté poskytování likvidity.
- Co se mění proti parent: nic v logice. Konstanty třídy se pouze zpřístupní jako argumenty konstruktoru se stejnými defaulty (C001 je chováním totožný s týmovým souborem).
- Varianty (předem pevné, žádné další ladění na tomto reportu):
  - C000 no-trade baseline.
  - C001 týmové defaulty: `lot_size=200, max_orders=3, skew=0, edge=0.5, improve=1, max_position=100`.
  - C002 kampaňový risk cap: `lot_size=20, max_position=20`, ostatní jako C001. Ukáže, zda výsledek škáluje s expozicí.
  - C003 inventory skew: `skew=0.02` (při ±100 posun fair o 2 ticky), ostatní jako C001.
- Kritérium úspěchu (C001): train PnL > 0 = Δ proti C000; `breach_penalty == 0`; runtime ≤ 900 s; kladný přírůstek PnL v ≥ 4 z 6 dvacetiminutových bloků train (rozdíl sekundové PnL řady `pnl.csv`, tj. mark-to-market sweepem). Jinak hypotéza vyvrácena. C002/C003 se reportují vedle, bez samostatného promotion nároku.
- Dáta a přístup: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), Round 1 public input od Matyase (import `68ec02f`). Pouze train `[8661, 7200000000)` µs. Před registrací jsem nečetl ceny, LOB ani výsledky strategií na Round 1.
- Protokol: jeden běh na kandidáta přes celý train (flat cold start, kniha z prefixu, EOF drain). Validation ani test se v tomto experimentu neotevírají; validační slot by vyžadoval rozhodnutí koordinátora kampaně. Blokové PnL je diagnostika uvnitř train, ne nezávislý holdout.

## 2. Čo funguje a ako to funguje

Navržený, zatím neověřený mechanismus:

- Vstupy → příkaz: nejlepší `market` bid/ask (vlastní ordery vyloučené) → fair = mid − `skew`·inventory → buy cena `min(bid+improve, floor(fair−edge), ask−1)`, sell symetricky. Při změně ceny cancel a nový LIMIT až po potvrzení cancelu.
- Risk: kapacita strany = `max_position − s·inventory − Σ remaining` všech orderů té strany včetně pending a rušených → pozice nikdy nepřekročí ±`max_position` ani při současném fillu všeho. Při `lot_size > max_position` jeden order spotřebuje celou kapacitu, takže pozice může přeskočit z +100 na −100 jediným fillem.
- Inventory z privátních fillů (`filled_quantity` je inkrementální), remaining z `remaining_quantity`.
- Omezení předem: bez alfa signálu, bez ochrany proti toxickému toku; velké ordery se mohou plnit převážně při adverse pohybech.

## 3. Výsledky po spustení

**not run**

### Záver a rozhodnutie

pending
