Qminers Algo Trade Arena: Microstructure Strategy Selection, Execution Architecture, and Validation Playbook1. Executive Recommendation and Ranked Strategy ComparisonTo maximize expected standardized private-round PnL across the four weighted competition rounds (0.8 * z1 + 1.0 * z2 + 1.0 * z3 + 1.2 * z4), your team should build Candidate 1: Queue-Aware Alpha-Skewed Passive Market Making with Cost-Gated IOC Inventory Relief (QAS-MM) as your primary strategy. In the local Qminers Arena simulator (revision d489cd6152e4f4fc395faef66dcad295ed887d8b, verified November 7, 2026), trades incur zero exchange fees, price-time/FIFO priority governs resting orders, and terminal inventory is valued via an executable sweep of resting market orders rather than midpoint mark-to-market. Consequently, pure directional takers pay the full bid-ask spread plus 5 ms latency slippage on entry and pay the book-sweep spread again on exit or terminal markout. Passive market making turns this structural friction from a cost into a revenue stream, provided the strategy solves three survival problems: adverse selection by toxic flow, FIFO queue loss from over-quoting, and the 10,000 monetary-units-per-second penalty cliff outside ±100 lots of inventory.Our recommended architecture separates predictive alpha, queue-preserving execution, and inventory risk control into three modular layers inside a single O(1) event-driven BaseStrategy subclass. First, we filter public snapshots strictly to owner == 'market' to compute an exogenous short-horizon fair value combining Stoikov's volume-weighted microprice, Cont–Kukanov–Stoikov Level-1 Order Flow Imbalance (OFI), and exponentially decayed signed trade flow (Trade.book_side). Second, we translate our signed inventory (plus conservative in-flight order reservations) into a piecewise-linear reservation-price skew that aggressively sheds inventory above ±50 lots and triggers cost-gated Immediate-Or-Cancel (IOC) relief orders if inventory reaches ±78 lots, keeping worst-case exposure inside ±90 lots and away from the ±100 penalty cliff. Third, we protect FIFO queue priority by never canceling and replacing a resting order for sub-tick fair-value jitter; we cancel only when our integer target price shifts beyond a hysteresis threshold or when immediate adverse selection risk exceeds a queue-shield threshold, and we use modify_order(order_id, new_quantity) to downsize exposure in place without losing FIFO rank.We do not claim pre-existing profitability on the bundled 2,000,000-row dataset (data/sample.csv.gz, SHA-256 adc91a0e8d02003c421f26b215069a7893f355d5ffc37a408ee6fcee31688b7f), as no strategy tuning has been executed on it and its provenance (synthetic vs. recorded market data) remains unresolved. Instead, our engineering plan pairs QAS-MM with two mandatory fallbacks—a Pure Inventory-Skewed Symmetric Passive Maker (Fallback A: PIS-MM) and a Cost-Gated Aggressive IOC Sniper (Fallback B: CG-IOC)—governed by quantitative falsification gates during the first 120 minutes of Round 1.Rank & RoleStrategy CandidateCore Economic MechanismPrivate-Data RobustnessImplementation EffortEstimated Runtime (2M rows)Parameter SensitivityTime to Evidence1 (Primary)QAS-MM (Queue-Aware Alpha-Skewed Maker + IOC Relief)Captures bid-ask spread passively; dodges toxic sweeps via L1 OFI/microprice; preserves FIFO via hysteresis and modify_order; caps tail risk via piecewise skew and emergency IOC relief.High (structural spread capture + hard inventory bounds survive moderate regime shifts).Medium (~300 lines of pure Python; requires reconciled order state machine).Fast (target <45 s in pure Python O(1) per callback vs. 15-min limit).Low–Medium (6 core parameters; piecewise inventory bounds are anchored by Arena rules).60–90 min (Baseline + 3 incremental ablations).2 (Fallback A)PIS-MM (Pure Inventory-Skewed Symmetric Maker)Quotes best bid/ask around raw exogenous midpoint shifted solely by inventory skew and spread-width filter; zero predictive alpha weights.Medium–High (succeeds in mean-reverting or range-bound books; vulnerable to prolonged one-way trends).Low (~180 lines; identical lifecycle engine to QAS-MM with alpha weights set to zero).Very Fast (target <25 s).Very Low (3 parameters: base half-spread, skew slope, order size).30–45 min (Immediate baseline test).3 (Fallback B)CG-IOC (Cost-Gated Aggressive IOC Sniper)Fires small IOC orders only when composite OFI + trade-flow impulse exceeds half-spread + 5 ms latency decay + sweep markout cost.Medium (thrives in high-volatility momentum regimes where passive makers suffer heavy adverse selection).Low (~150 lines; tracks in-flight IOCs and inventory with repaired lifecycle).Very Fast (target <20 s).High (entry threshold must tightly match regime volatility and spread).45–60 min (Requires fixing trend_follower bug first).4 (Overlay)MLOFI-Ridge (Multi-Level OFI Regularized Linear Predictor)Fits offline ridge regression on L1–L5 MLOFI, queue imbalance, and trade flow to predict post-latency executable price changes.Medium (adds value if deeper book levels carry signal; risks overfitting if tick density shifts across rounds).Medium–High (offline walk-forward fitting script + hardcoded float weights in strategy).Fast (target <50 s using scalar dot products; avoid per-event numpy overhead).Medium (regularization penalty and horizon selection).90–120 min (Only after QAS-MM execution is verified).5 (Defer)GLFT-ODE (Guéant–Lehalle–Fernandez-Tapia ODE Quoter)Solves coupled linear ODEs parameterized by Poisson fill intensity $\lambda(\delta) = A \exp(-k\delta)$ and Brownian volatility $\sigma$.Low (continuous quote offsets round to the same integer ticks; $A, k$ calibration breaks across regimes).High (intensity calibration + ODE grid evaluation).Medium (target <90 s).Very High ($A$ and $k$ estimates are unstable on discrete ticks).>150 min (Low return per engineering hour).6 (Reject)Complex ML (scikit-learn Trees / MLP per Callback)Non-linear classification of future mid-price moves from flattened 20-tick snapshot vectors.Very Low (severe non-stationarity across private rounds; ignores queue position).High (feature engineering + model serialization inside ≤1 MiB file).High Risk of Timeout (per-callback .predict() over 2M events threatens 15-min CPU limit).Extreme (hyperparameters and feature scaling drift).>180 min (Do not build).Strategic Decisions: Build Order, Combinations, and Promotion GatesWhat to Build First (Minutes 0–60): Build the unified BaseStrategy order-lifecycle and accounting engine with alpha weights set to zero (Fallback A: PIS-MM) alongside a standalone repaired version of Fallback B: CG-IOC. Because QAS-MM is a strict superset of Fallback A, writing the state-reconciled lifecycle engine first delivers both our primary execution chassis and our safest passive fallback simultaneously.What to Defer (Until Round 2 or Proven Alpha): Defer multi-level OFI beyond Level 1 (Candidate 4), online volatility regime switching, and continuous-time GLFT exponential intensity calibrators (Candidate 5). Do not build per-callback scikit-learn tree or neural network inference (Candidate 6).Which Components Combine Safely: Passive alpha-skewed quoting (QAS-MM) and cost-gated aggressive taking (CG-IOC) combine safely within a single strategy only when they share a unified inventory and in-flight reservation ledger and operate in non-overlapping signal regimes: passive quoting when the expected price move is smaller than the spread, and canceling passive quotes to fire an IOC only when net expected edge exceeds the full spread plus a latency safety buffer (or when inventory reaches ±78 lots).When to Stop Investing in a Candidate (Hard Kill Criteria): Abandon passive market making (Candidates 1 and 2) for a given round if, after enabling L1 OFI/microprice alpha and queue-shield cancellation, post-fill markout at +100 ms and +1 s remains more negative than -0.65 times the average spread across all validation blocks, indicating persistent toxic sweeps in a one-way trending tape. Immediately pivot to Fallback B (CG-IOC) for that round. Conversely, abandon standalone aggressive taking if gross post-trade price movement at +1 s fails to exceed the effective half-spread paid on at least 55% of matched volume.Evidence Required to Promote Complexity: Promote from Fallback A (PIS-MM) to Primary (QAS-MM) only when ablation demonstrates that adding the microprice/OFI fair-value shift improves validation block PnL and reduces 250 ms and 1 s post-fill adverse selection without cutting matched volume by more than 40%. Promote from heuristic QAS-MM weights to offline-calibrated MLOFI-Ridge (Candidate 4) only if walk-forward out-of-sample $R^2$ on post-latency (+5 ms to +250 ms) executable price changes is strictly positive across every chronological validation sub-block and increases simulated net PnL by at least 15%.2. Consequential Properties of the Arena EnvironmentDesigning a competitive algorithm requires distinguishing three layers of knowledge: verified local simulator code (simulator/simulator.py, models.py, main.py), official organizer statements (Getting Started PDF SHA-256 e0c14537..., Dashboard Info), and unresolved empirical questions regarding the private evaluation tapes. While the PDF (p. 5) states that the local simulator is identical to the scoring simulator, equivalence with the currently deployed server has not been independently verified, and the Dashboard Info scoring rules were transcribed from user-supplied text on November 7, 2026.2.1 Exogenous Instruction Tape vs. Endogenous Shared Order BookThe simulator streams a chronological CSV of external Insert and Cancel instructions (Time,Operation,OrderId,Side,Volume,Price,Lifespan). While the future external instruction stream is fixed and never reacts to our actions, the order book itself is shared and stateful. When our strategy consumes resting market liquidity via an IOC or crossing limit order, those market orders are permanently removed from the book and cannot match subsequent opposite-side market orders. Conversely, when our passive limit order fills against an incoming market taker, we absorb volume that would otherwise have consumed resting market orders behind us in the FIFO queue or at deeper price levels.This hybrid architecture creates a sharp divide between legitimate simulator opportunities and unsupported real-market or replay assumptions:Legitimate Opportunities: In live electronic markets, placing a resting order at the best bid often causes competing high-frequency market makers to penny-jump or fade their quotes. Here, external instructions never penny-jump in reaction to our resting orders. Moreover, when our strategy acts as a taker, the matching engine skips our own resting opposite-side orders—self-trading never occurs—even though our resting orders remain visible in the public snapshot (owner == 'user').Unsupported Assumptions & Replay Distortions: First, OrderId is merely an order identifier string, not a trader identity, and the anonymized instrument has no fundamental news feed or cross-asset anchor. Second, if a strategy submits large aggressive or passive orders (e.g., 200+ lots) that wipe out whole price levels, it permanently shifts the shared book's best bid and ask away from the price levels where future exogenous Insert rows are scripted to arrive. That book distortion can manufacture artificial spread capture on one specific tape that fails on private evaluation tapes. Keeping order sizes small (5 to 20 lots, a small fraction of top-of-book depth) preserves book fidelity and controls inventory risk.2.2 The 20-Tick Order-Level Snapshot and Dual-Feed PolarityUnlike aggregated L2 market data feeds, on_order_book_change(snapshot, trades) delivers individual resting BookOrderView objects (order_id, side, price, quantity, owner) sorted best-price-first and FIFO within each price level, truncated to prices at a distance strictly less than 20 ticks from that side's best price (e.g., if the best bid is 10000, visible bids cover 10000 down to 9981, excluding 9980).This exact observability structure drives four design rules. First, because every visible resting order is exposed in exact FIFO order with its order_id and owner ('market' vs. 'user'), we do not need probabilistic approximations (such as the uniform cancellation assumption in Moallemi & Yuan, 2016) to estimate our queue position; summing quantity for market orders ahead of and behind our order_id at the same price gives our exact queue rank at every callback. Second, because our own resting orders (owner == 'user') appear in snapshot.bids and snapshot.asks and can even set the public best bid or ask, computing Queue Imbalance (QI), microprice, or OFI on unfiltered snapshots will contaminate our alpha signal with our own quotes; every book feature must filter strictly for o.owner == 'market'. Third, when the best bid or ask moves, resting orders near the edge of the 20-tick window drop out of the snapshot without being canceled or filled, so multi-level OFI calculations must never treat boundary truncation at 20 ticks as an order cancellation. Fourth, in the public trades list, Trade.book_side identifies the passive maker's side, not the aggressor's side: book_side == 'ask' means an aggressive buy lifted the ask, whereas book_side == 'bid' means an aggressive sell hit the bid (corresponding to taker_side == 'B' and 'A' respectively in exported trades.csv).2.3 The 5 ms Latency Window, Event Loop Ordering, and modify_orderEvery send_order, cancel_order, and modify_order call incurs 5,000 microseconds (5 ms) of latency. Verified inspection of simulator/simulator.py establishes the exact sequence executed at each market CSV row at timestamp $T$:Pending user actions with ready_at_us <= T are selected, sorted by ready_at_us (preserving insertion order for ties), and executed against the order book state preceding the market row at $T$.For each activating user action, simulation time advances to max(current_ts_us, ready_at_us), accruing inventory penalties and 1-second PnL samples during the advance. Private callbacks (on_private_order_update) run synchronously during matching and carry the ready time (ready_at_us), not the later market row timestamp $T$ (e.g., an order sent at 0 ms with the next market row at 6 ms triggers ACCEPTED/fill private events stamped at 5 ms, followed by the public callback at 6 ms).Simulation time advances to $T$, and the market Insert or Cancel row is processed, generating trades and synchronous private callbacks stamped at $T$.on_order_book_change(snapshot, trades) is called at $T$.Because cancellation is not immediate, an incoming market sweep during the 5 ms window after cancel_order(order_id) is called can still fill our resting order, causing the pending cancel to return OrderStatus.REJECTED at t + 5 ms. Furthermore, actions created inside on_private_order_update enter the pending queue for a later activation pass and do not execute recursively within the current batch. Crucially, modify_order(order_id, new_quantity) allows a strategy to reduce a resting order's quantity (0 < new_quantity < current_remaining) after 5 ms while preserving its exact FIFO queue priority, whereas price changes or quantity increases require cancel-and-replace.2.4 Inventory Cliff (±100), Potential Position Check (±1000), and Sweep MarkoutThe simulator enforces two distinct inventory checks and an executable book-sweep valuation rule:The ±100 Penalty Cliff: Signed inventory $I(t) \in [-100, +100]$ incurs no penalty. Outside that band, a continuous penalty of 10,000 monetary units per second accrues:$$\text{Penalty} = 10000 \int_{0}^{T_{\text{end}}} \mathbb{I}\left(|I(t)| > 100\right) \, dt$$Spending even 0.5 seconds at an inventory of 101 lots costs 5,000 monetary units, which can erase an entire session's spread capture. Thus, ±100 is an existential boundary; our strategy enforces an internal hard reservation cap at ±90 lots and begins emergency IOC relief at ±78 lots.The ±1000 Acceptance Check: At order activation (t + 5 ms), the simulator rejects a new order of size $q$ and side $s \in \{+1, -1\}$ if $|I + s \cdot (R_{\text{side}} + q)| > 1000$, where $R_{\text{side}}$ is currently resting quantity on that side (excluding other unactivated actions still in flight). Note that SimulationConfig() defaults in direct Python imports do not configure position limits or penalties—only the CLI (simulator/main.py) injects 100 / 1000 / 10,000.Executable Book-Sweep Markout & EOF Pass: At any evaluation point, PnL = cash + markout(inventory) - penalty, where long inventory ($I > 0$) is valued by sweeping resting market bids (owner == 'market') from the best price downward (including prices beyond the 20-tick public cutoff), and short inventory ($I < 0$) is swept against resting market asks upward. As shown on PDF p. 36, buying 30 lots at 10001 (cash = -300,030) when resting market bids are 12@10000, 10@9999, and 8@9998 (markout = +299,974) produces an immediate PnL of -56 before any price move. Finally, after the last CSV row, the simulator runs one final activation pass over all pending user actions (including those with ready_at_us after the last market timestamp), updating fills, cash, and inventory before recording terminal PnL at the last market row's timestamp in pnl.csv.3. Candidate Strategy Research and Microstructure CritiqueWe evaluate seven candidate mechanisms against the Qminers simulator contract, comparing classical continuous-time control frameworks with discrete-tick empirical alternatives.3.1 Inventory-Controlled Passive Market Making (Classical AS/GLFT vs. Piecewise Skew)Classical market-making models earn the bid-ask spread via resting limit orders while shifting quotes away from accumulated inventory to induce mean reversion in position $I(t)$. Avellaneda & Stoikov (2008) derive an indifference/reservation price $r(s, q, t) = s - q \gamma \sigma^2 (T - t)$ and optimal quote half-spreads under exponential utility, assuming mid-price $S_t$ follows an arithmetic Brownian motion, order fills follow a memoryless Poisson intensity $\lambda(\delta) = A \exp(-k\delta)$ as a function of quote distance $\delta$ from mid, resting orders have no FIFO queue state, and terminal inventory $q_T$ is liquidated frictionlessly at the midpoint $S_T$. Guéant, Lehalle, & Fernandez-Tapia (2013) (GLFT) remove the $(T-t)$ horizon dependence by solving a linear system of ODEs $\dot{v}_q(t) = \alpha q^2 v_q(t) - \eta (v_{q-1}(t) + v_{q+1}(t))$ with hard inventory bounds $\pm Q$.In the Qminers Arena, four assumptions of AS and GLFT break down:Prices lie on a discrete integer tick grid (e.g., 9963 to 10026 ticks in the bundled sample), where continuous quote shifts of 0.15 ticks vanish under integer rounding unless accumulated across discrete tick thresholds.Execution is governed by FIFO queues (BookOrderView), not memoryless Poisson intensities $\lambda(\delta)$: canceling an order to shift it by 1 tick sacrifices all accumulated queue priority.Inventory cost is not smooth quadratic variance ($\gamma \sigma^2 q^2$); holding penalty is zero inside [-100, +100] and jumps to a 10,000/s step cliff outside ±100.Terminal valuation sweeps the executable market book across price levels rather than liquidating at the midpoint $q_T S_T$.Therefore, rather than calibrating unstable $A$ and $k$ exponential fill-intensity parameters for GLFT ODEs, we replace the continuous-time variance term with an empirical piecewise-linear reservation skew $\Delta_{\text{inv}}(I_{\text{eff}})$ in ticks: a gentle slope $k_1$ inside [-50, +50] lots to harvest spread without over-hedging, a steep slope $k_2 \ge 4 k_1$ plus order-size tapering between ±50 and ±78 lots, and a hard quote halt on the accumulating side plus cost-gated IOC relief at ±78 lots.Required Observable Inputs: Exogenous (owner == 'market') best bid $P_b$, best ask $P_a$, signed inventory $I$, and pending in-flight order quantities.Expected Horizon: 100 ms to 30 seconds per inventory round-trip.Execution Costs & Failure Regimes: Main costs are adverse selection on toxic sweeps and terminal book-sweep markout. Fails in persistent one-way trends if quotes are not shifted by a short-horizon flow signal.Falsification Experiment: Run Experiment E2 (Fallback A: PIS-MM) on the chronological validation split; if net PnL is negative and 1-second post-fill markout is worse than -0.5 times the spread across base half-spreads $h_{\min} \in \{0.5, 1.0, 1.5\}$ ticks, pure symmetric making without directional alpha is falsified.3.2 Queue Imbalance (QI), Microprice, Book OFI, and Signed Trade FlowShort-horizon order book signals exploit temporary supply-demand imbalances at the top of the book to forecast executable price movements over 5 ms to 1,000 ms:Queue Imbalance & Microprice: Gould & Bonart (2016) show that Level-1 queue imbalance $QI = (Q_b - Q_a)/(Q_b + Q_a)$ has a statistically significant relationship with the sign of the next mid-price move, particularly in large-tick instruments. Stoikov (2018) demonstrates that the microprice—a mid-price adjusted for bid-ask spread and volume imbalance, whose first-order volume-weighted form is $P_{\text{micro}} = P_{\text{mid}} + \frac{S}{2} QI$—is empirically a better short-term price predictor than the raw midpoint.Order Flow Imbalance (OFI): Cont, Kukanov, & Stoikov (2014) show that over short intervals, price changes $\Delta P_k$ are linearly related to the net flow of liquidity additions and removals at the best quotes:$$e_n = \mathbb{I}_{\{P_{b,n} \ge P_{b,n-1}\}} q_{b,n} - \mathbb{I}_{\{P_{b,n} \le P_{b,n-1}\}} q_{b,n-1} - \mathbb{I}_{\{P_{a,n} \le P_{a,n-1}\}} q_{a,n} + \mathbb{I}_{\{P_{a,n} \ge P_{a,n-1}\}} q_{a,n-1}$$with price impact $\Delta P_k = \beta \, \text{OFI}_k + \epsilon_k$, where the impact slope $\beta \propto 1 / D^{\lambda}$ is inversely proportional to top-of-book market depth $D$.Multi-Level OFI (MLOFI) & Signed Trade Flow (TI): Xu, Gould, & Howison (2019/2020) extend OFI across the top $M$ populated price levels ($\text{MLOFI}_m$), finding that deeper levels improve out-of-sample $R^2$. Cont et al. (2014) also analyze Trade Imbalance $\text{TI}_k = M_{b,k} - M_{s,k}$; while noisier than total OFI alone because it omits limit order insertions and cancellations, bursts of aggressive trades (Trade.book_side) provide a direct measure of urgent liquidity consumption.In the Arena, all three signals must be computed exclusively on exogenous market orders (owner == 'market' and taker_owner == 'market') and normalized by rolling top-of-book depth $\bar{D}_t$ so that parameter weights remain stable if depth changes across private rounds. Because every order action incurs a 5 ms delay, these signals must be evaluated strictly on the post-latency window $[t + 5\text{ ms}, t + 5\text{ ms} + \Delta \tau]$.Failure Regimes: High cancellation/spoofing activity (932,468 cancels vs. 1,067,532 inserts in sample.csv.gz) where flickering limit orders distort static $QI$.Falsification Experiment: Measure out-of-sample correlation $\text{Corr}(\hat{\alpha}_t, P_{\text{mid}}(t + 5\text{ ms} + \Delta \tau) - P_{\text{mid}}(t + 5\text{ ms}))$ for $\Delta \tau \in \{10\text{ ms}, 50\text{ ms}, 250\text{ ms}, 1\text{ s}\}$ on the training tape; drop any feature whose post-latency correlation switches sign or fails to improve passive post-fill markout in Experiments E3 and E4.3.3 Short-Horizon Momentum vs. Mean ReversionPositive autocorrelation in order flow (child orders of larger execution programs) drives short-horizon momentum in OFI and signed trades over tens to hundreds of milliseconds, whereas liquidity replenishment after uninformed market orders drives short-horizon price mean reversion over 1 to 30 seconds when deeper queues remain intact. Rather than betting on standalone price-return momentum or mean reversion with crossing market orders, QAS-MM uses short-horizon OFI and trade-flow momentum to shift the fair value $\hat{P}_{\text{fair}}$ (pulling passive quotes out of the way of incoming sweeps) while using passive inventory skew to harvest price mean reversion across round-trip fills. This separation is falsified if conditional post-sweep returns show continuation without liquidity replenishment over multi-second horizons (tested in Experiment E3 vs. E6).3.4 Queue-Aware Quote Placement, Persistence, and CancellationIn a FIFO limit order book, an order's expected value depends strongly on its queue position. Moallemi & Yuan (2016), Lehalle & Mounjid (2017), and Ayyar (2026) show that orders near the front of the queue execute against small, benign noise trades with shorter waiting times, whereas orders at the back of a large queue execute only when a large sweep clears the entire price level—exposing back-of-queue fills to severe adverse selection ("depth as a shield" vs. "toxic priority").Because the Arena exposes exact BookOrderView queues, we implement three concrete queue-management mechanisms:Hysteresis / Anti-Jitter Persistence: Never cancel a resting order at price $P_{\text{rest}}$ unless the continuous pre-rounded quote target drifts away from $P_{\text{rest}}$ by more than $0.5 + h_{\text{persist}}$ ticks (with $h_{\text{persist}} \in [0.20, 0.35]$), preventing sub-tick alpha jitter from throwing away FIFO priority.Queue-Shield Toxicity Cancellation: Track the exact exogenous market volume ahead of our order ($Q_{\text{ahead}}$) at the same price level. If our order is exposed near the front of the queue ($Q_{\text{ahead}} < Q_{\text{shield}}$, e.g., 25 lots) and composite alpha $\hat{\alpha}_t$ turns sharply against our side ($\hat{\alpha}_t < -\theta_{\text{tox}}$ for a resting bid, or $\hat{\alpha}_t > +\theta_{\text{tox}}$ for a resting ask), issue an immediate cancel_order(order_id) to escape an imminent sweep. Conversely, if $Q_{\text{ahead}}$ is deep, preserve the queue slot through minor alpha fluctuations.FIFO-Preserving Downsizing via modify_order: When accumulated inventory lowers our desired order size $q_{\text{target}}$ below our resting order's remaining_quantity at the same price level, call modify_order(order_id, q_{\text{target}}) instead of canceling and replacing, reducing risk in 5 ms while preserving FIFO rank.Falsification Experiment: Experiment E5 compares QAS-MM with and without hysteresis, toxicity cancel, and modify_order. If cancel volume does not fall by >50% and +250 ms post-fill markout does not improve, disable the non-contributing queue rule.3.5 Cost-Gated Aggressive IOC Execution (Repaired Flow Sniper)Aggressive IOC taking seeks to capture large directional impulses where the expected post-latency price move exceeds the half-spread paid plus exit/markout costs. As verified in CORE_KNOWLEDGE.md (§12), the bundled strategies/trend_follower.py baseline has a confirmed lifecycle bug: when an IOC is CANCELED (unfilled residual) or REJECTED, on_private_order_update flips the target side but fails to reset _order_in_flight = False (contrary to PDF p. 49), causing the strategy to deadlock after its first unfilled or rejected IOC.Our repaired Cost-Gated IOC (CG-IOC / Fallback B) resets in-flight state properly on every terminal private event (FILLED, CANCELED, and REJECTED) and fires an OrderType.IOC buy at the exogenous best ask $P_a^{\text{mkt}}$ (or sell at $P_b^{\text{mkt}}$) only when:$$\hat{P}_{\text{fair}}(t) - \Delta_{\text{inv}}(I_{\text{eff}}) - P_a^{\text{mkt}} > \tau_{\text{ioc}}$$where $\tau_{\text{ioc}} > 0$ (in ticks) is the required net edge buffer after crossing the spread and waiting 5 ms. It enforces a minimum cooldown (6,000 µs, exceeding the 5,000 µs latency) between IOC submissions so in-flight fills are reflected in inventory before another IOC is sent.Falsification Experiment: Experiment E6 tests repaired CG-IOC across $\tau_{\text{ioc}} \in \{0.5, 0.8, 1.2\}$ ticks. If net PnL is negative across all thresholds because 5 ms latency decay and spread costs exceed the price move, disable alpha IOCs (alpha_ioc_threshold = 99.0) and restrict IOC orders strictly to |I| >= 78 emergency inventory relief.3.6 Simple Learned Predictors and Adverse-Selection ModelsTo test whether multi-level book information improves on our 3-feature heuristic fair value (Candidate 4: MLOFI-Ridge), an offline research script can fit a regularized linear model (sklearn.linear_model.Ridge) on the chronological training split using depth-normalized L1–L5 MLOFI, L1–L3 Queue Imbalance, and multi-horizon signed trade flow to predict post-latency mid-price changes $\Delta P_{\text{mid}}(t + 5\text{ ms}, t + 250\text{ ms})$.To respect the 15-minute CPU limit and single-file ≤1 MiB sandbox rule, never call scikit-learn .predict() inside on_order_book_change over 2,000,000 callbacks. Extract the fitted float coefficients $\mathbf{w}$ offline and hardcode them into the submitted strategy file as plain Python floats for O(1) scalar evaluation. If offline-fitted MLOFI weights fail to beat the 3-parameter heuristic QAS-MM out-of-sample across chronological validation blocks, discard the learned weights.4. Primary Algorithm Specification: QAS-MMBelow is the mathematical specification and event-driven implementation for Queue-Aware Alpha-Skewed Passive Market Making with Cost-Gated IOC Relief (QAS-MM), engineered specifically for the Python 3.13 BaseStrategy API and static sandbox rules.4.1 Mathematical Equations for Features, Fair Value, and Quotes1. Exogenous Top-of-Book Extraction and Rolling DepthAt each public callback at timestamp $t_n$ (in microseconds, with elapsed seconds $\Delta t_n = (t_n - t_{n-1}) \times 10^{-6}$), scan snapshot.bids and snapshot.asks filtering strictly for order.owner == 'market'. Let $P_{b,n}, Q_{b,n}$ denote the highest exogenous bid price and total exogenous quantity at $P_{b,n}$, and let $P_{a,n}, Q_{a,n}$ denote the lowest exogenous ask price and total exogenous quantity at $P_{a,n}$. If either exogenous side is empty ($P_{b,n} = 0$ or $P_{a,n} = 0$), cancel resting orders and skip quoting for that callback.When both sides are present ($P_{a,n} > P_{b,n}$), compute exogenous midpoint $P_{\text{mid},n}$, spread $S_n$, instantaneous top-of-book depth $D_n$, and exponentially weighted rolling depth $\bar{D}_n$:$$P_{\text{mid},n} = \frac{P_{b,n} + P_{a,n}}{2}, \quad S_n = P_{a,n} - P_{b,n}, \quad D_n = \frac{Q_{b,n} + Q_{a,n}}{2}$$$$\alpha_{\text{depth},n} = 1 - \exp\left(-\frac{\Delta t_n}{\tau_{\text{depth}}}\right), \quad \bar{D}_n = (1 - \alpha_{\text{depth},n})\bar{D}_{n-1} + \alpha_{\text{depth},n} D_n$$2. Microprice Displacement, Normalized L1 OFI, and Signed Trade ImpulseFollowing Stoikov (2018) and Gould & Bonart (2016), compute Level-1 Queue Imbalance $QI_n \in [-1, +1]$ and the microprice displacement from mid $\Delta_{\text{micro},n}$ (in ticks):$$QI_n = \frac{Q_{b,n} - Q_{a,n}}{Q_{b,n} + Q_{a,n}}, \quad \Delta_{\text{micro},n} = \frac{S_n}{2} \, QI_n$$Following Cont, Kukanov, & Stoikov (2014), compute the single-event exogenous Level-1 Order Flow Imbalance contribution $e_n$ between callback $n-1$ and callback $n$:$$e_{b,n} = \mathbb{I}_{\{P_{b,n} \ge P_{b,n-1}\}} Q_{b,n} - \mathbb{I}_{\{P_{b,n} \le P_{b,n-1}\}} Q_{b,n-1}$$$$e_{a,n} = \mathbb{I}_{\{P_{a,n} \le P_{a,n-1}\}} Q_{a,n} - \mathbb{I}_{\{P_{a,n} \ge P_{a,n-1}\}} Q_{a,n-1}$$$$e_n = e_{b,n} - e_{a,n}$$Accumulate $e_n$ into a continuous-time EWMA accumulator $F_{\text{ofi},n}$ with decay time constant $\tau_{\text{ofi}}$ and normalize by rolling depth $\bar{D}_n$:$$\gamma_{\text{ofi},n} = \exp\left(-\frac{\Delta t_n}{\tau_{\text{ofi}}}\right), \quad F_{\text{ofi},n} = \gamma_{\text{ofi},n} F_{\text{ofi},n-1} + e_n, \quad \widehat{\text{OFI}}_n = \frac{F_{\text{ofi},n}}{\max(1.0, \bar{D}_n)}$$For the public trades list delivered in the callback, filter for exogenous market-taker trades (tr.taker_owner == 'market') so our own IOC fills do not self-excite our momentum signal. Using the verified polarity (tr.book_side == 'ask' is an aggressive buy $+1$; 'bid' is an aggressive sell $-1$), sum net signed trade volume $v_{\text{trade},n}$ and compute depth-normalized trade impulse $\widehat{\text{TI}}_n$:$$v_{\text{trade},n} = \sum_{\substack{\text{tr} \in \text{trades} \\ \text{tr.taker\_owner} = \text{'market'}}} \left(\mathbb{I}_{\{\text{tr.book\_side} = \text{'ask'}\}} - \mathbb{I}_{\{\text{tr.book\_side} = \text{'bid'}\}}\right) \cdot \text{tr.quantity}$$$$\gamma_{\text{ti},n} = \exp\left(-\frac{\Delta t_n}{\tau_{\text{ti}}}\right), \quad F_{\text{ti},n} = \gamma_{\text{ti},n} F_{\text{ti},n-1} + v_{\text{trade},n}, \quad \widehat{\text{TI}}_n = \frac{F_{\text{ti},n}}{\max(1.0, \bar{D}_n)}$$3. Composite Short-Horizon Fair Value and Volatility TrackerTrack rolling tick volatility $\hat{\sigma}_n$ via an EWMA of $|\Delta P_{\text{mid},n}|$ with decay $\tau_{\text{vol}}$. Combine the three signals into a bounded alpha displacement $\hat{\alpha}_n$ (in ticks, clamped to $[-\alpha_{\max}, +\alpha_{\max}]$) to obtain the short-horizon fair value $\hat{P}_{\text{fair},n}$:$$\hat{\alpha}_n = \text{clip}\left(w_{\text{micro}} \Delta_{\text{micro},n} + w_{\text{ofi}} \widehat{\text{OFI}}_n + w_{\text{ti}} \widehat{\text{TI}}_n, \, -\alpha_{\max}, \, +\alpha_{\max}\right), \quad \hat{P}_{\text{fair},n} = P_{\text{mid},n} + \hat{\alpha}_n$$4. Exposure Reservations and Piecewise Inventory SkewLet $I$ be our confirmed signed inventory updated strictly from PARTIALLY_FILLED and FILLED private events. Let $R_{\text{buy}}$ and $R_{\text{sell}}$ be the sum of remaining_qty across all active or PENDING_NEW buy and sell user orders (including orders with an unconfirmed pending cancel):Available Buy & Sell Capacity: $\text{Room}_{\text{buy}} = \max(0, I_{\text{hard\_cap}} - (I + R_{\text{buy}}))$ and $\text{Room}_{\text{sell}} = \max(0, I_{\text{hard\_cap}} - (-I + R_{\text{sell}}))$, with $I_{\text{hard\_cap}} = 90 \ll 100$.Effective Skew Inventory: $I_{\text{eff}} = I + 0.20 (R_{\text{buy}} - R_{\text{sell}})$.Define the piecewise-linear reservation price skew $\Delta_{\text{inv}}(I_{\text{eff}})$ in ticks around the soft threshold $I_{\text{soft}} = 50$ lots:
$$\Delta_{\text{inv}}(I_{\text{eff}}) = \begin{cases} 
k_1 I_{\text{eff}} & \text{if } |I_{\text{eff}}| \le I_{\text{soft}} \\
\text{sgn}(I_{\text{eff}}) \left[ k_1 I_{\text{soft}} + k_2 \left(|I_{\text{eff}}| - I_{\text{soft}}\right) \right] & \text{if } |I_{\text{eff}}| > I_{\text{soft}}
\end{cases}$$
where $k_2 \ge 4 k_1$ accelerates inventory shedding above 50 lots. The inventory-adjusted reservation price is $r_n = \hat{P}_{\text{fair},n} - \Delta_{\text{inv}}(I_{\text{eff}})$.5. Integer Quote Prices, Hysteresis, and Cost-Gated IOC TriggerGiven required half-spread $h_n = \max\left(h_{\min}, \, 0.5 S_n + c_{\text{vol}} \hat{\sigma}_n\right)$, continuous quote targets are $b_n^* = r_n - h_n$ and $a_n^* = r_n + h_n$. To enforce passive-only LIMIT placement (never crossing the exogenous market book):$$P_{\text{bid},n}^{\text{target}} = \min\left(P_{a,n} - 1, \, \lfloor b_n^* + 0.5 \rfloor\right), \quad P_{\text{ask},n}^{\text{target}} = \max\left(P_{b,n} + 1, \, \lceil a_n^* - 0.5 \rceil\right)$$If a resting order already exists on that side at price $P_{\text{rest}}$, preserve it at $P_{\text{rest}}$ unless $|b_n^* - P_{\text{rest}}| > 0.5 + h_{\text{persist}}$ (or $|a_n^* - P_{\text{rest}}| > 0.5 + h_{\text{persist}}$), or it crosses the opposite exogenous best quote, or the queue-shield toxicity condition triggers.4.2 Sandbox-Compliant Python 3.13 Implementation (BaseStrategy)Because the competition's static AST checker rejects dunder attributes (explicitly permitting __init__ on PDF p. 37), str.format, getattr, type, and multiple subclasses, the implementation below contains exactly one class (QASMarketMaker(BaseStrategy)), stores per-order records as plain Python dictionaries (avoiding helper classes and __slots__ dunders altogether), uses zero f-strings or .format() calls, and executes in O(1) time per callback.Pythonimport math
from simulator.models import (
    OrderBookSnapshot,
    OrderRequest,
    OrderStatus,
    OrderType,
    PrivateOrderEvent,
    Side,
    Trade,
)
from simulator.strategy import BaseStrategy


