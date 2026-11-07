# Qminers Algo Trade Arena: Strategy Selection and Implementation Plan

## Decisive recommendation

Build **a small, inventory-controlled passive market maker whose quotes are conditioned on short-horizon order-book pressure, with strong queue persistence and conservative same-side exposure reservation**. The strategy should quote one lot or a small empirically chosen size at or near the best bid/ask, remain in queue when the economics have not materially changed, withdraw selectively when the local signal indicates adverse selection, and skew size/participation against inventory. Do **not** begin with a full Avellaneda–Stoikov or GLFT calibration, a learned nonlinear predictor, or frequent IOC speculation.

The reason is specific to this simulator. FIFO makes queue position economically valuable; 5 ms cancel/replace latency makes reactive quote chasing costly; public snapshots expose individual resting orders, so queue position and market-only depth are unusually observable; there are no fees, which improves passive economics but does not remove adverse selection; and the future tape is exogenous, so large-size results can become replay artifacts rather than evidence of a scalable edge. The ±100 penalty-free inventory region is generous enough to permit controlled market making, but the 10,000-per-second penalty immediately outside it makes accidental overshoot unacceptable. Finally, terminal inventory is valued by an executable sweep rather than midpoint, so keeping inventory modest throughout the run is materially more important than in a midpoint-marked backtest. These mechanics are verified in the supplied local specification and implementation review. fileciteturn0file0

The predictive component should initially be deliberately simple: best-queue imbalance, a correctly defined best-level OFI, and recent signed **market–market** trade flow. Queue imbalance has empirical one-tick predictive power in conventional limit-order books, particularly for large-tick names; OFI has a documented short-horizon relationship with price changes; and microprice-style imbalance adjustments can improve on raw midpoint as a short-term price estimator. Those findings justify testing the mechanisms, not assuming they transfer to the anonymized Arena tape. citeturn149961search0turn446822search7turn149961search2

The first strategy should therefore be treated as three separable layers:

\[
\text{predictive state}
\;\rightarrow\;
\text{quote / withdraw decision}
\;\rightarrow\;
\text{inventory and lifecycle controller}.
\]

That separation is important. A signal can predict the next move yet be useless after 5 ms latency and queue waiting; conversely, a weak predictor can still improve a profitable passive maker by avoiding the worst fills. Cartea, Donnelly and Jaimungal report precisely this kind of use of imbalance signals to reduce adverse selection in a limit-order strategy, although their stochastic model and empirical Nasdaq setting are not the Arena simulator. citeturn149961search6turn149961search8

### Ranked candidate set

| Rank | Candidate | Expected private-data robustness | Engineering effort | Runtime | Parameter sensitivity | Time to useful evidence | Recommendation |
|---|---|---:|---:|---:|---:|---:|---|
| **1** | **Signal-conditioned passive maker + queue persistence + inventory control** | High–medium | Medium | Very low | Medium | Fast | **Build first** |
| **2** | Inventory-controlled passive maker, no alpha signal | High | Low | Very low | Low | Very fast | **Fallback A and baseline** |
| **3** | Cost-gated IOC using the same pressure signal | Medium–low until measured | Low–medium | Very low | High | Fast | **Fallback B / tactical overlay only** |
| **4** | Embedded linear/logistic predictor for short-horizon move or adverse selection | Medium if stable | Medium | Low | Medium–high | Medium | Promote only after feature evidence |
| **5** | AS/GLFT-style calibrated market maker | Medium–low here | High | Low | High | Slow | Defer |
| **6** | Nonlinear / complex learned model | Low ex ante | High | Potentially material | High | Slow | Defer strongly |

The two fallbacks should not be unrelated strategies. **Fallback A** is the same lifecycle/risk engine with the predictive overlay disabled. It tells you whether the core economics are spread capture versus alpha. **Fallback B** is a small cost-gated IOC strategy using exactly the same signal state; it tells you whether the signal is sufficiently strong to pay for crossing. This shared architecture minimizes debugging risk during a five-hour round.

The primary strategy should be abandoned if passive fills have negative post-fill markouts large enough to consume the earned spread across multiple chronological blocks, and signal-based withdrawal does not improve them. The IOC fallback should be abandoned if conditional future executable-price movement does not exceed crossing cost after a latency-adjusted gap. A learned model should not be attempted until a simple score has stable monotonic predictive behavior on genuinely later data and improves **trading PnL**, not merely classification accuracy.

## Why this environment changes the usual microstructure answer

The Arena mechanics create some unusually strong incentives that are legitimate consequences of the documented simulator rather than assumptions about real exchanges.

