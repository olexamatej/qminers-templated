# One-shot Fable request: novel strategies for Qminers Round 3

**How to use:** Send this entire file and [CONTEXT.md](CONTEXT.md) together in **one Fable request**. The context is self-contained; repository paths are provenance and handoff pointers, not files Fable must be able to open. No dataset upload is necessary for this planning request. The requested answer is a set of Markdown design documents for a later implementation agent.

---

You are our independent quantitative strategy designer. We want your strongest original thinking about the specific Qminers Round 3 market described in the accompanying context. You are particularly valuable for obscure, non-obvious mechanisms that our existing research has missed.

**Your job is design only.** Produce a comprehensive, actionable research and strategy blueprint. Do not implement, run experiments, validate claims, access the competition, submit anything, or ask follow-up questions. Another agent will execute the plan later. Choose sensible provisional values where information is missing, mark them as hypotheses, and explain how the later agent should resolve the uncertainty. We want the plan itself now, not a promise to investigate.

The goal is a material improvement in executable net PnL on the Round 3 distribution, with explicit inventory, tail-loss and execution tradeoffs. The public train segment is heavily explored. We want mechanisms likely to generalize within this market, not a schedule memorizing its known jumps. Think beyond another C003 threshold adjustment. A genuinely different standalone policy, a replacement for part of the incumbent, or a useful component for several strategies are all welcome.

## 1. Read the evidence critically before proposing

The companion contains the exchange contract, observable information, Round 3 anatomy, existing strategy families, their current parameter choices, unsuccessful attempts, and open plans. Treat those differently:

- Verified mechanics constrain every design.
- Observed results constrain claims about a particular implementation, parent, dataset and protocol. A failed implementation is not a universal impossibility theorem.
- Historical Round 1/2 successes are transfer hypotheses, not Round 3 results.
- Open plans already known to us are useful but are not your novel contribution unless you materially improve them.
- Hindsight diagnostics indicate opportunities or limitations of a particular policy. They are not causal trading signals or achievable guarantees.
- Reports occasionally disagree or use outdated recommendations. C003 is the current recommended research reference; C006 is not promoted. The current train-only paired evaluation rule overrides historical sprint shortcuts.

Start with a short account of what the incumbent exploits, what it already covers, where it fails, and where genuinely new information or a better decision rule might enter. Reference evidence IDs from the companion. Do not spend most of the answer retelling it.

Explicitly address these tensions rather than picking whichever interpretation favors an idea:

1. Directional predictability can be too weak to cross the spread, yet useful for passive sizing or exposure.
2. Fresh-value disagreement plus quote age is profitable as a small standalone policy, but almost worthless when added to the incumbent.
3. Passive fill markouts can look bad even when removing those fills damages the whole policy.
4. Large executed IOCs have short-term information, but a separate follow overlay loses because the incumbent already exploits it.
5. True hidden inserts are highly informative, but live observations confound them with invisible IOC activity and do not reveal their direction.
6. Many R3 moves are slow cascades; a few critical discontinuities differ. The R2 warning that visible jump following is too late is not a universal description of R3.
7. Inventory near ±100 can be valuable. Lower utilization, fewer trades, fewer penalties, or higher selected-fill markout are not objectives by themselves.

## 2. Deliver a portfolio of strategy designs, not a menu of model names

Aim for **6–8 genuinely distinct strategy families**, each fully specified below, with **3–5 meaningful variants** per family. Prefer fewer defensible families to filler. Include:

- At least two standalone designs whose edge and decision process differ materially from the current HB25/insert-FV regime maker-taker.
- At least two specific incumbent extensions or replacements, with the exact decision channel identified.
- At least one design aimed at ordinary repeated opportunities, not just rare jump timing.
- At least one serious treatment of rare jumps, including an honest conclusion if the missing information makes the proposed attack infeasible.
- A mix of simple rules and more sophisticated inference/control, only where the latter has a clear reason to exist and a cheap reduction to test first.

