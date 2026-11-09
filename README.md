# Qminers trading hackathon — from quant noobs to 5th of 61

## The team

**Contributors:** [LufyCZ](https://github.com/LufyCZ), [TheRamsay](https://github.com/TheRamsay), [Padi142](https://github.com/Padi142), and [olexamatej](https://github.com/olexamatej).

We came into this hackathon with an ML/AI + CompSci background and no prior quantitative trading experience. We learned the market mechanics from scratch, built a research workflow around AI agents, and finished **5th out of 61 teams**.

This repository is the resulting workshop: trading strategies, an exchange simulator, experiment records, dashboards, and plenty of ideas that did not work.

## What we were trading

The competition replayed an order-event tape for one anonymized instrument. Our strategies could place, cancel and reduce orders, with a 5 ms delay before actions took effect. We had to reason about fills, queue position, adverse selection and inventory rather than predict a price and assume execution at that price.

The penalty-free inventory band was ±100 lots. Beyond it, time cost 10,000 per second; final PnL included inventory valued against available market liquidity. These details made execution and risk control as consequential as the forecast. The [competition reference](CORE_KNOWLEDGE.md) records the rules and simulator details.

## Four rounds, four iterations

| Round | Model | Approach |
| --- | --- | --- |
| **1** | [**HB5**](final-strategies/round1/hb5.py) | Combined queue-aware passive quotes with a one-second price forecast. It shifted quotes, pulled vulnerable orders and took liquidity when the forecast was strong enough, with online calibration and execution guards. |
| **2** | [**Regime-switch IFJ**](final-strategies/round2/regime_ifj_joint6.py) | Estimated fair value from fresh limit-order insert prices, book imbalance and trade flow. It switched between regular and volatile market states, with separate quoting and taking rules. |
| **3** | [**C003**](final-strategies/round3/c003.py) plus [**prefix-fitted residual**](final-strategies/round3/c003_prefix_residual.py) | Combined regime-dependent execution with a fair-value signal from new orders. A residual model fitted on an earlier data prefix corrected part of the base forecast's remaining error. |
| **4** | **Synthesis + statistics** ([archived alternative](final-strategies/round4/round4_synthesis.py)) | Combined earlier strategy components with statistical analysis of the supplied data and an executor forecast term. We chose a riskier setup because we needed a gamble to move up overall; it worked reasonably well in Round 4, but was not enough to climb further. |

[**HB8**](final-strategies/round1/hb8.py) was a direct upgrade to HB5, but we found it about **20 minutes after the Round 1 deadline**, too late to use in that round.

The [final strategy collection](final-strategies/README.md) gathers the relevant model files and their provenance. The retained archive currently contains an [**alternative Round 4 synthesis**](final-strategies/round4/round4_synthesis.py): OPF and two-window fair value, with guarded, selective jump rides.

## How we worked

We leaned heavily on agentic workflows—arguably abused them. Our ML/AI + CompSci background made delegating implementation, analysis and experiment setup feel natural, even while the trading concepts were new. Deep research mode helped generate ideas; the simulator and saved experiment evidence were where those ideas had to survive.

We also built an **LLM wiki knowledge base in a separate private repository**. It brought explanations of quant concepts together in one place, helping us become less clueless as we learned. For some experiments, we supplied relevant wiki context to the LLMs so they could understand the concepts and navigate the research more effectively.

The agents still needed human direction. We manually inspected charts, checked where our strategies were losing or missing opportunities, and worked to understand what our models lacked. That analysis helped us decide which experiments were worth running next. Some teams were better at reading the market and diagnosing their weaknesses, but we still held our own and finished with a result we are proud of.

### From an idea to a measured candidate

Our experiment loop connected research, code, compute and manual inspection:

```mermaid
flowchart LR
    A[Research and chart analysis] --> B[Hypothesis and control]
    B --> C[Frozen candidate]
    C --> D[Parallel backtests on Barbora]
    D --> E[Statistics and dashboard]
    E --> F[Keep, reject or revise]
    F --> A
```

1. **Start with a mechanism.** An experiment recorded a hypothesis, why it should work, a baseline and an explicit control. For predictive ideas, the signal lab screened whether a feature added information after the spread and 5 ms execution delay before we built another strategy around it.
2. **Freeze what was measured.** Candidates captured source files, parameter settings, dataset hashes, seeds and the evaluation plan. Runs also recorded the environment and who ran them, including the agent model and reasoning effort. This let later agents inspect the actual attempt and its outcome.
3. **Fit and replay.** The evaluator fitted supported learned models on the allowed training intervals, then replayed their evaluation windows. Each fold started with a fresh strategy, account and orders; the market book was reconstructed from the tape history. Fixed-weight and refitted evaluations were tracked separately.
4. **Compare against the control.** Disabling a new component had to reproduce the baseline. The Round 3 workflow used paired statistics on blocks of candidate-minus-baseline PnL, with drawdown and inventory-penalty budgets, to screen apparent gains. Component ablations helped show which parts of a combination contributed.
5. **Inspect and record the decision.** We checked charts, fills, inventory and PnL attribution, then kept, rejected or revised the idea. Hypotheses, frozen sources, fit records, metrics, curves, failures and conclusions stayed in the experiment archive for the next human or agent to reuse.

We used both **grid search** and **Bayesian hyperparameter optimization**. The Round 4 search included Gaussian-process proposals using expected improvement, alongside constructive combinations and local parameter checks. The [experiment workflow](experiments/ITERATION.cs.md) describes the registration and comparison loop.

Evaluation evolved too. We experimented with full-dataset fitting, expanding walk-forward, rolling walk-forward and purged K-fold. The Round 3 default became five expanding walk-forward folds inside a locked training segment, with rolling windows and purged K-fold as supplementary diagnostics. Purged K-fold can train on later blocks, and replaying fit data is not an out-of-sample result. The clean Round 4 branch instead treated all public data as training data for ablations and parameter search. The [training guide](experiments/TRAINING.cs.md) explains the protocols and their limits.

### Running experiments at scale

Heavy experiment batches ran on the **Barbora supercomputer using 128 CPU cores**, with jobs managed through Slurm. A private HTTP runner accepted strategy files and experiment metadata, launched evaluations, and exposed progress and results to the team. Parallelism worked at two levels: multiple candidate evaluations could run together, and independent walk-forward folds could run in separate processes. Worker limits were configurable so the workload could be matched to the allocation.

We kept the Python reference simulator and **accelerated it with Cython**, compiling the models and exchange engine into native extensions, with C++ components for selected strategy callbacks. Submitted strategies remained standalone Python files. One [recorded Round 1 trend-follower benchmark](benchmarks/trend_follower.json) dropped from a median **19.30 s to 3.52 s end to end (about 5.5× faster)**, with matching replay results. Other strategy callbacks could have different speedups.

Compiled builds were cached by source and toolchain hashes, while the local evaluator could reuse verified feature-preparation and fit artifacts. Identical experiment variants could also reuse existing runs. These shortcuts reduced repeated work while preserving which code, data and fit produced each result.

### Reading results and choosing models

Our custom dashboard brought market behavior, fills, inventory and PnL together. It let us compare candidates, inspect separate fold curves and connect a result back to its hypothesis. PnL attribution helped us distinguish spread capture from inventory exposure and terminal valuation, rather than treating one aggregate score as the explanation.

For Round 4, we also used **Pareto selection** to compare profit, drawdown and inventory penalties together. We kept candidates offering different trade-offs between these objectives, then chose how much risk to take. The [recorded Pareto analysis](https://github.com/olexamatej/qminers-templated/blob/ca4e16b0128ff6506d5019f4e8c01a494744f460/PARETO.md) documents the measured frontier and component ablations.

![Our custom research dashboard](docs/images/research-dashboard.png)

The dashboard compares the real C003 residual candidate with its control across independent folds. We kept the original Czech UI.

### The biggest agent lesson

Round 3 exposed a failure mode we had not expected: architecture agents kept anchoring on existing, underperforming solutions. They could propose changes within the current design, but struggled to produce a different approach. More accumulated context did not automatically produce better ideas.

After Round 3, we started from a clean branch, leaving the stale implementation context behind. That worked well for the next round. Keeping a durable record of evidence was useful; carrying every old design assumption into every new attempt was less useful.

## Explore the repository

- **[Final strategies](final-strategies/README.md)** — the compact collection to start with.
- **[Experiment index](experiments/README.md)** — hypotheses, measured outcomes and retained failures.
- **[Development workflow](docs/hackathon-workflow.md)** — setup, strategy API, backtests, dashboard and submission tooling.
- **[Agent briefing](CORE-KNOWLEDGE-AGENTIC.md)** and **[AGENTS.md](AGENTS.md)** — the research contract we developed during the event.
- **[Remote runner](runner/README.md)** — fit modes and remote execution details.

For a local development environment:

```bash
uv sync
uv run --extra native python build_native.py
uv run --no-sync research-dashboard  # http://127.0.0.1:8051
```

The native simulator build requires C/C++ compilers. Dataset availability and the saved experiment records determine what you can reproduce; see the development workflow before running historical backtests. Most working research notes are in Czech, while this README provides an English entry point.