First, **queue persistence is unusually valuable**. Resting orders follow FIFO, a size reduction through `modify_order` preserves priority, while changing price requires cancel/re-entry and therefore sacrifices queue age; all actions incur 5 ms latency. This makes “always cancel and chase best” structurally unattractive unless the expected adverse-selection cost of staying exceeds the value of queue position. The snapshots expose individual orders rather than only aggregated depth, so when your quote remains inside the visible 20-tick window you can identify your own order and calculate market quantity ahead of it at its price. fileciteturn0file0 Queue-position-sensitive backtesting frameworks make the same general point: fill probability is not determined solely by being at a price level, and the amount in front of an order matters materially. citeturn169470search0turn169470search4

Second, **passive market making has a structural advantage over naive directional taking** because there are no fees and passive fills occur at the resting maker's price. But this is not free spread. The relevant economics are approximately

\[
E[\Pi_{\rm maker}]
\approx
P(\text{fill})
\left[
\text{half-spread earned}
-
E(\text{adverse move}\mid\text{fill})
-
\text{inventory liquidation cost}
\right].
\]

The conditioning on fill matters: a quote often fills precisely when the market is moving through it. A maker that earns one tick repeatedly but then carries inventory into a one- or two-tick continuation can lose despite visually impressive spread capture. Queue imbalance, OFI and signed trade flow should therefore be evaluated primarily as **fill-quality filters**, not first as speculative directional engines.

Third, the simulator's **exogenous future instruction stream creates an important competition-specific hazard**. Your trades alter the shared book and hence subsequent matching, but future external instructions do not adapt to your behavior. A huge passive order can therefore harvest volume without the strategic response, information leakage, or price impact that a real participant would produce. This is a valid simulator behavior, but it means a large-size backtest can exploit replay mechanics rather than identify a robust edge. The right stress test is to rerun with much smaller order sizes and require the edge to remain positive on a per-lot basis. fileciteturn0file0 Replay tools designed for actual market-data backtesting explicitly warn about the importance of latency and queue assumptions when simulated liquidity cannot affect future market data. citeturn169470search0turn169470search24

Fourth, **terminal accounting argues for continuous inventory discipline**. The Arena does not close positions at midpoint: long inventory is hypothetically swept through bids and short inventory through asks, potentially beyond the public 20-tick depth, and pending actions are activated once more after the final market row. There is no documented strategy end callback that allows a reliable last-second flatten. A robust private-data strategy should therefore not depend on knowing when the tape ends or on a terminal liquidation trick. fileciteturn0file0

Fifth, the main classical market-making models fit only partially. Avellaneda–Stoikov derives reservation prices and quote distances from a diffusion reference price, exponential utility/inventory aversion, and execution intensities decreasing with quote distance. citeturn446822search6 GLFT improves the finite-inventory stochastic-control treatment but likewise assumes a stochastic reference price and parameterized arrival intensities. citeturn446822search4 Those models provide good **qualitative design principles**—inventory skew, wider quoting when risk is larger, explicit fill economics—but the Arena gives you exact FIFO queues, discrete integer prices, latency, a hard penalty kink at ±100, depth-limited observations, and an exogenous realized tape. Calibrating their closed-form parameters before measuring the Arena's empirical fill/adverse-selection curves is solving the wrong estimation problem.

The one classical result that transfers more directly is the role of local order-book pressure. Cont, Kukanov and Stoikov show that short-interval price changes in their equity data are strongly related to best-level order-flow imbalance, with impact inversely related to depth. citeturn446822search7turn446822search8 Gould and Bonart find queue imbalance predictive of the next mid-price direction, with a much stronger effect for large-tick than small-tick stocks. citeturn149961search0 Stoikov's microprice formalizes a fair-price adjustment based on spread and imbalance and reports better short-horizon predictive performance than raw midpoint or weighted midpoint. citeturn149961search2turn169470search1 None establishes that the Arena sample has the same behavior; they justify exactly the diagnostics to run.

## Primary algorithm specification

### State and causal features

Maintain only bounded state. Per public callback, derive **market-only** quantities so your own liquidity does not contaminate the predictor:

\[
b_t=\text{best market bid},\qquad
a_t=\text{best market ask},
\]

\[
B_t=\sum_{\substack{o:\;o.price=b_t\\o.owner=\text{market}}}q_o,\qquad
A_t=\sum_{\substack{o:\;o.price=a_t\\o.owner=\text{market}}}q_o.
\]

If both sides exist,

\[
m_t=\frac{a_t+b_t}{2},\qquad
s_t=a_t-b_t,
\]

