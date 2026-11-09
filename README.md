# Qminers trading hackathon — from quant beginners to 5th of 61

We came into this hackathon with an ML/AI background and no prior quantitative trading experience. We learned the market mechanics from scratch, built a research workflow around AI agents, and finished **5th out of 61 teams**.

This repository is the resulting workshop: trading strategies, an exchange simulator, experiment records, dashboards, and plenty of ideas that did not work.

## What we were trading

The competition replayed an order-event tape for one anonymized instrument. Our strategies could place, cancel and reduce orders, with a 5 ms delay before actions took effect. We had to reason about fills, queue position, adverse selection and inventory rather than predict a price and assume execution at that price.

The penalty-free inventory band was ±100 lots. Beyond it, time cost 10,000 per second; final PnL included inventory valued against available market liquidity. These details made execution and risk control as consequential as the forecast. The [competition reference](CORE_KNOWLEDGE.md) records the rules and simulator details.

## Four rounds, four iterations

| Round | Our approach | What we learned |
| --- | --- | --- |
| **1** | [**HB5**](final-strategies/round1/hb5.py). [**HB8**](final-strategies/round1/hb8.py) was a direct upgrade we found about 20 minutes after the deadline and could no longer use for that round. | A useful improvement can still arrive too late. We were learning the research process while building it. |
| **2** | [**Regime-switch IFJ**](final-strategies/round2/regime_ifj_joint6.py), with `jumpk2` in the regular state. | Different market states needed different behavior, with explicit handling around jumps. |
| **3** | [**C003**](final-strategies/round3/c003.py), plus a [residual component fitted on a historical prefix](final-strategies/round3/c003_prefix_residual.py). | This was our hardest round: improving an existing architecture was easier than escaping it. |
| **4** | A **synthesis strategy** combining earlier lessons with statistical analysis of the supplied data and an executor forecast term. | We needed a gamble to move up overall, so we took a riskier direction. It worked reasonably well in Round 4, but did not lift our overall placing further. |

The [final strategy collection](final-strategies/README.md) gathers the relevant model files and their provenance. The Round 4 model described above used an executor forecast term, but we have not recovered its source. The retained archive currently contains an **alternative Round 4 synthesis**: OPF and two-window fair value, with guarded, selective jump rides.

## How we worked

We leaned heavily on agentic workflows—arguably abused them. Our ML background made delegating implementation, analysis and experiment setup feel natural, even while the trading concepts were new. Deep research mode helped generate ideas; the simulator and saved experiment evidence were where those ideas had to survive.

We persisted hypotheses, data references, configurations and results so that agents could reuse previous work instead of starting every conversation from scratch. Heavy experiment batches ran on a remote cluster. We used both **Bayesian hyperparameter optimization** and **grid search**, and built a custom dashboard to inspect market behavior, inventory, fills and PnL together.

![Our custom research dashboard](docs/images/research-dashboard.png)

The dashboard compares the real C003 residual candidate with its control across independent folds. We kept the original Czech UI.

Evaluation evolved too. We experimented with full-dataset fitting, expanding walk-forward, rolling walk-forward and purged K-fold. They answer different questions: the default research policy became five expanding walk-forward folds inside a locked training segment, while rolling windows and purged K-fold were supplementary diagnostics. Purged K-fold can train on later blocks, and replaying data used for fitting is not an out-of-sample result. That was the Round 3 default; the clean Round 4 research branch instead used all public training data for its ablations and parameter search. The [training guide](experiments/TRAINING.cs.md) explains the walk-forward protocols and their limits.

### The biggest agent lesson

Round 3 exposed a failure mode we had not expected: architecture agents kept anchoring on existing, underperforming solutions. They could propose changes within the current design, but struggled to produce a different approach. More accumulated context did not automatically produce better ideas.

After Round 3, we started from a clean branch, leaving the stale implementation context behind. That worked well for the next round. Keeping a durable record of evidence was useful; carrying every old design assumption into every new attempt was less useful.

## Explore the repository

- **[Final strategies](final-strategies/README.md)** — the compact collection to start with.
- **[Experiment index](experiments/README.md)** — hypotheses, measured outcomes and retained failures.
- **[Development workflow](docs/hackathon-workflow.md)** — setup, strategy API, backtests, dashboard and submission tooling.
- **[Agent briefing](CORE-KNOWLEDGE-AGENTIC.md)** and **[AGENTS.md](AGENTS.md)** — the research contract we developed during the event.
- **[Remote runner](runner/README.md)** — fit modes and remote execution details.
- **[my-quant knowledge base](https://github.com/olexamatej/my-quant/tree/master/wiki)** — the adjacent learning and research project.

For a local development environment:

```bash
uv sync
uv run --extra native python build_native.py
uv run --no-sync research-dashboard  # http://127.0.0.1:8051
```

The native simulator build requires C/C++ compilers. Dataset availability and the saved experiment records determine what you can reproduce; see the development workflow before running historical backtests. Most working research notes are in Czech, while this README provides an English entry point.
