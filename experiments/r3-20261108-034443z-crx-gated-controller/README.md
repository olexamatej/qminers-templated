# r3-20261108-034443z-crx-gated-controller

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T035630976606Z-ab86388a92f4](../runs/20261108T035630976606Z-ab86388a92f4/outcome.json) | r3-20261108-034443z-crx-gated-controller-hold | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 186630 | 9962 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 37326 | 4976.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25436.0; F2: 41180.0; F3: 48951.0; F4: 24617.0; F5: 46446.0 |
| [20261108T035630990412Z-65212c38c932](../runs/20261108T035630990412Z-65212c38c932/outcome.json) | r3-20261108-034443z-crx-gated-controller-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T035630990778Z-ce4425adc32c](../runs/20261108T035630990778Z-ce4425adc32c/outcome.json) | r3-20261108-034443z-crx-gated-controller-on | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 145373 | 9500 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 29074.6 | 3876.61 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 23489.0; F2: 33392.0; F3: 32672.0; F4: 21046.0; F5: 34774.0 |
| [20261108T035630995035Z-ff85a05abbd4](../runs/20261108T035630995035Z-ff85a05abbd4/outcome.json) | r3-20261108-034443z-crx-gated-controller-oldsig | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 197910 | 9370 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 39582 | 5277.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25858.0; F2: 36485.0; F3: 65231.0; F4: 26221.0; F5: 44115.0 |
| [20261108T035651254018Z-abc215a53cf3](../runs/20261108T035651254018Z-abc215a53cf3/outcome.json) | r3-20261108-034443z-crx-gated-controller-sin15 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 147572 | 9500 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 29514.4 | 3935.25 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 23181.0; F2: 32276.0; F3: 35927.0; F4: 21832.0; F5: 34356.0 |
| [20261108T035656004181Z-ea2f9f38668b](../runs/20261108T035656004181Z-ea2f9f38668b/outcome.json) | r3-20261108-034443z-crx-gated-controller-flip | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | -142169 | 90070 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -28433.8 | -3791.17 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 9824.0; F2: -18802.0; F3: -86154.0; F4: -5822.0; F5: -41215.0 |
| [20261108T040020431070Z-2f886577b1fe](../runs/20261108T040020431070Z-2f886577b1fe/outcome.json) | r3-20261108-034443z-crx-gated-controller-off-v2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T040020433579Z-2b0993cfb74c](../runs/20261108T040020433579Z-2b0993cfb74c/outcome.json) | r3-20261108-034443z-crx-gated-controller-on-v2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 146790 | 9500 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 29358 | 3914.4 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 24128.0; F2: 33257.0; F3: 32672.0; F4: 21546.0; F5: 35187.0 |
| [20261108T040020434049Z-7d1520c0e30c](../runs/20261108T040020434049Z-7d1520c0e30c/outcome.json) | r3-20261108-034443z-crx-gated-controller-hold-v2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 186630 | 9962 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 37326 | 4976.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25436.0; F2: 41180.0; F3: 48951.0; F4: 24617.0; F5: 46446.0 |
| [20261108T040020439707Z-841947610c5e](../runs/20261108T040020439707Z-841947610c5e/outcome.json) | r3-20261108-034443z-crx-gated-controller-oldsig-v2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 198454 | 9424 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 39690.8 | 5292.11 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25789.0; F2: 36793.0; F3: 65177.0; F4: 26121.0; F5: 44574.0 |
| [20261108T040039369996Z-4f331b5ec6b4](../runs/20261108T040039369996Z-4f331b5ec6b4/outcome.json) | r3-20261108-034443z-crx-gated-controller-sin15-v2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 149768 | 9500 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 29953.6 | 3993.81 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 23820.0; F2: 32376.0; F3: 35620.0; F4: 22132.0; F5: 35820.0 |
| [20261108T040047296282Z-0f885464f37c](../runs/20261108T040047296282Z-0f885464f37c/outcome.json) | r3-20261108-034443z-crx-gated-controller-flip-v2 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | -142096 | 90114 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -28419.2 | -3789.23 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 10072.0; F2: -18753.0; F3: -86092.0; F4: -5902.0; F5: -41421.0 |
| [20261108T040047549386Z-9f01d8117175](../runs/20261108T040047549386Z-9f01d8117175/outcome.json) | r3-20261108-034443z-crx-gated-controller-onef1 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 145373 | 9500 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 29074.6 | 3876.61 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 23489.0; F2: 33392.0; F3: 32672.0; F4: 21046.0; F5: 34774.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If the gated t_pred>0.5 take rule is replaced by a hysteresis position controller on a liquidity-adjusted flow composite with an exhaustion flatten, paired fold PnL improves >=2% with t>=2 vs C003 because it removes whipsaw flips and exits cascades when refills catch up

Mechanism: Gated branch only, CRX_MODE=1: S = LAF + 0.5*rdf + 0.25*dm300; enter +-100 after S>=S_in on 2 callbacks >=10 ms; exit to flat on S<=S_out, exhaustion (refill>=0.8*eaten over 200 ms) or 3 s without reconfirmation (Fable 01 F2). Calm unchanged.