and best-queue imbalance is

\[
QI_t=\frac{B_t-A_t}{B_t+A_t}.
\]

A simple imbalance-weighted price is

\[
w_t=\frac{a_t B_t+b_t A_t}{B_t+A_t}
=m_t+\frac{s_t}{2}QI_t.
\]

This is not a calibrated “fair value”; it is a causal candidate predictor. Stoikov's microprice is more sophisticated than this single weighted-mid formula and uses estimated transition dynamics, so do not call \(w_t\) the full microprice implementation. citeturn149961search2turn169470search17

Maintain best-level OFI using the standard event logic rather than simply subtracting current depths. For successive best bids \((b_{t-1},B_{t-1})\) and \((b_t,B_t)\),

\[
e_t^b=
\begin{cases}
+B_t,& b_t>b_{t-1}\\
B_t-B_{t-1},& b_t=b_{t-1}\\
-B_{t-1},& b_t<b_{t-1},
\end{cases}
\]

and for asks,

\[
e_t^a=
\begin{cases}
-A_{t-1},& a_t>a_{t-1}\\
A_{t-1}-A_t,& a_t=a_{t-1}\\
+A_t,& a_t<a_{t-1}.
\end{cases}
\]

Use

\[
OFI_t=e_t^b+e_t^a.
\]

The signs should be unit-tested against hand-constructed book transitions; the literature's empirical OFI result is about a precisely defined change in supply/demand at the best quotes, not arbitrary depth differences. citeturn446822search7

For trade flow, exploit the simulator's explicit maker-side convention:

\[
TF_t=\sum_{j\in\mathcal T_t}
q_j
\begin{cases}
+1,&\text{book\_side}_j=\text{ask}\\
-1,&\text{book\_side}_j=\text{bid}.
\end{cases}
\]

Start with **market–market trades only**, i.e. exclude trades where your order is maker or taker. Otherwise the strategy can create part of its own signal. Test including own trades only as a deliberate ablation.

Normalize OFI and trade flow with bounded EWMA scales rather than storing history:

\[
x_t^{ofi}
=\operatorname{clip}\!\left(\frac{OFI_t}{D_t+\epsilon},-c,c\right),
\qquad
D_t=\frac{A_t+B_t}{2},
\]

\[
x_t^{tf}
=\operatorname{clip}\!\left(\frac{\text{EWMA}(TF)_t}
{\text{EWMA}(|TF|)_t+\epsilon},-c,c\right).
\]

The initial predictor can be

\[
z_t
=
\theta_q QI_t
+\theta_o x_t^{ofi}
+\theta_f x_t^{tf}.
\]

Do not initially fit all three coefficients. Run QI alone, OFI alone, and trade flow alone first. If two signals add genuinely orthogonal improvement out of time, combine them. A three-feature logistic or linear model can then replace the hand score without changing execution architecture.

### Quote logic

The primary design should not try to produce a continuously moving theoretical reservation price. It should ask two operational questions:

1. **Is it safe to provide liquidity on this side?**
2. **Is the current resting queue position worth preserving?**

Define two side-quality scores:

\[
G^{bid}_t=z_t-\lambda_I r_t,
\qquad
G^{ask}_t=-z_t+\lambda_I r_t,
\]

where

\[
r_t=\frac{I_t}{I_{\rm soft}}
\]

is normalized inventory. Positive \(z_t\) means buy pressure/upward fair-value pressure. It makes a resting bid safer and a resting ask more exposed to adverse selection; long inventory does the opposite through the skew.

Start with best-price quoting:

\[
p^{bid}=b_t,\qquad p^{ask}=a_t.
\]

Do **not** improve the spread by one tick until measured evidence says the increased fill probability compensates for the lost edge. If the spread is one tick, improving either side would cross or lock depending on engine rules and price, so best-price quoting is the natural first experiment.

Use a three-state policy per side:

\[
G < \tau_{\rm off}
\Rightarrow \text{do not quote / cancel existing quote},
\]

\[
\tau_{\rm off}\le G<\tau_{\rm add}
\Rightarrow \text{keep an existing good queue position but do not create a new one},
\]

\[
G\ge\tau_{\rm add}
\Rightarrow \text{allow a new passive quote}.
\]

Require

\[
\tau_{\rm off}<\tau_{\rm add}
\]

to provide hysteresis. This is preferable to cancel/re-add on every small feature change because cancellation has 5 ms latency and destroys FIFO priority.

If a quote is already live at the desired price, **leave it alone** unless one of four things happens: the signal enters the adverse zone, inventory risk requires withdrawal, the quote has become economically stale because best price moved away, or size should be reduced materially. Use `modify_order` only to reduce remaining quantity when preservation of priority is valuable; price changes require cancel/re-entry.

