# r0-20261107-114016z-validation-harness

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->
ID: r0-20261107-114016z-validation-harness; branch: experiments/r0-20261107-114016z-validation-harness; author: Codex; playground; created UTC 2026-11-07 11:40.
Status: completed / archive (validated technical harness, no trading strategy promotion). Parent: starter template at 02a8a82; baseline: strategies/template_strategy.py.

## 1. Hypotéza
Prefix reconstruction and identical EOF drain scoring reproduce official CLI accounting.
Technical, no alpha hypothesis. Acceptance: no-trade zero ledger, retained prefix orders,
two matches counted as one filled ID, executable sweep -56, EOF fill and CLI parity,
failure retention and unique runs. No tuning; only deterministic controls.
Data: bundled sample, origin/round unknown, previously inspected aggregates (core §4.2).
Freeze chronological splits at 40/60/80 percent of time span before measurements:
train, validation1, validation2, reserved final. Final never run by default.
Synthetic fixtures establish mechanics; development sample establishes no-trade integration.

## 2. Čo funguje a ako
Proposed: local CLI runner, manifest, gated callbacks preserving feature warmup and
zero preactivation ledger; independent runs from beginning through inclusive E.
Standard EOF drain is part of score, not continuous live performance.
No production engine edits or submission. Advanced diagnostics may be marked not implemented.

## 3. Výsledky
Completed 2026-11-07 UTC. Fixed controls passed on commit c9c195d.

### Priebežný pokus 2026-11-07 11:47 UTC
Initial evidence collection failed at comparison: simulator_commit differed because harness
commits were made while development replays were running. All six initial run directories
are retained, including the intentional failing process. Individual zero no-trade results
are observations, but the mismatched pair is not accepted as matched evidence. Re-run fixed
controls after freezing HEAD. Initial contract tests: 5 passed; first run exposed unclosed
CSV handles, corrected before evidence runs.

## Použitie a kontrakt

Local harness: [harness.py](harness.py); [manifest schema](SCHEMA.md);
[diagnostics](diagnostics.py); [scoring observer](observer.py).
Only standard library is needed in the harness; engine requires the repository environment.
The runner invokes the official CLI as `python -m simulator.main`, with explicit
`--public-depth 20`; the verified CLI sets 5 ms/100/1000/10,000.
No simulator source changes. No continuous replay or production strategy promotion.

From the main checkout (paths exist on this machine after merge):

```bash
cd /home/metju/qminers-templated
exp=experiments/r0-20261107-114016z-validation-harness
PYTHONPATH=. .venv/bin/python -m unittest discover -s "$exp" -p 'test_*.py' -v
.venv/bin/python "$exp/harness.py" run "$exp/development-plan.json" validation1 "$exp/strategy.py" "$exp/runs"
PYTHONPATH=. .venv/bin/python "$exp/record_evidence.py"
```

The last command creates six new unique runs and regenerates the evidence summary.
For a new original CSV/gzip, create a new plan file before tuning:

```bash
.venv/bin/python "$exp/harness.py" plan /home/metju/qminers-templated/data/sample.csv.gz /tmp/qminers-new-plan.json --origin "bundled development sample; provenance unresolved"
```

For comparison use `harness.py compare <baseline-run-directory> <candidate-run-directory>`.
For debug add `--diagnostic` to a bounded run. It performs an independent direct-API
replay of the saved snapshot with all competition settings explicit and verifies
exact result equality against the official CLI; its before/after EOF scoring state
and runtime are saved in endpoint-observer.json. Strategies receive only normal
public snapshots and private events. This observer replay is additional diagnostic
work, excluded from the original CLI runtime.

Every local source must define `on_warmup(snapshot, trades)`: update causal feature
state there; use `pass` for strategies without features. The active callback is never
called before S. Sending, canceling or modifying during warmup raises an error.
Do not mutate trading state during warmup or use warmup as fitting on validation.
The no-trade control demonstrates this contract. The runner deliberately rejects
missing warmup hooks, multiple direct subclasses and order API overrides.
These snapshots are measurement artifacts, not submission files.

Before S: zero ledger/orders; causal book and feature reconstruction. At S: same
instance, trading enabled, no inventory reset. All rows through E replayed in input
order. Final PnL includes standard engine EOF drain. The chart's final point is at
the last included market row, though internal time can extend beyond it. The
boundary observer exposes that difference and the drain PnL contribution.
Do not interpret this score as continuous live performance.

### Diagnostics and limits

- Maker/taker match count and volume come from trades.csv; distinct filled orders
  remain the engine's separate `fills` metric.
- Actual accepted/rejected/canceled/fill statuses come from debug private events,
  not `events.csv:add`. Send-to-match wait uses the private fill timestamp.
- Midpoint markouts are signed per match, unweighted, sampled at the first public
  snapshot at or after target time; maximum observation delay, coverage and
  censoring are reported. Missing sides and beyond-EOF horizons are censored.