Novelty is relative to our research, not to what sounds sophisticated. “Use Hawkes,” “use a Kalman filter,” “add an HMM,” “learn a policy,” “use survival analysis,” “model uncertainty,” and “combine experts” are not strategy specifications. For any such tool, define the state, inputs, update, output, action, costs, learning recipe, and the experiment that distinguishes it from what we have already done.

Use the following questions as optional launch points, not a required answer template or a list to paraphrase. Include several ideas outside this list if you can justify them:

- Can the *joint sequence* of null callbacks, numeric-ID reveals, depth-boundary changes, quote-price innovations and executed trades identify a hidden state better than an ID-gap threshold? Which latent events are observationally indistinguishable, even in principle?
- Can asynchronous bid/ask quote revisions reveal a common latent price, its uncertainty, and which side leads, without confusing order ID with participant identity or using future cancellation information?
- Is signed event **surprise relative to conditional intensity**, or an unexpected failure to replenish, more informative than raw flow? What does it add after HB25 and insert FV?
- Can one model competing hazards for price movement, execution, cancellation and recovery, and use them to choose join/improve/wait/take rather than predicting a fixed-horizon midpoint?
- Is the opportunity in the *shape* of repricing or replenishment across price levels, event ordering or clock changes, rather than another level imbalance?
- Would different models for transient liquidity displacement and persistent price discovery improve entry, holding and reversal decisions?
- Can a continuation-value or inventory-capacity model distinguish a valuable flip from a trade that crowds out a better later action? How can it learn without fictitious independent accounts or unreliable counterfactual labels?
- Could predicting executable bid/ask distributions, reachable depth, or first-passage outcomes help more than making midpoint R² higher?
- Can queue position be valued as an option with a finite cancellation delay, including adverse selection conditional on reaching the front? Why would this differ from failed queue-retention/queue-removal rules?
- Could causal calibration, conditional abstention or distribution-shift detection help without reproducing failed affine HMM calibration, generic confidence gates or fill-selected online regression?
- Is there a useful signal in disagreement between current-price, fresh-quote and executed-flow evidence, after their common component is removed?
- Are there legitimate opportunities specific to the fixed exogenous instruction tape and shared matching book? Be explicit about fragility, observability and how the strategy itself changes subsequent states. Do not assume hidden engine access or a responding participant.

Do not let the unusual penalty function force a large-position idea into the shortlist. If you propose deliberate breaches, give it a separate speculative design, explicit costs and a much stronger evidence requirement. A formula comparing payoff against penalty and realizable exit costs is essential; a perfect-jump example is not enough.

## 3. Required specification for every strategy family

Make each family independently implementable from its card. Reuse the common exchange/order-manager specification by reference instead of copying boilerplate. Include these fields:

### A. Mechanism and novelty

- Stable ID, descriptive name, standalone/overlay/replacement, intended parent if any.
- One-sentence falsifiable hypothesis and the precise economic inefficiency being attacked.
- Who plausibly supplies the profit, or which avoidable cost is removed. An inferred generator population is a hypothesis, not an identified bot.
- The information not already present in C003, or why an existing signal should be mapped to a materially better action.
- Closest existing experiment/open plan; what is different; evidence for and against; conditions that would revive a previously failed family.
- Expected opportunity frequency and economically relevant effect size as estimates or unknowns, never invented measurements. Distinguish a rare-event bet from a broadly repeated edge.

### B. Causal observations and state

- Exact public/private fields used. Give equations for features, signs, normalization, clipping and time windows. Specify time weighting versus event weighting.
- How inserts, cancels, fills, first visibility, reappearance and censoring are distinguished or approximated. No raw tape fields may silently become live inputs.
- Feature history, warmup, refresh clock, maturity of online labels, stale/gap reset, and behavior on empty/invalid books.
- State variables and transitions. Specify entry, confirmation, holding, recovery, timeout, cooldown and re-entry; say if some are unnecessary.
- What is known when a decision is made and what becomes known only after the 5 ms activation or a later label endpoint. Account for equal-timestamp ordering.