### Queue awareness

Because the snapshot contains individual orders ordered by price and FIFO, locate your visible order and calculate

\[
Q^{ahead}_u
=
\sum_{\substack{o\text{ before own order}\\o.price=p_u}}
q_o.
\]

The first version needs no sophisticated fill model. Use queue ahead diagnostically and as a persistence variable:

- new quote: record \(Q^{ahead}_{entry}\);
- subsequent callbacks: update current quantity ahead;
- cancellation decision: make the adverse-signal threshold **stricter** for an order near the front, because its queue position has value;
- do not join extremely deep queues unless measured fill probability justifies it.

A later empirical model can estimate

\[
P(\text{fill within }h\mid
Q^{ahead},B,A,s,\text{flow},\text{volatility})
\]

from development runs. Queue-reactive models treat order-flow intensity as state-dependent, and practical HFT replay frameworks explicitly model queue position; that supports measuring such a relationship rather than pretending fill probability is a fixed exponential function of quote distance. citeturn149961search4turn169470search4

### Inventory, pending exposure, and size

Use a **soft inventory target substantially inside ±100**, because the penalty boundary is discontinuous and pending orders can fill after the decision that initiated cancellation. Rather than guessing the winning value, search soft limits as fractions of the documented free band:

\[
I_{\rm soft}\in\{25,50,75\}.
\]

These are risk-policy search points, not calibrated constants. I would start development at 50 because it leaves equal headroom to the penalty boundary, but that choice has no empirical claim behind it.

Maintain separate worst-case same-side exposures:

\[
I_{\max}^{long}
=
I
+Q^{buy}_{live}
+Q^{buy}_{pending\ send},
\]

\[
I_{\min}^{short}
=
I
-Q^{sell}_{live}
-Q^{sell}_{pending\ send}.
\]

Do not assume a pending cancel has removed exposure. Release quantity only on a confirmed fill/cancel/valid modification state.

A new buy is permitted only if

\[
I_{\max}^{long}+q \le I_{\rm hard\_operational},
\]

and a sell only if

\[
I_{\min}^{short}-q \ge -I_{\rm hard\_operational}.
\]

Set the operational hard limit at or below 100; the ±1000 potential-position check is a simulator rejection bound, not a sensible risk target. fileciteturn0file0

Size should initially be very small. Use an integer base \(q_0\) chosen from development data, not from the observed maximum lot size. A defensible search is based on **fractions of typical displayed best depth**, rounded down and capped by inventory capacity, for example testing a one-lot baseline against approximately 1%, 2.5%, and 5% of median market best-level depth. The percentages are experiment design points, not claimed optima. Require performance to remain qualitatively similar at one lot; otherwise suspect replay-size exploitation.

Inventory skew should initially affect **participation and size**, not price:

\[
q_{bid}
=
q_0
\max\left(0,1-\eta\frac{I}{I_{\rm soft}}\right),
\]

\[
q_{ask}
=
q_0
\max\left(0,1+\eta\frac{I}{I_{\rm soft}}\right),
\]

rounded to legal integer lots. If \(I>0\), bid size declines and ask size rises. A second-stage version may shift the inventory-heavy side one tick less aggressively if spread permits, but size/participation skew is easier to interpret and avoids unnecessary queue loss.

### Private-event reconciliation

Maintain one record per user order:

```text
order_id
side
price
submitted_qty
remaining_qty
state
send_pending
accepted
cancel_pending
modify_pending
created_us
accepted_us
last_private_us
```

On `send_order`, reserve the full quantity immediately in your **internal** exposure calculation even though the engine has not yet accepted it.

On `ACCEPTED`, mark accepted but do not infer a fill.

On `PARTIALLY_FILLED` or `FILLED`, update inventory and cash conceptually from the **match quantity in that event**, because `filled_quantity` is per match rather than cumulative. Reduce remaining exposure once only. Never also update inventory from the public `Trade` object.

On `CANCELED`, release the confirmed residual.

On `MODIFIED`, change remaining quantity only after confirmation.

On `REJECTED`, distinguish new-order rejection from failed cancel/modify. A failed cancel does **not** mean the order is gone. These distinctions are important because the bundled trend follower has already demonstrated how a lifecycle bug can make an apparently weak strategy simply stop trading. fileciteturn0file0

Public trades are used only for market-flow features and diagnostics. Private fills are the authoritative accounting path for your strategy state.

### Risk reduction and IOC use

