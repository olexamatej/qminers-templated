# r1-20261107-121500z-r30 — Stabilita výsledku v čase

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

Výsledek netvoří jen krátké příznivé období.

Mechanismus: Round 1 campaign R30: Stabilita v čase. Mechanism and dependencies: D06, T18. Prior sample conclusions are not transferred.

Kritérium před měřením: Příspěvky equity po blocích, nejhorší blok, expozice a počty; nepředstírat nezávislost. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: T17 no-trade; maker variants additionally T18 with identical engine/environment.

DAG: R30; tracking: postprocess; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

The analyzer uses the one continuous T18 train account. It samples PnL as of
each fixed 40-minute edge, attributes each fill to a half-open block, and
reconstructs piecewise-constant inventory exposure. It checks every cumulative
cash/inventory row and reconciles terminal account values with the outcome. The
final exposure coordinate is the run's actual `actual_end_us`; block values
remain separate and no reset accounts are combined.

Synthetic verification: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python
-m unittest -v test_analysis.py` passed 7 tests, covering boundary and EOF
fills, actual terminal coordinates, missing ledgers, sampled PnL, and ledger
identity failures.

## 3. Výsledky a rozhodnutí

### Authorized source and identity

The analysis uses the existing T18 C001 run
`20261107T123924222920Z-86e76db35419`; no replay was launched. Its measured
interval is `[8661,7200000000)` us with 2,646,627 market events. The account
began flat once and ran continuously with the fixed 5 ms/FIFO/fee-0/public-depth-
20 engine. The terminal run reports PnL 2,836, cash 22,942, inventory -2,
terminal markout -20,106, and zero penalty.

The fills ledger has 17,572 rows and 17,572 total lots (8,785 buys, 8,787
sells). Every row's `cash` and `inventory` reconcile to signed price-times-
quantity; the final ledger values match the outcome (cash 22,942, inventory
-2). The PnL file has 7,201 samples. The analyzer's latest-at-or-before values
for the first two block edges are 991,339 us before each edge, so those
contributions are sampled estimates at that resolution, not exact edge marks.

| Train block | PnL sample start → end (us) | PnL start → end | Contribution | Lots | Buy / sell | Inventory start → end | Peak | Mean | Exposure (lot-s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| train_1 | 8,661 → 2,399,008,661 | 0 → 295 | +295 | 5,866 | 2,935 / 2,931 | 0 → 4 | 20 | 10.0229 | 24,054.928749 |
| train_2 | 2,399,008,661 → 4,799,008,661 | 295 → 1,536 | +1,241 | 5,822 | 2,916 / 2,906 | 4 → 14 | 20 | 9.5085 | 22,820.308278 |
| train_3 | 4,799,008,661 → 7,199,997,241 | 1,536 → 2,836 | +1,300 | 5,884 | 2,934 / 2,950 | 14 → -2 | 20 | 10.2567 | 24,616.152707 |

The final curve and valuation coordinate are both `7,199,997,241` us; EOF
drain is 0 us, and this endpoint is 2,759 us before the exclusive train edge.
The lowest block contribution is train_1 (+295). All three blocks reach peak
absolute inventory 20; the analyzer's earliest-tie rule names train_1 as the
worst exposure block. Contributions describe one continuous account; they are
not results from separately reset blocks or independent PnL accounts.

### Provenance, conclusion, and limits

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
  pnl.csv `651e07394bd34350c26e079c1b57884a2081c91ba9cf3b07dbab497501466d63`,
  result.json `27ad310b949a0601b3e3bc327251469d4ba6d9c7d5dde46ed70aa47af2834ec0`,
  metadata.json `53fc0624c4b0a3feb93e4e3224bd62bcf810f6907ebbcdad2696b19a2ed61d0e`.
- Analyzer SHA-256 `6ce72638544c2eb6f2c7c53bd40cc6d291a6199cf01b012e31a2d9147deccac2`;
  committed analysis output `results.measure.json` SHA-256
  `afdcd1ec3193b081f769445f94a780f489f02b2f4b3e4ebc3057a04ebf97a571`.

Decision: archive as a descriptive train diagnostic. The first block's
contribution is smaller; the third has the largest lot-second exposure and
ends at inventory -2. The sampled PnL does not measure fill-relative markout.
Actual fill markouts at 0.1/1/5 seconds require the separate event-stream task
once allocated; no event stream, original tape, validation, or final segment was
read here. The tracker request/outcome and large logs remain in their read-only
locations; no tracker archive was copied.
