# r1-20261107-121500z-d02 — Rekonstrukce knihy a bilance objemu

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](summary.json) |
| Vyhodnocení | [Hotovo](summary.json) |
| Začlenění | [Začleněno](summary.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Rekonstrukce a nezávislá reference vysvětlují stejné matche a FIFO.

Mechanismus: Round 1 campaign D02: Kniha a objemová bilance. Mechanism and dependencies: D01. Prior sample conclusions are not transferred.

Kritérium před měřením: Nula nevysvětlených rozdílů v matchích a konzervaci; checkpointy knihy evidované. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: D02; tracking: external_analysis; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

Implemented `research/round1_execution_20261107/causal.py` at source commit `947f1faf80447fb8216b8e6a9e08a472251845bd`. Reuses only the inspected FIFO reference definitions from the earlier audit; does not execute its main or read its historical tape. The unchanged real engine market matching path receives the same source-order events. Every matching record is compared including maker/taker IDs, price, quantity, timestamp and direction. Every event checks inserted = 2×matched + cancelled remaining + IOC discarded + resting. Full FIFO books and 20-tick public books are compared at recorded checkpoints.

Verification selection: causal timing and volume/FIFO correctness / future leakage, wrong tie order or dropped lots / synthetic examples plus seeded generated histories, engine correspondence and a real artifact consumer / exact match, conservation and as-of assertions. Eight synthetic tests pass, including 6,000 generated events (seed 20261107), equal timestamps, missing sides, prefix reconstruction, depth aggregation, future suffix mutation and forbidden interval rejection. All 37 existing project tests pass; their final/submission fixtures are synthetic or mocked, with no actual evaluation or upload. See `verification.txt`, `project-verification.txt`, and exact commands in `commands.txt`.

The single authorized analytical scan used explicit TRAIN [8661,7200000000) us. It consumes the prefix from the beginning and never sorts rows. On the first excluded row it requests only Time, then stops before economic payload. gzip can internally buffer/decompress bytes; no excluded economic fields are parsed, hashed, retained or exposed. No cache restoration was required. Full-source identity is inherited from the locked manifest rather than recomputed across the closed suffix; exact allowed raw CSV prefix hash is recorded below. This is a disclosed identity limitation, not a fresh full-tape integrity attestation.

Shared interface: [SCHEMA.md](SCHEMA.md), exact columns/hashes/absolute paths in [summary.json](summary.json). `grid_100ms.csv` is epoch-aligned, as-of <=t, including all equal-time rows. Empty values and side flags preserve missingness. Depth k is cumulative lots over first k occupied public price levels, capped at 20 ticks. Event OFI excludes transitions touching missing sides and exposes valid-transition counts; signed flow is actual market-market matched volume. `events.csv.gz` preserves raw event metadata and post-event features, cancellation ages and IOC residuals; terminal orders are right censored. Consumers must purge 100ms/1s/5s targets reaching the TRAIN boundary; D02 fits nothing and provides no future labels.

## 3. Výsledky a rozhodnutí

D02.prepare and D02.measure complete as analytical infrastructure; no candidate/tracker run or PnL claim. Coordinator owns evaluation/integration and catalog state.

- 2,646,627 TRAIN events; zero earlier prefix events for this interval.
- 225,286 matching records: zero differences against engine; 2,646,627 per-event volume checks: residual zero.
- 3,646 full/public FIFO book checkpoints, including terminal book: zero differences. Exact checkpoint evidence retained in `checkpoints.csv`.
- 71,999 grid rows (100000 through 7199900000 us), seven missing-side rows. Source <=grid for every row; verified again by streaming merge against derived event records.
- Ledger: 102,472,958 inserted = 2×8,101,163 matched + 85,059,249 cancelled + 1,206,890 IOC discarded + 4,493 terminal resting lots.
- Last included event: 7199997241 us. First excluded Time token: 7200003862 us. Excluded economic rows parsed: zero. Allowed CSV prefix SHA-256: `fd2ca8719a58eb9c94ec6489224709368ceeedeefd86e021fcbf953ff8d13b40`.
- Independent consumer check passed: all artifact hashes, every grid as-of state, timestamp order/bounds, cumulative flow, depth/missingness, raw-event ledger and terminal quantities. [Result](artifact-verification.json). Source scan exit 0; stderr empty; elapsed 105.145 seconds (recorded run duration, no performance claim).

Bulk artifact root: `/home/dev/.t3/worktrees/qminers-templated/t3-b9b03309/logs/campaign/d02/train-v1/`. Small original summary, read-stop stdout, checkpoint and terminal evidence are committed here. Nothing shared over network. Engine/runner/registries unchanged; no validation, reserve, final or submission opened.

Limitations: this is market-only reconstruction, not user-action/risk/accounting verification; no predictive or trading advantage is established. OFI has explicit missing-transition gaps. Seven grid rows lack a side. Full source checksum is inherited as described above. One next test: a downstream consumer should form horizon labels from these artifacts, assert target/source <TRAIN_END, and report purged and missing counts before analysis.