The primary maker may contain a narrowly defined IOC **risk valve**, not a directional IOC engine. Trigger it only when inventory is approaching the operational boundary and the expected cost of continuing to carry the position is worse than crossing. Because there is no fee, the immediate buy cost for small quantity is approximately

\[
C_{\rm cross}^{buy}=a_t-m_t
\]

plus any depth slippage, and analogously for a sell.

For speculative IOC execution, require a separate measured condition. If \(\hat{\Delta}_{h,t}\) is the predicted fair-price change over a horizon that begins **after the 5 ms action latency**, a buy should require

\[
\hat{\Delta}_{h,t}
>
(a_t-m_t)
+
C_{\rm depth}(q)
+
M,
\]

where \(M>0\) is an empirical safety margin. A sell uses the symmetric inequality.

The appropriate \(h\), prediction, and margin all require measurement. A signal that forecasts a +0.3-tick move is economically useless if buying costs 0.5–1 tick.

### Empty books, warmup, and EOF

If either market side is empty, do not compute midpoint/imbalance and do not initiate speculative orders based on stale values. Existing lifecycle state still needs processing.

Warm up causal EWMAs before trading. Express warmup in **elapsed simulation time**, not event count, because event rates vary. The warmup duration should be one of the parameters measured from feature stabilization; do not infer it from the bundled sample's 95.8-minute duration.

There is no reliable end-of-file signal available to the strategy before the final row, and the engine performs an additional pending-action activation after that row. Consequently, “flatten in the final N seconds” is not a robust general strategy unless the organizers explicitly supply the private tape horizon to the strategy. The primary defense against terminal markout is to keep normal inventory modest and avoid accumulating positions that require a special close. fileciteturn0file0

### Event-driven pseudocode

```text
initialize:
    inventory = 0
    order_map = {}
    active_bid_id = None
    active_ask_id = None
    EWMA flow state
    previous market best bid/ask/depth = None
    warmup_start = None

on_order_book_change(snapshot, trades):

    now = snapshot.timestamp_us

    extract market-only orders
    find market best bid/ask
    if either side empty:
        update harmless flow state
        return

    aggregate market depth at best bid and best ask

    compute QI

    if previous best state exists:
        compute correctly signed best-level OFI

    signed_trade_flow = 0
    for trade in trades:
        if trade does not involve user:
            ask maker -> +qty
            bid maker -> -qty

    update bounded EWMA flow/scale
    update z = selected causal score

    reconcile visible own orders:
        find queue-ahead quantity for active quotes
        do not infer cancellation merely because an order is outside 20 ticks

    if not warmed up:
        save current market state
        return

    compute:
        long_worst_case
        short_worst_case
        bid_quality
        ask_quality

    BID SIDE:
        if live/pending bid exists:
            if inventory risk OR strongly adverse bid_quality
               OR quote materially stale:
                if no cancel already pending:
                    cancel_order(id)
                    set cancel_pending
            else:
                KEEP order; preserve FIFO
                optionally reduce qty via modify if risk requires
        else:
            if bid_quality >= add_threshold
               AND worst-case long exposure + desired_qty <= op_limit:
                    id = send LIMIT buy at market best bid
                    reserve pending quantity immediately
                    record lifecycle

    ASK SIDE:
        symmetric logic

    optional risk valve:
        if inventory near operational bound
           AND no conflicting IOC pending:
               send small risk-reducing IOC only

    save current market best/depth

on_private_order_update(event):

    lookup order metadata

    if ACCEPTED:
        state = accepted

    elif PARTIALLY_FILLED:
        q = event.filled_quantity
        apply signed inventory change exactly once
        remaining = event.remaining_quantity
        keep order live

    elif FILLED:
        q = event.filled_quantity
        apply signed inventory change exactly once
        remaining = 0
        mark terminal
        clear corresponding active quote id

    elif CANCELED:
        remaining = 0
        release reservation
        mark terminal
        clear corresponding active quote id

    elif MODIFIED:
        remaining = event.remaining_quantity
        clear modify_pending

    elif REJECTED:
        if rejected new order:
            release reserved pending quantity
            mark terminal
        else if failed cancel/modify:
            retain live exposure
            clear only that pending action flag
```

### Initial parameter search space

Keep the initial search deliberately small.