- Queue ahead at entry/fill and executable sweep forward markouts: **not implemented**.
  Downstream FIFO/queue hypotheses must extend diagnostics before measurement.
- Continuous boundary scoring: **not implemented**. Only isolated windows supported.
- Engine inventory quantiles include the zero-inventory prefix. They are preserved
  as engine metrics, not advertised as window-only quantiles. Drawdown is calculated
  after activation, with implicit initial PnL zero, using sampled exported points.
- Debug diagnostics retain snapshots in memory and are intended for bounded small
  prefixes. Full debug logs and prefixes remain local ignored logs, while summaries,
  original results and curves are archived. Data archives are never modified.
- Reserved final is excluded from default analysis/runs. Hashing/counting the input
  necessarily reads its bytes. Prior sample aggregate access prevents any private
  holdout claim. Explicit final opt-in is for an already frozen shortlist.
- Source classes and engine source are trusted local research code. This harness is
  not a sandbox checker. No Arena submissions or publication were performed.
- Repository privacy and antoninkriz Read access remain unverified.

### Verified sources

Engine reference: simulator/main.py CLI constants/configuration and serializer;
simulator/simulator.py run, iter_backtest, pnl_curve, _mark_out_value, _private_notify,
OrderEventLogger and TradeLogger. Organizer sweep example: core §7 / original PDF
p.36. Source review: core §4.2, §5, §7, §8, §10.3/10.4. Relevant behavior is already
documented in core; this experiment adds executable evidence rather than new
organizer claims. Plan 01 is a technical hypothesis; no alpha is asserted.


### Konečné merania a rozhodnutie

**Hypotéza technicky podporená**, ekonomický edge sa netestoval.
Rozhodnutie: **archive** ako znovupoužiteľný lokálny harness; žiadna stratégia
nebola povýšená. Záporný syntetický PnL je očakávaný ručný kontrolný výsledok.

| Dataset / rola | PnL | Δ oproti baseline | Penalty | Fills / volume | Inventory | Runtime s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Synthetic baseline | 0.0 | — | 0.0 | 0 / 0 | 0 | 0.228 |
| Synthetic candidate | -56.0 | -56.0 | 0.0 | 1 / 30 | 30 | 0.228 |
| Development validation1 baseline | 0.0 | — | 0.0 | 0 / 0 | 0 | 17.607 |
| Development validation1 candidate | 0.0 | 0.0 | 0.0 | 0 / 0 | 0 | 18.535 |
| Development validation2 no-trade | 0 | — | 0 | 0 / 0 | 0 | 23.692 |

Exact runs (all hashes, commands, outcomes and curves are under each link):

- synthetic_baseline: [runs/20261107T114728-29a63639a9](runs/20261107T114728-29a63639a9/provenance.json)
- synthetic_candidate: [runs/20261107T114729-90a6b18370](runs/20261107T114729-90a6b18370/provenance.json)
- intentional_failure: [runs/20261107T114729-c8864a8d28](runs/20261107T114729-c8864a8d28/provenance.json)
- development_baseline: [runs/20261107T114729-a50fd23e50](runs/20261107T114729-a50fd23e50/provenance.json)
- development_candidate: [runs/20261107T114747-18a269bb4d](runs/20261107T114747-18a269bb4d/provenance.json)
- development_later: [runs/20261107T114806-5144c6c685](runs/20261107T114806-5144c6c685/provenance.json)


[Machine-readable comparison](evidence.json); [test output](test-results.txt).
All five contract tests passed on final code:
prefix retention versus broken truncated replay; tied-E inclusion and warmup;
manual sweep -56, two matches/one distinct filled ID, own-order exclusion and
empty-opposite fallback; delayed EOF CLI parity; zero no-trade and unique runs;
failure stderr/status without fake result; timeout retention; final guard;
gzip/CSV identities; mismatched comparison rejection.

Synthetic control: buy 30 @10001 gives cash -300030, executable liquidation 299974,
inventory 30, penalty 0 and PnL -56. All 30 fills occur in two taker matches after
E=10000us at 15000us; endpoint-observer.json records pre-drain PnL 0, post-drain -56.
pnl.csv still places the final point at E. Midpoint forward markouts have no
coverage for these EOF fills and are censored, rather than invented.

Development sample: 2,000,000 records, origin/round unknown. No-trade cash,
inventory, penalty, volume and PnL were explicitly checked zero in both later
validation blocks. Matched validation1 pair has ΔPnL 0; validation2 is a further
integration control. Reserved final was not traded or diagnosed. Absolute
inventory quantiles and drawdown are zero. Runtime includes prefix preparation,
hashing and the child CLI; it is local wall time, not server benchmark evidence.

Initial mismatched-revision runs remain archived separately (11:46 UTC run IDs);
the accepted controls above all share c9c195d. Later report-only commits do not
change measured snapshots. New retests must use new run IDs.
