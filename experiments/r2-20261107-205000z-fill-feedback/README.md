# Online fill-feedback quote edges above the volatility-gated baseline

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-205000z-fill-feedback / 2 |
| Member / model / effort | Padi142 / gpt-6.1-sol / high |
| Branch | experiments/r2-20261107-205000z-fill-feedback |
| Created | 2026-11-07 20:50 UTC |
| Parent / primary baseline | [Lukáš volatility-gated HB5-R2](../r2-20261107-202500z-hb5-vol-extension/README.md), strategies/hybrid_mm_hb5_r2vol.py SHA-256 1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c |
| Earlier rejected attempt | [Directional-efficiency controller](../r2-20261107-204000z-directional-efficiency/RESULTS.md), 89 configurations / 445 remote folds, no accepted improvement |

## 1. Hypothesis, declared before measurement

Volatility gating removes burst risk but does not adapt passive quotes to the conditional profitability of the strategy's own recent fills. Matured signed fill-to-midpoint markouts provide causal feedback about residual adverse selection. Widening only the affected side's quote edge by a bounded multiple of its negative EW mean markout may improve PnL over the freshly measured volatility-gated baseline. This is action-conditioned execution feedback, not a new HB25 predictive feature or an independent estimate of signal accuracy. Existing forecast-tail calibration adjusts IOC thresholds; this mechanism learns from actual quote fills and changes passive pricing.

Success criterion: PnL >= max(1.05*baseline,baseline+1000), >=3/5 paired wins, >=4/5 positive folds, total penalty<=baseline+500 and maximum fold sampled DD<=1.10*baseline. Select maximum PnL among passing configurations; within 2%, prefer smaller gain, then longer memory. Repeat the exact selected upload once before declaring reproducibility. Archive failures; no automatic active promotion or submission.

## 2. Mechanism and protocol

Record each positive newly filled quantity for intended passive-quote orders (exclude _TAKE and _UNWIND kinds). At fill_time+horizon, observe side*(market midpoint as of that target time - fill price). Process matured labels only on a public callback; if due<now use the previous observed midpoint, and if due==now use current. Pending due times must be greater than the previous processed callback, so previous midpoint is the causal as-of anchor. No label reaches trading before it matures. Use per-side quantity-weighted EW update alpha=q/(memory_lots+q), with zero prior and minimum 500 matured lots before applying a surcharge. Surcharge=min(1 tick, gain*max(0,-EW markout)); optionally apply only to the side increasing current absolute inventory. Negative markouts widen quotes, positive markouts do not make quotes more aggressive. Preserve original forecast, IOC, volatility gate, 100-lot cap, pending order policy, fill guard and unwind. Queue size bounded at 8192 pending records; overflow skips feedback samples and never changes inventory accounting. Reset all feedback per fold. Ongoing fills are selected by the policy, so feedback estimates are not unbiased counterfactual returns.

Frozen budget: HORIZON {0.25,1,3}s x MEMORY {500,2000,8000,32000} lots x GAIN {0.25,0.5,1,2} x SCOPE {both sides,increasing only} =96 new variants; unchanged volatility-gated baseline and disabled-feedback parity copy =98 configurations/490 remote folds. One selected exact repeat permitted; no adaptive expansion.

User chose the existing remote API's five folds after initially preferring a continuous replay. Use unchanged train-only expanding-walk-forward-v1, 5 folds, 0.375 initial fraction, Round 2 dataset 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4, train [67,3600000000) us; score [1350000041,3600000000). HB25 OLS prefix refits through --fit auto; retain _features AST/FEATS exactly. No new off-line model/feature fitting. Book/FIFO prefix reconstruction and cold account/online-state reset each fold, no lookahead warm-up. Native backend; 5ms delay; public depth20; penalty-free +/-100; potential1000; penalty10000/s. Entire Round2 is already exposed development data. Full replay 232308.75 and walk-forward 97133 from the parent are separate measures. No validation/test/full replay or organizer submission in this campaign.

Remote API evidence has the same [boundary as the prior campaign](../r2-20261107-204000z-directional-efficiency/README.md#remote-evidence-boundary): central request files are explicitly labelled client receipts; original responses, outcomes and exact uploaded bytes are retained. Source/environment/fit receipts and curves remain remotely retained but are not exported by the HTTP API. Do not fabricate compatibility evidence. Verify all exported backend/settings/windows, source bytes and parity curve hashes; standard compare may remain unavailable without original worker requests.

## 3. Results

Not run at registration. Freeze implementation before uploads. Verify exact default feature identity, maturation/as-of boundaries, buy/sell signs, quantity weighting, minimum evidence, cap, pending feedback bound and private-order accounting preservation.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:50 / registration | Padi142 / gpt-6.1-sol / high | Freeze mechanism, budget and risk/selection rule above new volatility baseline | not run |

### Controls completed before the sweep, 20:52 UTC

Fresh unchanged baseline and feedback-disabled copy both earn **97133**, folds 29014 / 25885 / 13601 / 13091 / 15542, penalty250, max fold sampled drawdown4750. Every fold metric and all five curve hashes match. Native backend and returned settings match the documented API. Six focused unit checks pass. The 96-configuration frozen grid is running remotely; no changes after economic measurement.

| 2026-11-07 20:52 / controls | Padi142 / gpt-6.1-sol / high | Remeasure volatility-gated parent and disabled feedback copy | 10 native folds completed; all metrics and curve hashes equal; baseline97133 confirmed |