| Parameter | First search | Rationale |
|---|---|---|
| Signal | none, QI, OFI, market–market trade flow | Mechanism identification before combination |
| Signal threshold | empirical quantiles such as 50/70/85th percentile of absolute signal | Avoid unit-specific arbitrary constants |
| Soft inventory | 25, 50, 75 lots | Fractions of documented ±100 free band |
| Base size | 1 lot plus 1%, 2.5%, 5% of median best depth | Detect size dependence/replay artifacts |
| Quote position | best only initially | Minimizes degrees of freedom |
| Persistence | always persist unless adverse/risk vs immediate threshold cancellation | Directly tests FIFO value |
| Flow EWMA horizon | short/medium/long measured in elapsed milliseconds/seconds | Must be fitted to event dynamics |
| Risk IOC | off/on | Isolate whether crossing merely hides inventory problems |

The signal quantiles, EWMA horizons, and depth-based sizing require actual Arena measurements. The inventory points are theoretically motivated only by the penalty boundary. No value in this table is presented as calibrated.

## Minimal experiment programme

The objective is not to maximize the number of backtests. It is to distinguish spread capture, selection skill, directional alpha, queue effects, and replay artifacts with the fewest runs.

### Validation protocol

Replay from the start of the tape for every scored window so outstanding orders and the book are reconstructed causally. Do **not** cut a CSV at a desired validation timestamp and treat the resulting empty initial book as valid. The supplied documentation explicitly warns that orders submitted before the boundary may still be resting later. fileciteturn0file0

Define four different concepts explicitly:

- **Book reconstruction period:** all earlier events are replayed.
- **Feature warmup:** signals update, trading disabled.
- **Trading activation:** strategy may place orders.
- **Scoring window:** PnL attribution begins from a defined cash/inventory baseline.

For a clean evaluation window, either begin trading at the scoring boundary with zero position, or if testing a continuously operating strategy, carry real position and cash across the boundary and score only incremental PnL with boundary inventory marked by the same executable-sweep convention. Do not silently reset inventory while retaining a book produced by earlier strategy interaction.

For forward labels used in signal research, leave a gap of at least the prediction horizon plus the 5 ms send latency between training labels and the start of the next split. Random event shuffling is invalid because the process is stateful and temporally dependent.

The bundled sample has already been inspected at aggregate level and its provenance is unresolved, so it should be considered **development data**, not a pristine private-style holdout. fileciteturn0file0 Before touching the final chronological segment with model decisions, predeclare the candidate family and parameter grid. Record every trial. A practical competition rule is to allow one final untouched chronological block per public data set and inspect it only after the shortlist is frozen; after inspection, it becomes development evidence and must not be recycled as “unseen.”

### Discriminating experiment matrix

| Priority | Experiment | Baseline / ablation | Success criterion | Reject / downgrade if | What it identifies |
|---|---|---|---|---|---|
| **A** | No-trade lifecycle/accounting run | none | zero trades, zero penalty; expected terminal bookkeeping | any unexpected activity/accounting discrepancy | Harness correctness |
| **B** | One-lot two-sided best passive maker | no trade | positive incremental PnL in multiple later blocks; no penalty | losses persist across blocks | Whether spread capture exists at all |
| **C** | Same maker with conservative inventory skew | B | lower drawdown/terminal cost with little PnL loss, or higher net PnL | skew only suppresses profitable fills | Inventory-control value |
| **D** | Add QI withdrawal gate only | C | post-fill markout improves and net PnL increases on later blocks | fewer fills but no net improvement | Whether imbalance reduces adverse selection |
| **E** | Replace QI with OFI | C/D | incremental improvement beyond QI or better stability | effect disappears out of time | OFI value |
| **F** | Add signed market–market trade flow | best of D/E | independent incremental PnL / markout improvement | redundant with QI/OFI | Trade-flow information |
| **G** | Persistent queue vs aggressive cancel/requote | same signal | persistence improves PnL per quoted time or fill economics | queue age has no measurable value | FIFO economics |
| **H** | One-lot vs scaled size | best strategy | roughly stable PnL per lot / markout | returns explode only at large size | Replay artifact |
| **I** | Same signal, IOC execution | no-trade and passive version | positive net PnL after crossing in several blocks | raw prediction exists but IOC loses | Whether alpha pays spread |
| **J** | Simple logistic/linear predictor | best rule score | out-of-time execution PnL improvement, not just AUC | accuracy improves but PnL does not | Whether learning adds useful information |

A candidate should normally be stopped after **two qualitatively different chronological validation blocks** show the same economic failure. For example, if QI predicts mid moves but both IOC execution and passive adverse-selection filtering fail to improve net PnL, further coefficient tuning is unlikely to rescue the mechanism. Conversely, promote complexity only when residual diagnostics expose a specific missing relationship: e.g., QI effect is strongly nonlinear by spread state, or OFI adds material conditional information after QI.

### Required diagnostics

