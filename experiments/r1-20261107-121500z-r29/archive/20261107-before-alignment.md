# r1-20261107-121500z-r29 — Odolnost výsledku vůči nákladům

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](results.measure.json) |
| Vyhodnocení | [Hotovo](results.measure.json) |
| Začlenění | [Začleněno](results.measure.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Pevný fill ledger snese dodatečný hypotetický náklad.

Mechanismus: Round 1 campaign R29: Nákladová rezerva. Mechanism and dependencies: T18. Prior sample conclusions are not transferred.

Kritérium před měřením: Fee stress 0/0.1/0.5 na vyplněný lot z ledgeru; engine fee=0, žádné dvojí odečtení spreadu. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: R29; tracking: postprocess; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

Fee postprocessor accepts the tracker ledger without replay: `B/A` maps to
`buy/sell`, and `quantity` maps to filled lots. It requires an explicit engine
fee argument, checks the completed run outcome, and reconciles match count and
lot volume against that outcome. It subtracts only the hypothetical fee; it does
not infer PnL from fills or adjust spread again.

Synthetic verification: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python
-m unittest -v test_analysis.py` passed 7 tests, including the physical `B/A`
adapter, both sides, all fee rates, invalid input, zero-volume, and zero-engine-
fee cases.

## 3. Výsledky a rozhodnutí

### Authorized source

The analysis uses the existing T18 C001 run
`20261107T123924222920Z-86e76db35419`; it did not launch a replay. The run is
the locked train interval `[8661,7200000000)` us with 2,646,627 measured events,
the fixed 5 ms/FIFO/fee-0/public-depth-20 engine, and the
`flat-cold-start-market-history-eof-drain-v1` account. The run reports PnL
2,836, cash 22,942, inventory -2, terminal markout -20,106, zero penalty, and
17,572 filled lots.

| Hypothetical fee per lot | Added fee | Stressed PnL |
| ---: | ---: | ---: |
| 0 | 0 | 2,836 |
| 0.1 | 1,757.2 | 1,078.8 |
| 0.5 | 8,786 | -5,950 |

The ledger contains 17,572 match rows: 8,785 buy lots and 8,787 sell lots.
Every lot on both sides is charged. The zero-fee scenario exactly preserves the
source PnL. The fee field is absent from the serialized outcome; the explicit
fee value `0` in the analysis command comes from this task's frozen run
contract. These fee scenarios are hypothetical postprocessing of T18, not new
engine runs or a strategy result under nonzero fees.

### Provenance and decision

- Dataset: manifest ID / plain CSV SHA-256
  `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`; source
  gzip SHA-256 `7546b737c03c858705c29e65e6c880c1f12fbe63ab65a46b3b0ee057d41d6b6d`.
- T18 source commit `a623aa7feadb64096a76cdedacfdfa47785d257e`; source bundle
  SHA-256 `e17bcccec5b122378b3aeed5748f5886780afd7771d966f3653c5d6ea91fe1df`;
  strategy SHA-256 `dfb587c0b8068b6db20463c1c93cca06c12255bd21a8841dcfc69060dc6e0732`.
- Request SHA-256 `41b2d5f9e4cff21403c8705a385b7419fb17442129f8199325fe7a3796666d53`;
  outcome SHA-256 `5c1fe756678e47a7fab0735ee395b7372cad53579c35c82f1152f776691ac350`.
- Input hashes: fills.csv
  `e8f5de0bad4f4f9364d55af6a1b89c8a11e220ec8da101b1c21265eb759a28e9`,
  result.json `27ad310b949a0601b3e3bc327251469d4ba6d9c7d5dde46ed70aa47af2834ec0`,
  metadata.json `53fc0624c4b0a3feb93e4e3224bd62bcf810f6907ebbcdad2696b19a2ed61d0e`.
- Analyzer SHA-256 `a9db47eb6b3bb9f3d6f798a3c7bf9458ef7c7fcaf49b1c1c8a36f284168a99d8`;
  committed analysis output `results.measure.json` SHA-256
  `a409745c23d2c662bce5d3b1f93bcd642c8f0b3627d6b3ee89eb8ce3ec28e9ed`.

Decision: archive as a cost-sensitivity diagnostic. At 0.1 per lot the
hypothetical fee consumes most of the source PnL; at 0.5 the stressed value is
negative. This does not establish a fee-adjusted strategy result, because the
engine was not replayed with fees and fill behavior may change. Actual fill
markouts at 0.1/1/5 seconds remain a separate event-stream task and were not
measured here. The tracker request/outcome and large logs remain in their
read-only tracker locations; no tracker archive was copied.