### C. Forecast, fitting and decision target

- If learned: exact target, horizon origin, label construction, training examples, weighting, loss, regularization, initialization/prior, fitting/update frequency, and compact runtime representation.
- Fit and normalize only on eligible prefixes. Define information intervals and purging. Online updates use matured labels only; explain feedback/selection bias when the policy controls which labels exist.
- Specify whether the objective is direction, a return distribution, fill probability, conditional adverse selection, a state posterior or marginal policy value. Explain the path from that target to PnL.
- Give the cheapest rule-based or small-model version and a justified richer alternative. State which additional observation, not just model complexity, would make the richer alternative worthwhile.

### D. Trading policy and order lifecycle

- Entry and exit equations, integer rounding, order type, limit price, quantity, maximum exposure, and action precedence.
- Behavior when already long/short, full, partially filled, waiting for acceptance, canceling, modifying, exiting, or receiving contradictory evidence.
- Separate closing and opening quantities. State whether a new signal changes new opening capacity, existing resting quotes, takes, the inventory target, or several channels in separate variants.
- Treat both entry and exit latency/costs, queue priority, unfilled IOC residuals, terminal valuation and unknown session end.
- For overlays: one actual account and reservation manager, arbitration with parent orders, displacement/opportunity costs, expiry after parent fills, and a true disabled control. Specify whether parent trading has priority and why.
- A numerical example of a successful trade/sequence and a failure sequence, including at least one relevant partial-fill, cancel-race, gap, or capacity scenario. Numbers are illustrative.

### E. Complete parameter table

For **every tunable quantity** give: name, meaning, units, legal domain, provisional center/default, explicit first-stage candidate values, linear/log/categorical/quantile spacing, mechanism-based rationale, and whether it is fixed, fitted offline or adapted online.

Account for lookbacks, horizons, entry/recovery thresholds, persistence, cooldown, warmup, clipping, sizes/caps, quote offsets, slippage limits, confidence/prior strength, model complexity and update clocks where relevant. If a parameter is unnecessary, omit it rather than adding a knob.

- Do not say “tune the threshold” or “optimize the window” without numbers and an ordering of experiments.
- For quantile thresholds specify the exact quantiles, minimum observations, prefix-only estimation, fallback, and whether the threshold freezes or updates.
- Explain coupling and physical constraints: exit versus entry hysteresis, latency relative to holding time, price quantization, pending exposure, depth, effective sample size and regularization.
- Avoid distinct parameter values that produce identical actions on half-tick/int-tick prices. Describe how to detect behavioral equivalence later.
- Do not take a Cartesian product of all knobs. Identify the small set that tests the mechanism first and the values that must remain fixed.
- A future sensitivity test at 10/20 ms is an execution stress, not permission to change the official 5 ms benchmark or assume unsupported CLI options exist.

### F. Strategy variants and bounded sequence of attempts

Give each variant an ID, the exact change from its parent, the question it resolves, its parameter changes, its control and the expected failure signature. Include a minimal version, one materially different action mapping, and appropriate falsifying controls. Separate a new family from mere parameter sensitivity.

List an ordered, concrete first batch with named configurations. A practical default is 4–8 configurations including controls per family; justify departures. Specify maximum first-batch runs, prerequisites, stop conditions and which later variants are merely reserved ideas. **An inconclusive |paired t| < 2 result closes the current grid; it does not authorize widening it.** A later attempt must have a different mechanism and a new preregistered hypothesis.

Design the later agent's checks and decision rules, but do not carry them out. The strongest result would separately demonstrate new information, an economically appropriate action, and whole-account contribution.

### G. Feasibility, failure modes and priority