For every serious strategy, save at least:

\[
\Delta PnL = PnL_{\rm candidate}-PnL_{\rm matched\ baseline},
\]

net PnL by chronological block, maximum drawdown at a stated sampling interval, final inventory, time-weighted \(|I|\), time outside ±100, penalties, terminal markout contribution, maker/taker quantity, number of matches separately from distinct filled order IDs, acceptance/rejection counts, cancel requests/confirmations/failures, fill waiting time, queue ahead at placement and fill, and post-fill markout.

Compute maker post-fill markout at fixed elapsed horizons such as \(h\):

For a passive buy at \(p\),

\[
M^{buy}(h)=V_{t+h}-p,
\]

and passive sell,

\[
M^{sell}(h)=p-V_{t+h},
\]

where \(V_{t+h}\) should be a clearly defined causal reference such as future mid, weighted mid, or—preferably for economic relevance—small-size executable liquidation price. Report several horizons that bracket 5 ms and typical quote lifetimes; choose them only after inspecting event-time distributions, not by guessing.

Interpret the diagnostics as follows.

**Predictive but untradeable:** signal bucket returns or next-price classification are monotone, but IOC PnL is negative and passive fill-conditioned markout does not improve. The forecast is smaller than spread/latency/queue costs.

**Spread capture erased by adverse selection:** gross maker spread earned is positive, but post-fill markout becomes substantially negative within the chosen horizon and net PnL is weak. Signal-conditioned withdrawal is then the right improvement, not more size.

**Directional sample dependence:** most profit comes from one long inventory direction or a small number of time blocks; inventory-weighted market drift explains PnL. Rerun with tighter inventory and report long-versus-short fill economics separately.

**Replay-size artifact:** PnL grows much faster than linearly with submitted size, one-lot returns are poor, or your orders constitute a large fraction of available liquidity. Because future external instructions do not react to you, this is competition-model exploitation with dubious private robustness, not strong evidence of a stable microstructure edge. fileciteturn0file0

**Lifecycle bug:** orders become permanently “in flight,” reservations never release, rejected cancels are interpreted as canceled, or trade count collapses after an early event. Inspect private states before declaring the alpha weak. The bundled trend-follower bug is a concrete warning that this failure mode is real in the supplied codebase. fileciteturn0file0

**Terminal-accounting dependence:** a large share of final PnL appears only in the last result point, terminal inventory is large, or the result changes sharply with inventory but not trading cashflow. Report cash-before-mark, inventory sweep markout, and any post-last-row fills separately.

Do not use `pnl_se` as a significance test. The local implementation computes a scaled standard deviation of one-second increments and does not correct for autocorrelation, strategy selection, or repeated testing. Likewise, `result.json["fills"]` counts distinct user order IDs that filled at least once, not match events. fileciteturn0file0

## Competition execution plan

### First hour

**Minutes 0–10:** lock down the environment before alpha work. Confirm the downloaded/public data hash, event span, current code revision, latency/risk configuration, and submission constraints. Run a no-trade sanity check. Do not use the buggy supplied trend follower as the primary performance baseline.

**Minutes 10–25:** implement or verify the common lifecycle engine: order map, private fill accounting, pending-send reservation, pending-cancel semantics, partial fills, rejection handling, market-only best depth, and one-lot inventory limits. This code is shared by every candidate and has higher expected value than adding another feature.

**Minutes 25–40:** run the one-lot passive baseline on a predefined development prefix, then the same maker with inventory skew. Inspect detailed logs for a short diagnostic portion rather than generating massive logs for every run. The key question is whether fills exist and whether maker post-fill markouts are tolerable.

**Minutes 40–55:** test **exactly one** predictive overlay—best queue imbalance—against the same baseline. Use it first as a withdrawal/participation filter, not as a directional IOC trigger. Compare fill rate, post-fill markout, inventory, and PnL delta.

**Minutes 55–60:** freeze a working fallback version that has passed a full local run and basic sandbox/file-size checks. If public submission infrastructure is available, use at most one submission as an operational smoke test: import validity, sandbox acceptance, runtime, and gross consistency. A public score is useful evidence but should not become an excuse for leaderboard-driven parameter search.

### Remaining four hours

During the **second hour**, establish whether QI, OFI, or trade flow has the best incremental value. Do single-feature ablations, not a combinatorial grid. In parallel, run persistence versus cancel/requote to measure the FIFO contribution. At the end of this hour, pick one signal family.

During the **third hour**, stress the selected maker across chronological blocks, small sizes, and inventory limits. This is where most superficially attractive strategies should be killed. If one-lot performance vanishes outside the first block, stop tuning it. If profits depend on large size, revert to the smaller robust configuration.

