# r1-20261107-123100z-inventory-mm-audit — Audit týmového InventoryMarketMaker na Round 1 train

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

**Pokud InventoryMarketMaker kotuje na touch (s jednotickovým zlepšením při spreadu ≥3) s pozicí omezenou na ±100 včetně všech pending objednávek, pak na Round 1 train dosáhne kladného PnL proti no-trade bez penalizace, protože zachytí spread rychleji, než ztrácí na adverse selection a terminálním sweepu.**

Přesné původní znění a kritérium úspěchu jsou v archivu; nové výsledky je zpětně nepřepisují.

## Mechanismus

Samostatná analýza; viz původní předregistrace. Přesný původní postup, zdroj a parametry jsou v archivu a zachycených zdrojích běhů. Chybějící doložená definice zůstává `unknown`.

## Podmínky a metriky

| Pole | Pravidlo |
| --- | --- |
| Historická data | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; podrobné původní hranice a prostředí jsou v archivu. |
| Společný nový dataset a okno | Round 1 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, train `[8661,7200000000)` µs; validation/test se tímto auditem neotevírají. |
| Podmínky | Původní engine, prostředí, risk, účet a hranice se nepovažují automaticky za shodné s novou kohortou. Novou společnou konfiguraci určuje audit a konkrétní request nového běhu. |
| Metriky | Pro trading: PnL, delta vůči odpovídající kontrole, sampled drawdown, penalty, fills i objem, konečná/maximální pozice a runtime. Diagnostiky navíc nesou vlastní definici; nepoužitelné metriky jsou unknown nebo N/A. |
| Srovnatelnost | Shodný dataset, interval, engine, účet a prostředí jsou nutné; risk/quantity a diagnostické definice musí být explicitní. Train není unseen evidence. |

## Výsledky a závěr

Historické měření je doloženo v původním reportu; pro jednotné srovnání použij samostatnou novou evidenci.

Nový výsledek lze tvrdit až podle dokončeného běhu ve společné evidenci. Zachování původního reportu není potvrzením jeho závěrů. Nezměřené nebo neaplikovatelné položky se nedoplňují odhadem.

- Původní kohorta Python 3.13.9, 6×20min bloky a markout proxy 1/10 s nejsou společným protokolem 3×40min a mid markoutů 0.1/1/5 s. Cap100 a cap20 se neporovnávají jako shodný risk.

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `58dc98a80709130ee8b45aff976196550ed0395914ff20a08e6adafcc4f58692`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T123523886700Z-610148d71a1f](../runs/20261107T123523886700Z-610148d71a1f/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C002 | 362e8208 / train | Dokončeno | 87906 | 107 | 0 |
| [20261107T123523886734Z-956a4b2f4826](../runs/20261107T123523886734Z-956a4b2f4826/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C003 | 362e8208 / train | Dokončeno | 130019 | 1071 | 0 |
| [20261107T123523886770Z-481792756873](../runs/20261107T123523886770Z-481792756873/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C000 | 362e8208 / train | Dokončeno | 0 | 0 | 0 |
| [20261107T123523886847Z-e23134dc6c55](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C001 | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T130321897144Z-618a74af9460](../runs/20261107T130321897144Z-618a74af9460/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | 362e8208 / train | Dokončeno | 87906 | 107 | 0 |
| [20261107T132352431286Z-14cf355357cc](../runs/20261107T132352431286Z-14cf355357cc/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | 362e8208 / validation | Selhalo | — | — | — |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