class QASMarketMaker(BaseStrategy):
    def __init__(self) -> None:
        super().__init__()

        # --- Tunable Strategy Parameters (See Section 4.4 Table) ---
        self.warmup_events: int = 200
        self.base_order_qty: int = 12
        self.min_order_qty: int = 3
        self.hard_pos_cap: int = 90
        self.soft_pos_threshold: int = 50
        self.panic_pos_threshold: int = 78

        # Time decay constants (seconds)
        self.tau_depth_s: float = 10.0
        self.tau_ofi_s: float = 0.25
        self.tau_ti_s: float = 0.15
        self.tau_vol_s: float = 5.0

        # Alpha & Skew weights (in ticks)
        self.w_micro: float = 0.65
        self.w_ofi: float = 0.35
        self.w_ti: float = 0.25
        self.max_alpha_ticks: float = 2.5

        self.skew_k1: float = 0.025
        self.skew_k2: float = 0.120
        self.min_half_spread: float = 0.50
        self.vol_spread_mult: float = 0.80
        self.hysteresis_ticks: float = 0.30

        # Queue-shield and IOC gating parameters
        self.shield_min_ahead_qty: int = 25
        self.toxic_cancel_alpha: float = 0.85
        self.alpha_ioc_threshold: float = 1.15
        self.panic_ioc_max_cost: float = 1.25
        self.ioc_cooldown_us: int = 6000

        # Optional session validation window & EOF unwind (microseconds; 0 = disabled)
        self.warmup_start_ts_us: int = 0
        self.active_start_ts_us: int = 0
        self.active_end_ts_us: int = 0
        self.expected_eof_ts_us: int = 0
        self.eof_unwind_window_us: int = 30_000_000

        # --- Internal Bounded State ---
        self.event_count: int = 0
        self.last_ts_us: int = -1
        self.inventory: int = 0
        self.cash: int = 0

        self.prev_mkt_bid_px: int = 0
        self.prev_mkt_bid_qty: int = 0
        self.prev_mkt_ask_px: int = 0
        self.prev_mkt_ask_qty: int = 0
        self.prev_mid_px: float = 0.0

        self.ewma_depth: float = 50.0
        self.ofi_accum: float = 0.0
        self.ti_accum: float = 0.0
        self.ewma_vol: float = 0.10

        # Map: order_id -> dict with keys:
        # side, price, order_type, remaining_qty, is_accepted, pending_cancel, pending_modify_qty
        self.active_orders: dict[str, dict] = {}
        self.last_ioc_ts_us: int = -100_000

    # ------------------------------------------------------------------
    # 1. PRIVATE CALLBACK: Exact Position & Lifecycle Reconciliation
    # ------------------------------------------------------------------
    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        oid = event.order_id
        rec = self.active_orders.get(oid)
        status = event.status

        if status == OrderStatus.ACCEPTED:
            if rec is not None:
                rec["is_accepted"] = True
                rec["remaining_qty"] = event.remaining_quantity
            return

        if status == OrderStatus.PARTIALLY_FILLED or status == OrderStatus.FILLED:
            fill_qty = event.filled_quantity
            fill_px = event.fill_price if event.fill_price is not None else 0
            if rec is not None:
                if rec["side"] == Side.BUY:
                    self.inventory += fill_qty
                    self.cash -= fill_qty * fill_px
                else:
                    self.inventory -= fill_qty
                    self.cash += fill_qty * fill_px
                rec["remaining_qty"] = event.remaining_quantity
                if status == OrderStatus.FILLED or rec["remaining_qty"] <= 0:
                    del self.active_orders[oid]
            return

        if status == OrderStatus.MODIFIED:
            if rec is not None:
                rec["remaining_qty"] = event.remaining_quantity
                rec["pending_modify_qty"] = 0
                if rec["remaining_qty"] <= 0:
                    del self.active_orders[oid]
            return

        if status == OrderStatus.CANCELED:
            # CANCELED terminates resting LIMIT order or unfilled IOC residual
            if rec is not None:
                del self.active_orders[oid]
            return

        if status == OrderStatus.REJECTED:
            if rec is not None:
                # CRITICAL CANCEL-RACE GUARD:
                # If not yet accepted, the new order submission itself was rejected -> delete.
                # If already accepted, a pending cancel or modify was rejected (e.g. lost race
                # to a fill or invalid new_quantity). Clear pending flags without deleting live order.
                if not rec["is_accepted"]:
                    del self.active_orders[oid]
                else:
                    rec["pending_cancel"] = False
                    rec["pending_modify_qty"] = 0
            return

    # ------------------------------------------------------------------
    # 2. PUBLIC CALLBACK: Exogenous Feature Update & Execution Logic
    # ------------------------------------------------------------------
    def on_order_book_change(
        self, snapshot: OrderBookSnapshot, trades: list[Trade]
    ) -> None:
        ts_us = snapshot.timestamp_us
        self.event_count += 1

        # Prefix-replay silent book reconstruction gate (when configured for split validation)
        if self.warmup_start_ts_us > 0 and ts_us < self.warmup_start_ts_us:
            self.last_ts_us = ts_us
            return
        if self.active_end_ts_us > 0 and ts_us > self.active_end_ts_us:
            self._cancel_all_resting()
            self.last_ts_us = ts_us
            return

        # Extract exogenous market L1 best prices, quantities, and our exact FIFO queue ranks
        mkt_bid_px = 0
        mkt_bid_qty = 0
        mkt_ask_px = 0
        mkt_ask_qty = 0

        user_ahead_qty: dict[str, int] = {}
        user_behind_qty: dict[str, int] = {}

        accum_bid_at_px = 0
        cur_bid_px = -1
        last_user_bid_oid = ""
        for o in snapshot.bids:
            if o.price != cur_bid_px:
                cur_bid_px = o.price
                accum_bid_at_px = 0
                last_user_bid_oid = ""
            if o.owner == "market":
                if mkt_bid_px == 0:
                    mkt_bid_px = o.price
                    mkt_bid_qty = o.quantity
                elif o.price == mkt_bid_px:
                    mkt_bid_qty += o.quantity
                accum_bid_at_px += o.quantity
                if last_user_bid_oid != "":
                    user_behind_qty[last_user_bid_oid] = (
                        user_behind_qty.get(last_user_bid_oid, 0) + o.quantity
                    )
            else:
                user_ahead_qty[o.order_id] = accum_bid_at_px
                user_behind_qty[o.order_id] = 0
                last_user_bid_oid = o.order_id

        accum_ask_at_px = 0
        cur_ask_px = -1
        last_user_ask_oid = ""
        for o in snapshot.asks:
            if o.price != cur_ask_px:
                cur_ask_px = o.price
                accum_ask_at_px = 0
                last_user_ask_oid = ""
            if o.owner == "market":
                if mkt_ask_px == 0:
                    mkt_ask_px = o.price
                    mkt_ask_qty = o.quantity
                elif o.price == mkt_ask_px:
                    mkt_ask_qty += o.quantity
                accum_ask_at_px += o.quantity
                if last_user_ask_oid != "":
                    user_behind_qty[last_user_ask_oid] = (
                        user_behind_qty.get(last_user_ask_oid, 0) + o.quantity
                    )
            else:
                user_ahead_qty[o.order_id] = accum_ask_at_px
                user_behind_qty[o.order_id] = 0
                last_user_ask_oid = o.order_id

        # Empty exogenous book guard
        if mkt_bid_px == 0 or mkt_ask_px == 0 or mkt_ask_px <= mkt_bid_px:
            self._cancel_all_resting()
            self.last_ts_us = ts_us
            return

        # Compute time step dt in seconds
        dt_s = 0.001
        if self.last_ts_us > 0 and ts_us > self.last_ts_us:
            dt_s = (ts_us - self.last_ts_us) * 1e-6
        self.last_ts_us = ts_us

        mid_px = 0.5 * (mkt_bid_px + mkt_ask_px)
        spread = float(mkt_ask_px - mkt_bid_px)
        inst_depth = 0.5 * (mkt_bid_qty + mkt_ask_qty)

        # Initialize state on first valid two-sided book
        if self.prev_mkt_bid_px == 0:
            self.prev_mkt_bid_px = mkt_bid_px
            self.prev_mkt_bid_qty = mkt_bid_qty
            self.prev_mkt_ask_px = mkt_ask_px
            self.prev_mkt_ask_qty = mkt_ask_qty
            self.prev_mid_px = mid_px
            self.ewma_depth = max(10.0, inst_depth)
            return

        # 1. Update rolling depth EWMA
        a_depth = 1.0 - math.exp(-dt_s / self.tau_depth_s)
        self.ewma_depth = max(
            1.0, (1.0 - a_depth) * self.ewma_depth + a_depth * inst_depth
        )

        # 2. Update L1 OFI (Cont-Kukanov-Stoikov rule)
        eb = 0
        if mkt_bid_px >= self.prev_mkt_bid_px:
            eb += mkt_bid_qty
        if mkt_bid_px <= self.prev_mkt_bid_px:
            eb -= self.prev_mkt_bid_qty

        ea = 0
        if mkt_ask_px <= self.prev_mkt_ask_px:
            ea += mkt_ask_qty
        if mkt_ask_px >= self.prev_mkt_ask_px:
            ea -= self.prev_mkt_ask_qty

        g_ofi = math.exp(-dt_s / self.tau_ofi_s)
        self.ofi_accum = g_ofi * self.ofi_accum + float(eb - ea)
        norm_ofi = self.ofi_accum / self.ewma_depth

        # 3. Update Exogenous Signed Trade Impulse (book_side == 'ask' is aggressive buy)
        net_trade_vol = 0
        for tr in trades:
            if tr.taker_owner == "market":
                if tr.book_side == "ask":
                    net_trade_vol += tr.quantity
                elif tr.book_side == "bid":
                    net_trade_vol -= tr.quantity

        g_ti = math.exp(-dt_s / self.tau_ti_s)
        self.ti_accum = g_ti * self.ti_accum + float(net_trade_vol)
        norm_ti = self.ti_accum / self.ewma_depth

        # 4. Update Volatility EWMA
        a_vol = 1.0 - math.exp(-dt_s / self.tau_vol_s)
        abs_dmid = abs(mid_px - self.prev_mid_px)
        self.ewma_vol = (1.0 - a_vol) * self.ewma_vol + a_vol * abs_dmid

        self.prev_mkt_bid_px = mkt_bid_px
        self.prev_mkt_bid_qty = mkt_bid_qty
        self.prev_mkt_ask_px = mkt_ask_px
        self.prev_mkt_ask_qty = mkt_ask_qty
        self.prev_mid_px = mid_px

        # Warmup gate: build signal state before activating order placement
        if self.event_count < self.warmup_events or (
            self.active_start_ts_us > 0 and ts_us < self.active_start_ts_us
        ):
            return

        # 5. Compute Composite Alpha & Short-Horizon Fair Value
        qi = float(mkt_bid_qty - mkt_ask_qty) / float(mkt_bid_qty + mkt_ask_qty)
        micro_shift = 0.5 * spread * qi
        raw_alpha = (
            self.w_micro * micro_shift
            + self.w_ofi * norm_ofi
            + self.w_ti * norm_ti
        )
        alpha_ticks = max(-self.max_alpha_ticks, min(self.max_alpha_ticks, raw_alpha))
        fair_px = mid_px + alpha_ticks

        # 6. Compute Reserved Exposure & Piecewise Inventory Skew
        res_buy_qty = 0
        res_sell_qty = 0
        active_buy_oid = ""
        active_sell_oid = ""

        for oid, rec in self.active_orders.items():
            if rec["side"] == Side.BUY:
                res_buy_qty += rec["remaining_qty"]
                if rec["order_type"] == OrderType.LIMIT and not rec["pending_cancel"]:
                    active_buy_oid = oid
            else:
                res_sell_qty += rec["remaining_qty"]
                if rec["order_type"] == OrderType.LIMIT and not rec["pending_cancel"]:
                    active_sell_oid = oid

        eff_inv = float(self.inventory) + 0.20 * float(res_buy_qty - res_sell_qty)
        abs_eff = abs(eff_inv)
        if abs_eff <= float(self.soft_pos_threshold):
            inv_skew = self.skew_k1 * eff_inv
        else:
            excess = abs_eff - float(self.soft_pos_threshold)
            mag = self.skew_k1 * float(self.soft_pos_threshold) + self.skew_k2 * excess
            inv_skew = mag if eff_inv > 0.0 else -mag

        reservation_px = fair_px - inv_skew

        # 7. Check Emergency Inventory Relief / EOF / High-Alpha IOC Conditions
        is_eof_unwind = (
            self.expected_eof_ts_us > 0
            and (self.expected_eof_ts_us - ts_us) <= self.eof_unwind_window_us
        )
        self._evaluate_ioc_execution(
            ts_us,
            mkt_bid_px,
            mkt_bid_qty,
            mkt_ask_px,
            mkt_ask_qty,
            reservation_px,
            res_buy_qty,
            res_sell_qty,
            is_eof_unwind,
        )

        # 8. Compute Target Passive Quotes & Reconcile Resting Orders
        half_spread = max(
            self.min_half_spread, 0.5 * spread + self.vol_spread_mult * self.ewma_vol
        )
        cont_bid = reservation_px - half_spread
        cont_ask = reservation_px + half_spread

        target_bid_px = min(mkt_ask_px - 1, math.floor(cont_bid + 0.5))
        target_ask_px = max(mkt_bid_px + 1, math.ceil(cont_ask - 0.5))
        if target_bid_px >= target_ask_px:
            target_bid_px = mkt_bid_px
            target_ask_px = mkt_ask_px

        buy_room = max(0, self.hard_pos_cap - (self.inventory + res_buy_qty))
        sell_room = max(0, self.hard_pos_cap - (-self.inventory + res_sell_qty))

        target_buy_qty = self._compute_quote_size(Side.BUY, buy_room, is_eof_unwind)
        target_sell_qty = self._compute_quote_size(Side.SELL, sell_room, is_eof_unwind)

        self._reconcile_passive_side(
            Side.BUY,
            active_buy_oid,
            target_bid_px,
            cont_bid,
            target_buy_qty,
            mkt_ask_px,
            alpha_ticks,
            user_ahead_qty,
        )
        self._reconcile_passive_side(
            Side.SELL,
            active_sell_oid,
            target_ask_px,
            cont_ask,
            target_sell_qty,
            mkt_bid_px,
            alpha_ticks,
            user_ahead_qty,
        )

    # ------------------------------------------------------------------
    # 3. HELPER METHODS: Sizing, Queue-Aware Reconciliation, and IOCs
    # ------------------------------------------------------------------
    def _compute_quote_size(
        self, side: Side, available_room: int, is_eof_unwind: bool
    ) -> int:
        if is_eof_unwind:
            if side == Side.BUY and self.inventory >= 0:
                return 0
            if side == Side.SELL and self.inventory <= 0:
                return 0
            return min(available_room, abs(self.inventory), self.base_order_qty)

        if side == Side.BUY and self.inventory >= self.panic_pos_threshold:
            return 0
        if side == Side.SELL and self.inventory <= -self.panic_pos_threshold:
            return 0

        inv_dir = self.inventory if side == Side.BUY else -self.inventory
        if inv_dir > self.soft_pos_threshold:
            scale = float(self.panic_pos_threshold - inv_dir) / float(
                max(1, self.panic_pos_threshold - self.soft_pos_threshold)
            )
            desired = max(self.min_order_qty, int(round(self.base_order_qty * scale)))
        else:
            desired = self.base_order_qty

        qty = min(desired, available_room)
        return qty if qty >= self.min_order_qty else 0

    def _reconcile_passive_side(
        self,
        side: Side,
        active_oid: str,
        target_px: int,
        cont_px: float,
        target_qty: int,
        opp_best_px: int,
        alpha_ticks: float,
        user_ahead_qty: dict[str, int],
    ) -> None:
        if active_oid != "":
            rec = self.active_orders[active_oid]
            ahead = user_ahead_qty.get(active_oid, 0)
            is_toxic = (
                side == Side.BUY
                and alpha_ticks < -self.toxic_cancel_alpha
                and ahead < self.shield_min_ahead_qty
            ) or (
                side == Side.SELL
                and alpha_ticks > self.toxic_cancel_alpha
                and ahead < self.shield_min_ahead_qty
            )
            crosses_opp = (side == Side.BUY and rec["price"] >= opp_best_px) or (
                side == Side.SELL and rec["price"] <= opp_best_px
            )
            drift_exceeds_hysteresis = (
                rec["price"] != target_px
                and abs(cont_px - float(rec["price"])) > (0.5 + self.hysteresis_ticks)
            )

            if target_qty == 0 or is_toxic or crosses_opp or drift_exceeds_hysteresis:
                self.cancel_order(active_oid)
                rec["pending_cancel"] = True
                return

            # Same price kept via hysteresis: downsize in place via modify_order if needed
            if (
                rec["is_accepted"]
                and rec["pending_modify_qty"] == 0
                and 0 < target_qty < rec["remaining_qty"]
                and (rec["remaining_qty"] - target_qty) >= self.min_order_qty
            ):
                self.modify_order(active_oid, target_qty)
                rec["pending_modify_qty"] = target_qty
            return

        # Wait until any in-flight cancel on this side completes before placing a new LIMIT order
        for existing in self.active_orders.values():
            if existing["side"] == side and existing["order_type"] == OrderType.LIMIT:
                return

        if target_qty >= self.min_order_qty:
            req = OrderRequest(
                side=side,
                price=target_px,
                quantity=target_qty,
                order_type=OrderType.LIMIT,
            )
            oid = self.send_order(req)
            self.active_orders[oid] = {
                "side": side,
                "price": target_px,
                "order_type": OrderType.LIMIT,
                "remaining_qty": target_qty,
                "is_accepted": False,
                "pending_cancel": False,
                "pending_modify_qty": 0,
            }

    def _evaluate_ioc_execution(
        self,
        ts_us: int,
        mkt_bid_px: int,
        mkt_bid_qty: int,
        mkt_ask_px: int,
        mkt_ask_qty: int,
        reservation_px: float,
        res_buy_qty: int,
        res_sell_qty: int,
        is_eof_unwind: bool,
    ) -> None:
        if (ts_us - self.last_ioc_ts_us) < self.ioc_cooldown_us:
            return

        # 1. Emergency Inventory Relief or EOF Flatten IOC
        if self.inventory >= self.panic_pos_threshold or (
            is_eof_unwind and self.inventory > 15
        ):
            cost_ticks = float(self.prev_mid_px) - float(mkt_bid_px)
            if cost_ticks <= self.panic_ioc_max_cost:
                excess = (
                    self.inventory
                    if is_eof_unwind
                    else (self.inventory - self.soft_pos_threshold)
                )
                sell_room = max(0, self.hard_pos_cap - (-self.inventory + res_sell_qty))
                qty = min(excess, mkt_bid_qty, self.base_order_qty, sell_room)
                if qty > 0:
                    self._send_ioc(Side.SELL, mkt_bid_px, qty, ts_us)
                    return

        if self.inventory <= -self.panic_pos_threshold or (
            is_eof_unwind and self.inventory < -15
        ):
            cost_ticks = float(mkt_ask_px) - float(self.prev_mid_px)
            if cost_ticks <= self.panic_ioc_max_cost:
                excess = (
                    -self.inventory
                    if is_eof_unwind
                    else (-self.inventory - self.soft_pos_threshold)
                )
                buy_room = max(0, self.hard_pos_cap - (self.inventory + res_buy_qty))
                qty = min(excess, mkt_ask_qty, self.base_order_qty, buy_room)
                if qty > 0:
                    self._send_ioc(Side.BUY, mkt_ask_px, qty, ts_us)
                    return

        # 2. High-Conviction Alpha IOC (Only when inventory is inside safe zone)
        if not is_eof_unwind and abs(self.inventory) < self.soft_pos_threshold:
            buy_edge = reservation_px - float(mkt_ask_px)
            if buy_edge > self.alpha_ioc_threshold:
                buy_room = max(
                    0, self.soft_pos_threshold - (self.inventory + res_buy_qty)
                )
                qty = min(buy_room, mkt_ask_qty, self.base_order_qty // 2)
                if qty >= self.min_order_qty:
                    self._send_ioc(Side.BUY, mkt_ask_px, qty, ts_us)
                    return

            sell_edge = float(mkt_bid_px) - reservation_px
            if sell_edge > self.alpha_ioc_threshold:
                sell_room = max(
                    0, self.soft_pos_threshold - (-self.inventory + res_sell_qty)
                )
                qty = min(sell_room, mkt_bid_qty, self.base_order_qty // 2)
                if qty >= self.min_order_qty:
                    self._send_ioc(Side.SELL, mkt_bid_px, qty, ts_us)

    def _send_ioc(self, side: Side, price: int, qty: int, ts_us: int) -> None:
        req = OrderRequest(
            side=side, price=price, quantity=qty, order_type=OrderType.IOC
        )
        oid = self.send_order(req)
        self.active_orders[oid] = {
            "side": side,
            "price": price,
            "order_type": OrderType.IOC,
            "remaining_qty": qty,
            "is_accepted": False,
            "pending_cancel": False,
            "pending_modify_qty": 0,
        }
        self.last_ioc_ts_us = ts_us

    def _cancel_all_resting(self) -> None:
        for oid, rec in self.active_orders.items():
            if rec["order_type"] == OrderType.LIMIT and not rec["pending_cancel"]:
                self.cancel_order(oid)
                rec["pending_cancel"] = True
4.3 Critical Edge Cases Handled in the CodeCancel-Race Safety: If cancel_order(oid) is sent at $t$ and an incoming market order fills oid at $t + 2\text{ ms}$, on_private_order_update receives FILLED at $t + 2\text{ ms}$ (deleting oid from active_orders), followed by REJECTED at $t + 5\text{ ms}$ for the cancel. Because on_private_order_update checks if rec is not None and distinguishes not rec["is_accepted"] (rejected new order) from rec["is_accepted"] (rejected cancel/modify), a lost cancel race never corrupts inventory or double-releases capacity.In-Flight Double-Ordering Prevention: Before placing a new passive LIMIT order on a side, _reconcile_passive_side checks self.active_orders to ensure no prior LIMIT order on that side is still waiting out its 5 ms pending_cancel latency. This prevents overlapping resting and in-flight orders from simultaneously filling during a sweep and breaching ±100.Empty Book, Warmup, and EOF Handling: If either side of the exogenous book (owner == 'market') is empty, _cancel_all_resting() pulls resting orders and avoids division by zero. During the first warmup_events = 200 events (or during a configured prefix-replay warmup window), EWMA depth, OFI, trade impulse, and volatility stabilize before any order is sent. And because hard_pos_cap = 90 bounds all resting plus in-flight orders, the simulator's post-EOF pending-action pass can never push inventory outside ±90.4.4 Parameter Specification: Theoretical Bounds vs. Empirical MeasurementParameterSymbolDefault InitBasis (Theoretical vs. Empirical Measurement)Defensible Search Space (Max 3 Grid Points)hard_pos_cap$I_{\text{hard\_cap}}$90 lotsTheoretical (Arena Rule): Must be strictly below the 100-lot (10,000/s) penalty cliff with a safety buffer.Fixed at 88–92 (never tune above 95).soft_pos_threshold$I_{\text{soft}}$50 lotsTheoretical (Risk Geometry): Halfway to the ±100 penalty boundary; marks transition from linear to steep skew.{40, 50, 60} lots.panic_pos_threshold$I_{\text{panic}}$78 lotsTheoretical (Risk Geometry): Leaves at least 1 * base_order_qty headroom below 90 before firing relief IOCs.{75, 80} lots.base_order_qty$q_{\text{base}}$12 lotsRequires Measurement: Set to $\le 15\%$ of measured median exogenous L1 depth $\bar{D}$ to avoid replay book distortion.Measure median L1 depth $\bar{D}$; test {8, 12, 20} lots.tau_ofi_s, tau_ti_s$\tau_{\text{ofi}}, \tau_{\text{ti}}$0.25 s, 0.15 sRequires Measurement: Must exceed 5 ms latency (0.005 s) by 10x–100x to match the autocorrelation horizon of order flow.{0.05, 0.20, 0.50} seconds.w_micro, w_ofi, w_ti$w_m, w_o, w_t$0.65, 0.35, 0.25Requires Measurement: $w_{\text{micro}} \in [0, 1]$ by Stoikov (2018) theory; $w_{\text{ofi}}, w_{\text{ti}}$ require regressing $\Delta P_{\text{mid}}(t+5\text{ms}, t+250\text{ms})$ on $\widehat{\text{OFI}}, \widehat{\text{TI}}$.Fit via OLS/Ridge on Train split or test scaling {0.0, 0.5, 1.0}.skew_k1, skew_k2$k_1, k_2$0.025, 0.120Theoretical + Empirical: At $I = 50$, $k_1 I$ shifts reservation price by 1.25 ticks; at $I = 78$, shift reaches 4.61 ticks.$k_1 \in \{0.015, 0.025, 0.040\}$; fix $k_2 = 5 k_1$.hysteresis_ticks$h_{\text{persist}}$0.30 ticksTheoretical (Discrete Grid): Must lie in $(0.15, 0.49)$ ticks to prevent chattering around .5 rounding boundaries while allowing 1-tick moves.{0.20, 0.30, 0.40} ticks.5. Minimal, Discriminating Experiment Programme5.1 Chronological Validation and Prefix Book Reconstruction ProtocolAs noted in CORE_KNOWLEDGE.md (§4.2, §10.3), the bundled data/sample.csv.gz (2,000,000 rows spanning 0.027441 s to 5749.896405 s, ~95.8 minutes) has already been inspected for global summary statistics, meaning every split of this file is development/validation data rather than an unseen holdout. Moreover, you must never cut a CSV file at an arbitrary middle row to create a validation window, because resting limit orders inserted earlier in the tape remain live in the book.Instead, use the warmup_start_ts_us, active_start_ts_us, and active_end_ts_us parameters built directly into QASMarketMaker (Section 4.2) to execute Chronological Prefix-Replay Validation across three contiguous time blocks of the 5,749.87 s tape:Block 1 (Train / Feature Calibration): t ∈ [0 s, 2,500 s] (~41.7 min). Set active_end_ts_us = 2_500_000_000. Use this block to measure spread distributions, median exogenous L1 depth $\bar{D}$, and post-latency predictive correlations at +10 ms, +50 ms, +250 ms, and +1 s.Block 2 (Validation / Ablation Selection): t ∈ [2,500 s, 4,200 s] (~28.3 min). Replay the CSV from row 1 (t = 0.027441 s) so the simulator reconstructs the exact exogenous order book, configuring:Silent Book Reconstruction (t < 2,480 s): warmup_start_ts_us = 2_480_000_000 (strategy returns immediately, placing zero orders).Signal Warmup (2,480 s <= t < 2,500 s): Strategy updates ewma_depth, ofi_accum, ti_accum, and ewma_vol on exogenous snapshots, but places zero orders (active_start_ts_us = 2_500_000_000).Active Validation Trading (2,500 s <= t <= 4,200 s): Strategy trades starting from flat inventory (I = 0, cash = 0) at t = 2,500 s until active_end_ts_us = 4_200_000_000.Boundary Scoring & Label Gap (4,200 s to 4,210 s): Score the strategy at t = 4,200 s using pnl.csv (after flattening or marking out against the book at 4,200 s), leaving a 10-second gap before Block 3 so forward returns never leak across boundaries.Block 3 (Frozen Final Pre-Submission Check): t ∈ [4,210 s, 5,749.9 s] (~25.7 min). Replay from t = 0 with warmup_start_ts_us = 4_190_000_000 and active_start_ts_us = 4_210_000_000. Reserve Block 3 strictly for at most 3 frozen candidate evaluations before server submission to limit multiple-testing bias (and reset warmup_start_ts_us = active_start_ts_us = active_end_ts_us = 0 in the file actually submitted to the server).Direct Engine Harness Warning: If running a custom Python script importing ExchangeSimulator directly instead of the CLI, you must pass the CLI's risk constants (100 soft limit, 1000 potential position limit, 10,000 penalty rate, 5,000 µs latency, 20-tick depth) into SimulationConfig, because default SimulationConfig() omits the position limits and penalty.5.2 Prioritized Experiment and Ablation MatrixExecute this 8-experiment sequence on Block 1 and Block 2 using --no-logs for fast iteration, enabling full logs (--run-log-level info) only when diagnosing specific anomalies.Exp IDCandidate / AblationExact Configuration ChangeCompeting Hypotheses TestedSuccess Criteria (Block 2 Val)Rejection / Kill CriteriaE0No-Trade Accounting (template_strategy.py)Zero orders sent.Verifies environment setup, runtime speed, and zero PnL/penalty accounting.pnl == 0, fills == 0, breach_penalty == 0, runtime < 15 s.Any non-zero PnL or crash indicates broken local setup.E1Repaired vs. Buggy trend_followerReset _order_in_flight = False on CANCELED/REJECTED vs. unedited file.Confirms lifecycle deadlock bug vs. raw signed-trade IOC alpha.Repaired version executes > 50 matches across the tape (vs. <= 1 when wedged).Expect negative net PnL due to un-gated crossing costs; establishes taker cost floor.E2Fallback A: PIS-MM (Pure Inventory-Skewed Maker)Run QASMarketMaker with w_micro = w_ofi = w_ti = 0.0, alpha_ioc_threshold = 99.0.Tests whether passive spread capture + piecewise skew survives without short-term alpha.breach_penalty == 0, abs_inventory_q997 <= 90, positive gross spread capture.If breach_penalty > 0, fix exposure reservation logic before proceeding.E3Microprice + L1 OFI Alpha AblationEnable w_micro = 0.65, w_ofi = 0.35, w_ti = 0.0 on top of E2.Tests whether book-state (QI) and book-flow (OFI) reduce adverse selection after 5 ms latency.Block 2 net PnL beats E2 AND 250 ms post-fill markout improves by $\ge 0.10$ ticks/lot.If markout degrades, verify owner == 'market' filter and OFI sign polarity.E4Signed Trade Impulse AblationEnable w_ti = 0.25 alongside E3 (w_micro = 0.65, w_ofi = 0.35).Tests whether aggressive market-taker flow (Trade.book_side) adds orthogonal signal to L1 OFI.Block 2 net PnL and PnL-to-drawdown ratio improve over E3.If PnL drops, set w_ti = 0.0 (L1 OFI already captures trade consumption at best quotes).E5Queue Persistence & modify_order AblationCompare E4 against hysteresis_ticks = 0.0, toxic_cancel_alpha = 99.0, and modify_order disabled.Tests whether FIFO preservation and queue-shield cancellation improve execution quality.Total cancel count drops by > 50%, fill rate per order rises, and +100 ms markout improves.If hysteresis causes stale fills during fast moves, reduce hysteresis_ticks from 0.30 to 0.15.E6Fallback B: Standalone CG-IOCDisable passive LIMIT quotes; enable cost-gated IOCs for $\tau_{\text{ioc}} \in \{0.5, 0.8, 1.2\}$ ticks.Tests whether post-latency impulse magnitude can overcome the full bid-ask spread.Positive net PnL on Block 2 with $\ge 55\%$ win rate on +1 s markout.If net PnL < 0 across all $\tau_{\text{ioc}}$, disable alpha IOCs in QAS-MM (alpha_ioc_threshold = 99.0).E7Exogenous Size Stress TestRun winning QAS-MM configuration at base_order_qty $\in \{5, 12, 25\}$ lots on Block 2 and Block 3.Diagnoses unrealistic replay distortion vs. genuine per-lot microstructure edge.Net PnL scales sub-linearly and monotonically from 5 to 12 lots without spiking abs_inventory_q95.If PnL is negative at 5–12 lots and positive only at 25+ lots, reject as replay distortion and cap size at 10 lots.6. Execution-Aware Evaluation and Diagnostic Playbook6.1 Required Metrics Beyond result.jsonWhen interpreting result.json, account for two verified implementation details from CORE_KNOWLEDGE.md (§7):fills is NOT match count: result.json["fills"] equals len(_filled_order_ids)—the count of distinct user order IDs with at least one fill, not the number of individual matches or round-trips. Always compute match count and matched volume (traded_volume) from private fill events or trades.csv.pnl_se is NOT a robust significance test: pnl_se is computed as statistics.stdev(one-second PnL increments) * sqrt(n). It does not correct for autocorrelation in inventory markouts, non-normality, or multiple testing across trials.For every experiment, compute a standardized diagnostic summary across pnl.csv, events.csv, and trades.csv:Sub-Block Consistency & Drawdown: Net PnL across six 16-minute blocks (B1–B6), 1-second-sampled Maximum Drawdown (MDD), time-weighted inventory quantiles (abs_inventory_q50/q68/q95/q997), and breach_penalty (which must equal 0).Exact PnL Decomposition per Match: For each match $k$ (quantity $q_k$, fill price $p_k$, side $s_k \in \{+1 \text{ buy}, -1 \text{ sell}\}$ at timestamp $t_k$) relative to exogenous midpoint $P_{\text{mid}}(t)$ at horizons $\Delta \tau \in \{50\text{ ms}, 250\text{ ms}, 1\text{ s}, 5\text{ s}\}$:$$\text{Effective Spread Captured}_k = q_k \cdot s_k \cdot \left(P_{\text{mid}}(t_k) - p_k\right)$$$$\text{Post-Fill Markout}_k(\Delta \tau) = q_k \cdot s_k \cdot \left(P_{\text{mid}}(t_k + \Delta \tau) - P_{\text{mid}}(t_k)\right)$$$$\text{Realized Edge}_k(\Delta \tau) = \text{Effective Spread Captured}_k + \text{Post-Fill Markout}_k(\Delta \tau) = q_k \cdot s_k \cdot \left(P_{\text{mid}}(t_k + \Delta \tau) - p_k\right)$$The difference between cumulative $\text{Realized Edge}(\Delta \tau)$ and total PnL isolates Longer-Horizon Inventory Drift + Terminal Book-Sweep Cost − breach_penalty.Execution Lifecycle Telemetry: Maker vs. Taker matched volume share; Passive Fill Ratio (matched_passive_qty / submitted_passive_qty); Median Waiting Time from order acceptance (t_send + 5 ms) to match; and Cancel-Reject Ratio (rejected_cancels / submitted_cancels, measuring how often we lose the 5 ms cancel race against incoming sweeps).6.2 Diagnosing the Six Classic Competition Failure ModesFailure ModeExact Diagnostic Signature in Logs & MetricsRoot Cause & Concrete Engineering Fix1. Predictive signal that cannot pay execution costsPost-latency correlation $\text{Corr}(\hat{\alpha}_t, \Delta P_{\text{mid}}(t+5\text{ms}, t+1\text{s})) > 0$ and Taker $\text{Post-Fill Markout}_k(+1\text{s}) > 0$, but negative $\text{Effective Spread Captured}_k$ is larger in magnitude, yielding $\text{Realized Edge}_k(+1\text{s}) < 0$.Signal predicts direction after 5 ms, but the move magnitude is smaller than half the spread ($0.5 S_n$). Fix: Disable aggressive OrderType.IOC alpha taking (alpha_ioc_threshold = 99.0) and use the signal strictly to skew passive LIMIT quotes (QAS-MM).2. Apparent spread capture erased by adverse selection$\text{Effective Spread Captured}_k > +0.5$ ticks/lot and passive fill ratio > 40%, but $\text{Post-Fill Markout}_k(+250\text{ms}) < -0.7$ ticks/lot, so $\text{Realized Edge}_k(+250\text{ms}) < 0$.Passive orders fill primarily when toxic sweeps clear our price level. Fix: Increase w_ofi and w_micro, lower toxic_cancel_alpha so thin-queue orders cancel earlier, or widen min_half_spread by +0.25 ticks.3. Profits dominated by a favorable directional sampleTime-weighted mean signed inventory $\bar{I}$ is strongly non-zero (e.g., +35 lots on an upward-drifting tape), and cumulative $\text{Realized Edge}(+1\text{s})$ is near zero while total PnL is positive.Strategy is carrying an unhedged directional bias that profited from sample drift. Fix: Check drift-adjusted PnL (PnL - mean(I) * (P_mid_end - P_mid_start)); increase skew_k1 from 0.025 to 0.040 to force faster inventory mean reversion.4. Unrealistic benefits from large size in exogenous replayIncreasing base_order_qty from 10 to 40 lots causes net PnL per traded lot (pnl / traded_volume) to jump sharply, and book_deltas.csv shows user orders dominating best quotes for long periods.Large user orders are depleting exogenous depth and shifting matching prices in a non-reactive replay. Fix: Cap base_order_qty <= 0.15 * ewma_depth so edge does not depend on distorting the tape.5. Lifecycle bugs mistaken for weak alphatraded_volume flatlines early in the run (as in trend_follower.py), OR events.csv logs bursts of Add Failed / Cancel Failed, OR breach_penalty > 0 despite hard_pos_cap < 100.State desynchronization between private and public callbacks (e.g., failing to clear in-flight state on CANCELED, or deleting a live order when a cancel is REJECTED). Fix: Audit on_private_order_update against events.csv and run.jsonl.6. Gains concentrated in terminal accountingpnl.csv is flat or negative for most of the run and spikes on the final timestamp (5,749.89 s), OR terminal abs(inventory) is large (> 40 lots).Terminal EOF pending pass or unliquidated inventory markout is dominating total score. Fix: Evaluate PnL across flat-inventory crossings and enable expected_eof_ts_us unwind so terminal inventory is < 10 lots.7. Competition Execution PlanAccording to the user-supplied Dashboard Info schedule (transcribed November 7, 2026; timezone unspecified in source, event held at IMPAKT, MFF UK Prague), the competition runs across four 5-hour rounds: Round 1 (Sat 13:00–18:00), Round 2 (Sat 19:00–00:00), Round 3 (Sun 01:00–06:00), and Round 4 (Sun 07:00–12:00), weighted 0.8 / 1.0 / 1.0 / 1.2. Because teams with private PnL <= 0 or no valid final submission are excluded from mean/standard-deviation estimation and scored as having PnL = 0, securing a verified, penalty-free fallback submission early in every round is critical.7.1 First 60 Minutes Plan (Immediate Execution)Split your team into two parallel tracks—Track A (Strategy & Lifecycle Engineering) and Track B (Data Profiling, AST Sandbox Checker & Validation)—and execute these steps:Minutes 0–15: Repository Audit, Data Manifest, and Accounting Baseline (Both Tracks)Confirm the repository is a private repository created from the QminersOrg/qminers-algo-arena template (not a public fork) and verify that organizer GitHub account antoninkriz has Read access.Decompress data/sample.csv.gz (and any new round CSV in data/) without overwriting existing files, and record its SHA-256 hash, row count, start/end timestamps, and Insert/Cancel/Lifespan breakdown into a round manifest.Run uv sync (Python 3.13) and execute Experiment E0 (template_strategy.py with --no-logs --progress) to verify pnl == 0 and measure baseline simulator runtime.Create your first Conventional Commit (chore(init): verify environment and log round data manifest).Minutes 15–35: Local AST Sandbox Validator and Block 1 Data Profile (Track B)Write a local pre-submission script scripts/check_sandbox.py using Python's ast module that parses a candidate .py file and verifies: (a) file size <= 1 MiB, (b) exactly one BaseStrategy subclass with a zero-argument __init__, (c) only permitted imports, (d) zero calls to open, eval, exec, getattr, type, or .format(), and (e) zero dunder attributes other than __init__.Profile Block 1 ([0 s, 2,500 s]) of the round's public tape after matching to measure median exogenous spread $S$, median L1 depth $\bar{D}$, and IOC trade share. Set base_order_qty to approximately 12% of median L1 depth (clamped to 5–20 lots).Minutes 15–45: Implement QASMarketMaker & Run Fallback A (Track A)Save the QASMarketMaker implementation from Section 4.2 into strategies/qas_mm.py.Run Experiment E2 (Fallback A: PIS-MM, alpha weights set to 0.0) on the full sample with --no-logs to confirm zero runtime errors, breach_penalty == 0, and abs_inventory_q997 <= 90.Create your second 30-minute Conventional Commit (feat(mm): implement reconciled QASMarketMaker and Fallback A baseline).Minutes 45–60: Pipeline Verification & Fallback A Submission (Submission Slot #1 of 10)Check strategies/qas_mm.py (with warmup_start_ts_us = active_start_ts_us = active_end_ts_us = 0) using scripts/check_sandbox.py and submit via python3 submit_strategy.py strategies/qas_mm.py.Submitting at Minute 50 validates server sandbox acceptance while the evaluation queue is uncongested and locks in a working fallback submission on the dashboard.7.2 Remainder of the Five-Hour Round (Minutes 60–300)Time WindowTrack A (Strategy & Execution Engineering)Track B (Validation, Diagnostics & Submissions)Submission Budget (Max 10) & Git DisciplineMin 60–120 (Hour 2: Core Alpha Ablations)Implement repaired Fallback B (cg_ioc.py); tune w_micro, w_ofi, w_ti, and hysteresis_ticks in qas_mm.py.Run Experiments E1, E3, E4, E5, E6 on Block 1 and Block 2 using prefix-replay validation. Compute +50 ms, +250 ms, and +1 s post-fill markouts.Commits at Min 90 & Min 120 with attempt -> outcome notes (never rebase/squash). Submission #2 (Min 110): Submit verified QAS-MM with winning E3–E5 weights.Min 120–180 (Hour 3: Regime & Size Stress Tests)If Block 2 exhibits strong trends where CG-IOC (E6) outperforms passive making, calibrate alpha_ioc_threshold. Otherwise, refine piecewise inventory skew (skew_k1, skew_k2) and modify_order downsizing.Run Experiment E7 (Size Stress Test) and inspect full logs (events.csv, trades.csv, pnl.csv) in backtest-explorer (uv run backtest-explorer --log-dir ...) to verify zero Cancel Failed bursts or EOF accounting spikes.Commits at Min 150 & Min 180. Submission #3 (Min 145): Submit standalone Fallback B (cg_ioc.py) or refined QAS-MM. Submission #4 (Min 175): Submit size-calibrated QAS-MM.Min 180–240 (Hour 4: Optional MLOFI Overlay & Block 3 Holdout)Conditional: Only if E3/E4 showed strong linear OFI edge, fit L1–L3 MLOFI Ridge weights on Block 1 (Candidate 4) and hardcode as float constants. Otherwise, freeze features and harden edge-case guards.Evaluate the top 3 frozen candidates on Block 3 (Frozen Pre-Submission Check). Rank by Block-2 + Block-3 consistency, Calmar ratio, and zero penalty.Commits at Min 210 & Min 240. Submissions #5 & #6 (Min 210, Min 235): Validate the top Block-3 winner and runner-up on the server evaluation queue (remembering to zero out split timestamps before submitting).Min 240–280 (Hour 5a: Full-Run Stress & Server Parity Check)Run a full 2,000,000-row backtest of the selected final strategy; verify RAM < 200 MB (limit 2 GB) and CPU runtime < 60 s (limit 15 min).Compare local full-sample result.json against the server's public evaluation result from Submissions #5/#6 to confirm local-to-server simulator equivalence.Commit at Min 270. Submission #7 (Min 265): Final polished candidate if any micro-adjustment was required (reserve Slots #8–#10 as emergency buffer).Min 280–300 (Hour 5b: Final Selection Lock & Audit)Code Freeze at Min 280. Do not upload untested last-minute edits that could overwrite the default server final submission.Open https://arena.qminers.com/dashboard/info and explicitly verify/select the intended Final Submission on the dashboard. Push all commits to the private GitHub repository.Final Commit at Min 290: docs(round): record final submission selection and round metrics.8. Primary Sources, Verification Status, and Assumption MismatchesSource / Primary ReferenceScope & Verification StatusKey Mechanism BorrowedCritical Mismatches vs. Qminers Arena SimulatorQminers Arena CORE_KNOWLEDGE.md & Local Code (simulator.py, models.py, main.py, Getting Started PDF SHA-256 e0c145...)Primary Specification. Verified Nov 7, 2026 against commit d489cd61... and sample.csv.gz SHA-256 adc91a0e....FIFO matching at resting maker price, 20-tick BookOrderView snapshot, 5 ms latency, ±100 penalty (10,000/s), executable sweep markout, EOF pass, and trend_follower.py bug.Local equivalence with deployed scoring server is stated in PDF p. 5 but not independently verified; Dashboard Info scoring (0.8/1.0/1.0/1.2) was user-supplied on Nov 7, 2026 and supersedes older Nov 2 my-quant wiki notes (10/20/30/40%).Cont, R., Kukanov, A., & Stoikov, S. (2014). The Price Impact of Order Book Events. Journal of Financial Econometrics, 12(1), 47–88.Peer-Reviewed Primary Literature.Event-level Level-1 Order Flow Imbalance ($e_n$) combining limit insertions, cancellations, and trades; inverse depth scaling ($\beta \propto 1/D^\lambda$).Cont et al. model contemporaneous mid-price changes $\Delta P_k$ over fixed time intervals on NYSE TAQ data. In Arena, we filter out owner == 'user' orders, use continuous-time EWMA decay ($\tau_{\text{ofi}} \approx 0.25\text{ s}$), and predict post-5 ms latency returns.Stoikov, S. (2018). The micro-price: a high-frequency estimator of future prices. Quantitative Finance, 18(12), 1959–1966.Peer-Reviewed Primary Literature.Volume-weighted microprice displacement $\Delta_{\text{micro}} = \frac{S}{2} QI$ as a short-horizon fair-value anchor superior to raw midpoint.Stoikov's full G-microprice estimates Markov transition matrices across discrete spread/imbalance states offline; our first-order $\Delta_{\text{micro}}$ plus L1 OFI runs in $O(1)$ time without matrix inversion.Gould, M. D., & Bonart, J. (2016). Queue Imbalance as a One-Tick-Ahead Price Predictor in a Limit Order Book. Market Microstructure and Liquidity, 2(02), 1650006.Peer-Reviewed Primary Literature.Queue Imbalance $QI = (Q_b - Q_a)/(Q_b + Q_a)$ predictive power for the sign of the next mid-price move.Predictive relationship is stronger for large-tick (1-tick spread) instruments than small-tick instruments; our algorithm pairs $\Delta_{\text{micro}}$ with OFI and trade flow to handle multi-tick spreads.Xu, K., Gould, M. D., & Howison, S. D. (2019/2020). Multi-Level Order-Flow Imbalance in a Limit Order Book. Market Microstructure and Liquidity, 4(03n04), 1950011.Peer-Reviewed Primary Literature.Multi-level OFI ($\text{MLOFI}_m$) vector and regularized regression for deeper book price formation.Xu et al. use LOBSTER data without a 20-tick visibility cutoff. In Arena, levels shifting beyond 19 ticks from the best price vanish from the snapshot and must not be counted as cancellations.Avellaneda, M., & Stoikov, S. (2008). High-frequency trading in a limit order book. Quantitative Finance, 8(3), 217–224.Peer-Reviewed Primary Literature.Reservation / indifference price concept ($r = s - \text{InventorySkew}$) and volatility-adjusted half-spreads.Assumes continuous prices, memoryless Poisson fills $\lambda(\delta) = A e^{-k\delta}$, zero FIFO queue value, smooth exponential utility, and frictionless midpoint terminal liquidation $q_T S_T$. Replaced in QAS-MM by discrete-tick rounding with hysteresis and piecewise skew tailored to the ±100 cliff and book-sweep markout.Guéant, O., Lehalle, C.-A., & Fernandez-Tapia, J. (2013). Dealing with the Inventory Risk: A Solution to the Market Making Problem. Math. & Financial Economics, 7(4), 477–507.Peer-Reviewed Primary Literature.Stationary bounded-inventory market making and halting same-side quotes at hard inventory boundaries.Exact ODE system depends on $A, k$ Poisson intensity calibration and ignores FIFO queue priority; QAS-MM implements bounded-inventory quote halting directly via piecewise skew and size tapering.Moallemi, C. C., & Yuan, K. (2016) / Lehalle, C.-A., & Mounjid, O. (2017) / Ayyar (2026). Queue Position Valuation & Adverse Selection Exposure.Working Papers & Peer-Reviewed Literature.Valuation of FIFO queue rank, front-of-queue execution rate vs. back-of-queue adverse selection ("depth as a shield"), and toxicity-driven cancellation.Moallemi & Yuan assume proportional uniform cancellations because standard L2 feeds hide individual orders. Because the Qminers Arena exposes individual BookOrderView objects in exact FIFO sequence, QAS-MM computes exact ahead/behind volume (user_ahead_qty) directly.Cartea, Á., Donnelly, R., & Jaimungal, S. (2018). Enhancing Trading Strategies with Order Book Signals. Applied Mathematical Finance, 25(1), 1–35.Peer-Reviewed Primary Literature.Incorporating volume imbalance signals into passive limit-order placement and cost-gated liquidity taking to reduce adverse selection.Directly supports our unified QAS-MM design combining passive alpha-skewed quotes with cost-gated IOC execution under a shared inventory budget.