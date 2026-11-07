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

<!-- alignment-evidence:begin -->
Aktuální společné vyhodnocení 7. 11. 2026; původní hypotéza a všechny historické výsledky zůstávají v nezměněném archivu.

Nově dokončeno **4** zmrazených konfigurací na společném nativním Round 1 train; všechny requesty jsou train/!final a strict compare přijal společný kontext.

| Konfigurace / původní označení | Nový run | PnL | Δ no-trade | Δ T18 | DD sampled | Penalty | Fills ID / matche / lots | PnL/lot | Koncová I | abs(I) q50 / q68 / q95 / q99.7 | Cash / terminal sweep | Cykly | Runtime s / exit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **A001** r0-tracker-smoke-C001, T17 C001, T17 C002, INVENTORY-MM-AUDIT C000 | [20261107T132848833821Z-654d9030eca3](../runs/20261107T132848833821Z-654d9030eca3/outcome.json) | 0 | 0 | -2836 | 0 | 0 | 0 / 0 / 0 | N/A | 0 | 0 / 0 / 0 / 0 | 0 / 0 | 0 | 12.710 / 0 |
| **A013** INVENTORY-MM-AUDIT C001 | [20261107T132924619294Z-eeae043f0520](../runs/20261107T132924619294Z-eeae043f0520/outcome.json) | 245851 | 245851 | 243015 | 899 | 0 | 17800 / 29853 / 1571277 | 0.156466 | 49 | 97 / 100 / 100 / 100 | -246697 / 492548 | 8133 | 21.012 / 0 |
| **A014** INVENTORY-MM-AUDIT C002, INVENTORY-MM-AUDIT C004 | [20261107T132925000872Z-c686eaefeacb](../runs/20261107T132925000872Z-c686eaefeacb/outcome.json) | 87906 | 87906 | 85070 | 107 | 0 | 23200 / 26382 / 400634 | 0.219417 | 20 | 20 / 20 / 20 / 20 | -113134 / 201040 | 10069 | 27.348 / 0 |
| **A015** INVENTORY-MM-AUDIT C003 | [20261107T132925763523Z-7706c086cd9e](../runs/20261107T132925763523Z-7706c086cd9e/outcome.json) | 130019 | 130019 | 127183 | 1071 | 0 | 11475 / 18629 / 1393512 | 0.0933031 | 2 | 63 / 100 / 100 / 100 | 109915 / 20104 | 9539 | 18.293 / 0 |

Přesné efektivní parametry a risk: [neměnný plán včetně aliasů](../../research/experiment_alignment_20261107/plan.json). Rozdílné cap/size nejsou izolovaný signál.

Společné podmínky, definice metrik a omezení: [úplný audit](../../research/experiment_alignment_20261107/REPORT.cs.md). Train evidence není unseen výhoda, významnost ani nové povýšení.
<!-- alignment-evidence:end -->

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
| [20261107T132546744911Z-d11c187f0077](../runs/20261107T132546744911Z-d11c187f0077/outcome.json) | r1-20261107-123100z-inventory-mm-audit-C004 | 362e8208 / validation | Dokončeno | 30448 | 109 | 0 |
| [20261107T132924619294Z-eeae043f0520](../runs/20261107T132924619294Z-eeae043f0520/outcome.json) | r1-20261107-132300z-alignment-A013 | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T132925000872Z-c686eaefeacb](../runs/20261107T132925000872Z-c686eaefeacb/outcome.json) | r1-20261107-132300z-alignment-A014 | 362e8208 / train | Dokončeno | 87906 | 107 | 0 |
| [20261107T132925763523Z-7706c086cd9e](../runs/20261107T132925763523Z-7706c086cd9e/outcome.json) | r1-20261107-132300z-alignment-A015 | 362e8208 / train | Dokončeno | 130019 | 1071 | 0 |
| [20261107T134822974024Z-9b7de37ec905](../runs/20261107T134822974024Z-9b7de37ec905/outcome.json) | r1-20261107-132300z-alignment-A013 | 362e8208 / validation | Dokončeno | 88384 | 697 | 0 |
| [20261107T134823644914Z-00324a7d0924](../runs/20261107T134823644914Z-00324a7d0924/outcome.json) | r1-20261107-132300z-alignment-A014 | 362e8208 / validation | Dokončeno | 30448 | 109 | 0 |
| [20261107T134824883145Z-bda5760dfad6](../runs/20261107T134824883145Z-bda5760dfad6/outcome.json) | r1-20261107-132300z-alignment-A015 | 362e8208 / validation | Dokončeno | 47580 | 637 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