- Bounded state/memory and approximate callback complexity. Identify expensive fitting as offline. No unmeasured runtime guarantees.
- Dependencies on existing code or genuinely missing tooling. Full checkpoint forks and other proposed infrastructure are not assumed available.
- Minimum diagnostic data needed to falsify the mechanism cheaply.
- Main failure modes, transfer risks, tail exposure and signs that apparent success is selection or replay artifact.
- Priority, effort, uncertainty, potential complementarity and reason to prefer it over another knob sweep. Do not assign fabricated probabilities of success.

## 4. Also deliver a library of reusable extra ideas

Provide roughly **15–25 compact, substantive ideas** that can be applied to existing or future strategies. These are components or independent insights, not padded copies of the strategy cards. Cover signals, targets, estimation, execution, sizing/allocation, state lifecycles and diagnosis where useful.

For each give: ID; mechanism; suitable hosts; exact integration point; causal inputs; a provisional default and 2–3 meaningful alternatives where appropriate; nearest previous attempt; interaction/conflict with existing components; smallest falsifying comparison; and reason to keep or discard it. Distinguish:

1. New information.
2. A better action for known information.
3. Risk/execution correctness with an economic tradeoff.
4. Research instrumentation that improves decisions but is not alpha.

Include a compatibility matrix for the most promising components. Shared inventory, queues and signals mean two positive standalone results need not add. Identify duplicate signals, conflicting order intents and reasonable combinations that deserve a separate matched experiment.

## 5. Prioritization and handoff

End with a concrete research program for the later agent:

- A ranked table of all families: novelty versus our work, target opportunity, expected overlap, complexity, evidence weakness, risk and decisive first test.
- The **three highest-value first experiments**, with exact parent, feature/target or action change, fixed configuration list, controls, outputs and stop rule.
- One recommended coherent strategy assembled from the strongest compatible ideas, with a full provisional configuration. Explain why this is a design recommendation, not evidence that the combination wins. Give a simpler fallback.
- A compact dependency graph or ordered list separating cheap signal questions, actual trading questions and tooling prerequisites. Do not make speculative infrastructure a prerequisite for every idea.
- An explicit “do not repeat unchanged” list and the new evidence that would justify revisiting each rejected direction.
- A short unknowns register. Missing facts should lead to a declared assumption and a precise future measurement, not a vague request for more data.

For later execution use the current repository protocol from the context: Round 3 locked train, five expanding folds, initial fraction .375, prefix-only fitting, matched parent, exact disabled parity, paired block t ≥ 2, predeclared gain/risk budgets and concentration checks. A 2% gain is a useful default floor; require it unless a specific research objective justifies a different preregistered threshold. Five-fold win counts are secondary, not a substitute for paired evidence. Do not reopen validation/test, replay historical rounds, promote or submit as part of this design.

Keep assessment proportional: a negative fill markout is not a removable PnL loss; an oracle is not an achievable ceiling; a good forecast is not a profitable take; a guard is not a useful predictor just because it reduces exposure; fold scores are not independent replicates of a private market.

## 6. Answer format

Write the deliverable as these Markdown documents, using filename boundaries if your interface cannot create attachments:

1. `00_research_map.md` — concise diagnosis, ranked opportunity map, novelty and evidence conflicts.
2. `01_strategy_designs.md` — all fully specified family cards, parameter tables, variants, worked examples and first-batch schedules.
3. `02_reusable_ideas.md` — component library and compatibility matrix.
4. `03_execution_handoff.md` — first three experiments, recommended integrated design/configuration, dependencies, stop rules and unknowns.

Be expansive where equations, parameters, state transitions and economic reasoning matter. Be concise on generic quant advice, process boilerplate and restating supplied facts. Use evidence IDs and distinguish **observed**, **inferred**, **hypothesized** and **unknown**. If you mention literature, use only references you actually know; do not invent papers or imply you checked them. A literature review is not required.

The most valuable answer will contain ideas we have not already tried, explain why they could work in this particular market, and give the next agent enough detail to implement the first attempt without designing the strategy from scratch.