Baseline: [request](../runs/20261108T014214795881Z-2280d24274f4/request.json), [outcome](../runs/20261108T014214795881Z-2280d24274f4/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': 850.0, 'max_drawdown': 12030.0, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: CRX_MODE=0 reproduces C003 exactly; CRX_SIGN=-1 (flipped LAF and rdf) must lose; CRX_SIG=1 (S=t_pred) isolates the controller

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

**Decision: refuted; archive. Family closed per the preregistered stop rule (CRX-1 and CRX-3 both significantly negative). No `S_in/S_out/T_MAX/ρ` sweep.**

Implementation: Fable design 01 §F2 / 03 §2 X2, coded by Codex `gpt-6-astra` (reasoning high) from a spec written and reviewed by `claude-opus-5-5` (high), which also ran every measurement. It shares the RDF feature code with `r3-20261108-034442z-rdf-gated-take`. `_crx_inputs` computes LAF from market-taker flow over 300 ms ÷ reachable depth over 3 ticks. `_crx_control` is the hysteresis controller: 2 callbacks / 10 ms confirmation, direct flips, exits on `S_out`, exhaustion (refill ≥ .8 × eaten over 200 ms) or 3 s timeout, and a block on re-entry after exhaustion. `_crx_take` sends IOCs with the parent's `_TAKE` tag, spread-1 and OPPQ filters, and 50 ms cooldown, and flattens without ever crossing zero. In the gated state with `CRX_MODE=1` the parent's `t_pred` take rule is skipped. Calm is unchanged.

Correction before the final batch: in the first batch, the FLAT state also flattened inventory inherited at gate entry, which the design does not specify. `CRX_ENTRY_FLAT` now defaults to 0 (flatten only after a LONG/SHORT exit), and `CRX_ENTRY_FLAT=1` reproduces the first batch exactly (`onef1` = first-batch `on`, 145 373). Prefix smoke checks: [smoke-prefix.md](smoke-prefix.md).

Final screen [screens/20261108T040108390666Z-f34f70de0f2d.md](screens/20261108T040108390666Z-f34f70de0f2d.md) (first batch, superseded: [screens/20261108T035712648165Z-60a1b7270abf.md](screens/20261108T035712648165Z-60a1b7270abf.md)), baseline C003 `20261108T014214795881Z-2280d24274f4` (217 012):

| Variant | Run | Overrides | PnL | Δ % | paired t | Penalty | DD |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| off (CRX-0) | `20261108T040020431070Z-2f886577b1fe` | — | 217 012 | 0 | control ok | 350 | 9624 |
| on (CRX-1) | `20261108T040020433579Z-2b0993cfb74c` | mode 1 | 146 790 | −32.36 | −2.76 | 300 | 9500 |
| hold (CRX-2) | `20261108T040020434049Z-7d1520c0e30c` | `CRX_HOLD=1` | 186 630 | −14.00 | −1.75 | 350 | 9962 |
| oldsig (CRX-3) | `20261108T040020439707Z-841947610c5e` | S = t_pred, .5/.1 | 198 454 | −8.55 | −3.62 | 350 | 9424 |
| sin15 (CRX-4) | `20261108T040039369996Z-4f331b5ec6b4` | `S_IN=1.5` | 149 768 | −30.99 | −2.86 | 300 | 9500 |
| flip (CRX-C1) | `20261108T040047296282Z-0f885464f37c` | `CRX_SIGN=-1` | −142 096 | −165.48 | −3.56 | 350 | 90114 |
| onef1 | `20261108T040047549386Z-9f01d8117175` | `CRX_ENTRY_FLAT=1` | 145 373 | −33.01 | −2.84 | 300 | 9500 |

Observations (`explain <run> --baseline`):
- CRX-1: Δ −70 222 = carry −56 828 (volatile −53 362) + spread −13 444. Time at |inv| ≥ 100 fell from 1675 s to 1381 s and flat time rose from 5 s to 248 s. The CRX IOCs carry +59 k of 1 s markout, while the parent takes they replaced carried +123 k. So the LAF + rdf + dm composite is a weaker 1 s direction signal than HB25+FV at the same turnover, and the flat exits forgo carry.
- CRX-3 (the parent signal inside the controller): Δ −18 558. The controller trades +28 k more taker lots than the parent's rule and pays −14.5 k in spread with worse 1 s markout, so persistence plus hysteresis exits add round trips instead of removing whipsaw.
- CRX-2 (hold instead of flatten): Δ −30 382, almost all volatile carry (−42.6 k). The composite enters later or less often than the parent's .5 rule.
- The sign-flip control loses 359 k, so the composite does carry real direction. It is simply worse than the incumbent's forecast and its always-in ±100 flip rule.

Interpretation: C003's gated engine (always in at ±100, flipping only on an opposite `t_pred` beyond .5) is hard to beat with rule-based exits. Exits that go to flat lose the carry that produces about 198 k of the 217 k. Not run: the D-2 diagnostic (flips per gated episode) and CRX-S (standalone, diagnostic only).
