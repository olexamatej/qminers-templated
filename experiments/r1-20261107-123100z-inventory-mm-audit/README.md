# r1-20261107-123100z-inventory-mm-audit — Audit týmového InventoryMarketMaker na Round 1 train

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T123523886700Z-610148d71a1f](../runs/20261107T123523886700Z-610148d71a1f/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C002 | — | 362e8208 / train | Dokončeno | 87906 | 107 | 0 |
| [20261107T123523886734Z-956a4b2f4826](../runs/20261107T123523886734Z-956a4b2f4826/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C003 | — | 362e8208 / train | Dokončeno | 130019 | 1071 | 0 |
| [20261107T123523886770Z-481792756873](../runs/20261107T123523886770Z-481792756873/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C000 | — | 362e8208 / train | Dokončeno | 0 | 0 | 0 |
| [20261107T123523886847Z-e23134dc6c55](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C001 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T130321897144Z-618a74af9460](../runs/20261107T130321897144Z-618a74af9460/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | — | 362e8208 / train | Dokončeno | 87906 | 107 | 0 |
| [20261107T131215916157Z-ca3f34244fe9](../runs/20261107T131215916157Z-ca3f34244fe9/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C001 | — | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 |
| [20261107T132352431286Z-14cf355357cc](../runs/20261107T132352431286Z-14cf355357cc/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | — | 362e8208 / validation | Selhalo | — | — | — |
| [20261107T132546744911Z-d11c187f0077](../runs/20261107T132546744911Z-d11c187f0077/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | — | 362e8208 / validation | Dokončeno | 30448 | 109 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-123100z-inventory-mm-audit / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-123100z-inventory-mm-audit` |
| Vytvorené / aktualizované | 2026-11-07 12:31 UTC / 2026-11-07 12:45 UTC |
| Parent a zdroje | [`strategies/inventory_market_maker.py`](../../strategies/inventory_market_maker.py), SHA-256 `ff12c8d5…dc3507f`, commit `d8f7e02` (LufyCZ), merge `f57626b`. Bez reportu a bez měření; komentář „selected on the original training windows“ odkazuje na starou pásku `dd4e00…`, jejíž výsledky se nepřenášejí. Odpovídá kampaňovým uzlům T17/T18/T20/R27, ale nepřebírá jejich vlastnictví. |
| Baseline | T17 no-trade: kopie `strategies/template_strategy.py` (SHA-256 `f6513d77…d9d2f3`) jako kandidát C000 na identickém splitu/enginu/prostředí |
| Experimentálny / povýšený kód | [strategy.py](strategy.py) / [`strategies/inventory_market_maker.py`](../../strategies/inventory_market_maker.py) (beze změny, logika totožná s C001) |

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

Ověřeno po běhu:

- Logika `strategy.py` je řádek po řádku totožná s týmovým souborem (diff po přejmenování konstant na atributy instance je prázdný); C001 tedy měří přesně `strategies/inventory_market_maker.py`.
- Risk ohraničení drží: abs q95 inventory při fillu = `max_position` (100 resp. 20), penalty 0 ve všech bězích; ledger fillů runneru sedí s cash/inventory enginu.
- Pozorování (ne vysvětlení): na tomto replayi je tok vůči nám netoxický – 1s i 10s markout vůči poslední market–market trade ceně je kladný. Páska nereaguje na naše kotace (vlastnost simulátoru), takže zlepšení touch o 1 tick při spreadu ≥3 bere prioritu před celou frontou.
- Velikost: C002 (cap 20) má lepší edge na lot (+0.21 vs +0.13 ticku), ale PnL je sublineární v capu: 20 % capu → 36 % PnL. Inventory skew (C003) PnL snížil o 47 % a zhoršil markout; posouvá kotace pryč ze zlepšujícího touch.
- Diagnostika: [diagnostics.py](diagnostics.py) → [diagnostics-train.json](diagnostics-train.json); srovnání [compare-train.md](compare-train.md).

## 3. Výsledky po spustení

Všechny běhy: dataset `362e8208…`, split train `[8661, 7200000000)` µs, 2 646 627 eventů, `actual_end_us` 7199997241, engine 5 ms / FIFO / depth 20 / ±100 / 1000 / 10 000, Python 3.13.9 (`.venv` hlavního checkoutu), worktree HEAD `f8fd13e`, čistý tracked stav. Záznamy runneru v `../runs/<run-id>/` (`request.json`, `source/`, `result.json`, `metadata.json`, `outcome.json`, `notes/`).

| Run | Kandidát | PnL | Δ vs C000 | DD sampled | Penalty | Fills (ID) / objem | Konc. inv / abs q95 | 20min bloky (6) | Markout 1 s / 10 s | Runtime |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: |
| [`…481792756873`](../runs/20261107T123523886770Z-481792756873/outcome.json) | C000 no-trade | 0 | — | 0 | 0 | 0 / 0 | 0 / 0 | — | — | 16.0 s |
| [`…e23134dc6c55`](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json) | C001 defaulty | **245 851** | +245 851 | 899 | 0 | 17 800 / 1 571 277 | 49 / 100 | 39 934 · 36 907 · 42 619 · 40 783 · 40 757 · 44 851 | +0.128 / +0.145 | 23.4 s |
| [`…610148d71a1f`](../runs/20261107T123523886700Z-610148d71a1f/outcome.json) | C002 cap 20 | 87 906 | +87 906 | 107 | 0 | 23 200 / 400 634 | 20 / 20 | 14 683 · 14 073 · 14 673 · 14 961 · 14 117 · 15 399 | +0.213 / +0.213 | 23.0 s |
| [`…956a4b2f4826`](../runs/20261107T123523886734Z-956a4b2f4826/outcome.json) | C003 skew 0.02 | 130 019 | +130 019 | 1 071 | 0 | 11 475 / 1 393 512 | 2 / 100 | 19 144 · 18 240 · 20 826 · 23 268 · 24 049 · 24 492 | +0.067 / +0.086 | 23.0 s |

Markout = proxy: znaménkový rozdíl poslední market–market trade ceny po h a ceny fillu, vážený loty. Terminální ocenění C001 zahrnuje sweep 49 lotů; `closed_position_cycles` 8 133 (nejsou nezávislé obchody). `pnl_se` ani blokové přírůstky nejsou test významnosti.

### Záver a rozhodnutie

- Podpořeno: C001 splnil všechna předem stanovená kritéria – PnL +245 851 proti no-trade, penalty 0, runtime 23 s ≪ 900 s, kladný přírůstek v 6/6 blocích (požadováno ≥4).
- Nevíme: chování na validation/test; zda by podobný edge existoval na private datech (struktura replaye bez reakce trhu je ale stejná). Defaulty byly kdysi zvoleny na staré pásce, ne na Round 1, takže tento train běh není kontaminovaný výběrem – ale je to jediná páska.
- Rozhodnutí: `promote` v rozsahu „Round 1 train, vývojová evidence“; soubor `strategies/inventory_market_maker.py` už existuje a zůstává beze změny, nyní s doloženým měřením. Doporučuji C001 jako hlavního kandidáta do validation kohorty; C002 jako konzervativní fallback. Otevření validation je rozhodnutí koordinátora kampaně (limit 12 konfigurací).
- Další pokus: C002 ukazuje vyšší edge na lot u menších orderů → otestovat rozdělení kapacity do více menších orderů / více cenových úrovní (ladder) při capu 100, a zvlášť T21 imbalance pull proti C001 jako baseline.

### Priebežné pokusy

| UTC / run / commit | Čo sme skúsili | Výsledok / chyba / poučenie |
| --- | --- | --- |
| 12:35 / 4 běhy výše / `f8fd13e` | C000–C003 na train, paralelně | Vše completed, exit 0; viz tabulka |