During the **fourth hour**, only if the signal has shown stable execution-aware value, test one more sophisticated step: either a two- or three-feature linear/logistic predictor **or** a cost-gated IOC overlay. Do not do both unless evidence is unusually clear. A learned model is justified only when the rule-based residuals indicate additive information and the coefficients can be embedded legally in the single file. The complete server allowlist and exact status of embedded trained parameters remain organizer questions in the supplied specification. fileciteturn0file0

During the **final hour**, stop strategy invention. Run at least one complete backtest of the intended final file with production logging settings, check runtime and memory, inspect penalties, final inventory and EOF fills, verify that exactly one `BaseStrategy` subclass is selected, verify file size and imports, and preserve a known-good fallback. Use remaining public submissions primarily to verify the exact final artifact rather than to search parameter combinations. The supplied competition description allows ten submissions per round and says private backtests, not public evaluation, determine scoring. fileciteturn0file0

The supplied scoring description is

\[
0.8z_1+1.0z_2+1.0z_3+1.2z_4,
\]

with each \(z_r\) based on private-round PnL across teams. That description came from Dashboard Info carried into the local knowledge document; the authenticated page was not independently verified in the supplied review, and details such as the variance convention and zero-dispersion behavior remain unspecified. It should guide robustness toward later rounds, not encourage false precision about score optimization. fileciteturn0file0

## Strategy decisions, escalation rules, and evidence base

The concrete build order is:

1. **Lifecycle-safe, one-lot passive maker with inventory control.**
2. **QI adverse-selection gate with queue persistence.**
3. Substitute/test **OFI and signed external trade flow**.
4. Combine only the features with independent out-of-time contribution.
5. Add a learned linear predictor or speculative IOC only after the simple architecture has earned that complexity.

What should be deferred is equally important. Do not calibrate an Avellaneda–Stoikov or GLFT intensity model before you have measured Arena-specific fill rates versus queue position and quote state. Avellaneda–Stoikov's optimal quotes arise from a Brownian reference-price model and distance-dependent execution intensities; GLFT extends that stochastic-control framework under inventory constraints. citeturn446822search6turn446822search4 The Arena already gives richer discrete FIFO state, so an empirical fill/adverse-selection table is both easier to estimate and closer to the mechanism you actually trade.

Do not begin with a full microprice Markov model either. The Stoikov microprice is a legitimate short-horizon estimator and comes with an inspectable reference implementation. citeturn149961search3turn169470search1 But the fast competition path is to test whether its fundamental ingredients—spread and imbalance—predict **executable outcomes** before fitting transition matrices.

Queue-reactive modeling is more useful here as a conceptual guide for diagnostics. Huang, Lehalle and Rosenbaum model order-flow intensities as functions of the queue state and use the framework for simulation and execution analysis. citeturn149961search4turn149961academia10 Given Arena's direct L3-style visible FIFO information, you can estimate empirical fill probability and adverse-selection conditional on queue state without reproducing their full stochastic model.

A learned model deserves promotion only if all of the following are observed on chronological validation: the simple features have stable causal relationships with future executable price or fill quality; multiple signals contribute beyond one another; a linear/logistic model improves later-block **net PnL** relative to the best rule baseline; and the gain survives one-lot sizing and reasonable inventory caps. Cartea et al.'s empirical work shows why order-book imbalance can improve liquidity provision by reducing adverse selection, while later work on market making with alpha signals explicitly separates the use of predictive signals for adverse-selection control, directional trading and inventory management. citeturn149961search6turn149961search11 That is exactly the conceptual decomposition to preserve here.

The recommendation would change materially under three findings. If passive baseline post-fill markouts are persistently disastrous but the signal predicts moves substantially beyond spread and latency cost, promote cost-gated IOC to the primary strategy. If passive spread capture is strong even without signal and alpha filters merely reduce good fills, simplify to the inventory-controlled maker. If fill probability depends overwhelmingly on queue state and stale queue positions generate most profit, invest the remaining complexity budget in queue-aware persistence/fill modeling rather than predictive price modeling.

The strongest competition strategy is therefore not “the most advanced microstructure model.” It is the smallest mechanism whose **net executed edge** survives latency, FIFO, inventory, terminal sweep valuation, chronology, small-size stress, and private-data uncertainty. The current evidence supports starting with signal-conditioned passive provision because it is the candidate for which the Arena's unusually rich queue observation and deterministic execution mechanics provide the clearest path from hypothesis to falsifiable, low-cost experiment.