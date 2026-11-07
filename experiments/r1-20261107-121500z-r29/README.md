# r1-20261107-121500z-r29 — Odolnost výsledku vůči nákladům

Sjednoceno 7. 11. 2026. [Společný audit a protokol](../../research/experiment_alignment_20261107/REPORT.cs.md) · [nová společná evidence](../../research/experiment_alignment_20261107/results.json).
Původní předregistrace, závěry a měření zůstávají beze změny v [archivu](archive/20261107-before-alignment.md).

## Hypotéza

Pevný fill ledger snese dodatečný hypotetický náklad.

Přesné původní znění a kritérium úspěchu jsou v archivu; nové výsledky je zpětně nepřepisují.

## Mechanismus

Diagnostika existujícího tradingového běhu. Přesný původní postup, zdroj a parametry jsou v archivu a zachycených zdrojích běhů. Chybějící doložená definice zůstává `unknown`.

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

Nové diagnostické receipts konkrétních společných běhů: [20261107T132848833821Z-654d9030eca3/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132848833821Z-654d9030eca3/r29.json) · [20261107T132848835463Z-cc24c0b33faa/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132848835463Z-cc24c0b33faa/r29.json) · [20261107T132848896713Z-2e98185139a4/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132848896713Z-2e98185139a4/r29.json) · [20261107T132848897698Z-6a93523e1155/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132848897698Z-6a93523e1155/r29.json) · [20261107T132848879743Z-261d51694b32/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132848879743Z-261d51694b32/r29.json) · [20261107T132848878787Z-1b67b1b5244c/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132848878787Z-1b67b1b5244c/r29.json) · [20261107T132848892309Z-bdc895d4cdb7/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132848892309Z-bdc895d4cdb7/r29.json) · [20261107T132848879422Z-cbdb20ffbb1b/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132848879422Z-cbdb20ffbb1b/r29.json) · [20261107T132901701673Z-63a5e91b11d7/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132901701673Z-63a5e91b11d7/r29.json) · [20261107T132919411406Z-0d3d2b8ce6e3/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132919411406Z-0d3d2b8ce6e3/r29.json) · [20261107T132921276844Z-dd5cc10d31bd/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132921276844Z-dd5cc10d31bd/r29.json) · [20261107T132922967042Z-77c77132171d/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132922967042Z-77c77132171d/r29.json) · [20261107T132924619294Z-eeae043f0520/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132924619294Z-eeae043f0520/r29.json) · [20261107T132925000872Z-c686eaefeacb/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132925000872Z-c686eaefeacb/r29.json) · [20261107T132925763523Z-7706c086cd9e/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132925763523Z-7706c086cd9e/r29.json) · [20261107T132926978515Z-d59dc4308f35/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132926978515Z-d59dc4308f35/r29.json) · [20261107T132937288320Z-c3c5b3f016b0/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132937288320Z-c3c5b3f016b0/r29.json) · [20261107T132944192393Z-3ba9500b369c/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132944192393Z-3ba9500b369c/r29.json) · [20261107T132945745136Z-68c69d998921/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132945745136Z-68c69d998921/r29.json) · [20261107T132949294571Z-9db90c46660d/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132949294571Z-9db90c46660d/r29.json) · [20261107T132952500775Z-45ba715ee94f/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132952500775Z-45ba715ee94f/r29.json) · [20261107T132958105785Z-860ffc2d38eb/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132958105785Z-860ffc2d38eb/r29.json) · [20261107T132959004155Z-7720d45cd1b5/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T132959004155Z-7720d45cd1b5/r29.json) · [20261107T133000639356Z-9093b6b343bb/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T133000639356Z-9093b6b343bb/r29.json) · [20261107T133005855650Z-e73127a1a0c7/r29.json](../../research/experiment_alignment_20261107/trading-diagnostics/20261107T133005855650Z-e73127a1a0c7/r29.json). Nejde o další strategický replay ani nezávislý PnL.

Společné podmínky, definice metrik a omezení: [úplný audit](../../research/experiment_alignment_20261107/REPORT.cs.md). Train evidence není unseen výhoda, významnost ani nové povýšení.
<!-- alignment-evidence:end -->

## Historie a důkazy

- [Původní report včetně původních tvrzení](archive/20261107-before-alignment.md).
- SHA-256 archivovaných bajtů: `8db6f57f408b6e4ff8855c7218acd847967ca373e91c179830dbad187fb0c2bc`.
- Relativní odkazy uvnitř nezměněného archivu jsou původní a vyhodnocují se vůči původnímu adresáři experimentu, nikoli `archive/`.
- Původní run records, hypotézy, kandidáti i implementace zůstávají na původních cestách.

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-luna · xhigh. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](../../research/experiment_alignment_20261107/trading-diagnostics/index.json) |
| Vyhodnocení | [Hotovo](../../research/experiment_alignment_20261107/REPORT.cs.md) |
| Začlenění | [Začleněno](../../research/experiment_alignment_20261107/REPORT.cs.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
