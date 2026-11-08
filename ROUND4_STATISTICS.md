# Round 4: distribution reconstruction

The strongest new candidates are **Poisson clocks at 180, 54, 8, and 12 orders/s;
rounded lognormal passive quantities with log-SD 1.8; and uniform ladder-size
jitter of ±25%**. Conditional geometric price-placement laws also fit extremely
well. Several other patterns admit useful approximations without identifying an
original sampling rule.

**Completeness audit:** the first pass was mainly a distribution-by-distribution
survey. The expanded checks in sections 7–13 below cover joint dependence,
uncertainty, exact native book states, and failures of the proposed laws. They
also identify a missing 15-lot event stream and quantify an unexplained passive
population. The subsequent mechanism audit in sections 14–18 largely explains
that population's size distribution, fits conditional cancellation hazards, and
tests latent-price and regime-transition alternatives. The complete generator
is still only partially identified. Sections 19–22 continue with provider-order
capacity, batch-scale dynamics, cancellation waves and joint price-placement laws.

Run the complete analysis with:

```bash
uv run python round4_statistics.py > /tmp/round4-statistics.json
```

The [script](round4_statistics.py) reads the original Round 4 CSV, reconstructs
quotes through the native simulator, prints all fitted models and diagnostics,
and writes a self-contained [diagnostic figure](logs/round4-statistics.html).
It uses existing dependencies and creates no replacement market tape. Data
fingerprints and provenance are in [the earlier reconstruction](ROUND4_GENERATOR.md).

The deeper audit is separately reproducible:

```bash
uv run python round4_joint_statistics.py > /tmp/round4-joint-statistics.json
```

Its [source](round4_joint_statistics.py) reuses the earlier analysis and the native
simulator, and writes [joint diagnostic charts](logs/round4-joint-statistics.html).
It records all post-event quotes, fill times, and 50 ms book samples in memory;
the reproducible run does not depend on exploratory files in `/tmp`.

The remaining-mechanism investigation is also reproducible from the original tape:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python round4_mechanisms.py > /tmp/round4-mechanisms.json
```

Its [source](round4_mechanisms.py) shares the native replay, additionally observes
queues before ladder roots, and writes [mechanism diagnostic charts](logs/round4-mechanisms.html).
It includes all fitted alternatives, categorical hazard coefficients, parameter
stability checks and the bounded random-stream search. The thread limits avoid
numerical-library oversubscription; they do not change the statistical models.
The same command now also writes [coupled-state diagnostics](logs/round4-state-statistics.html)
and includes the additional results under `scheduler`, `scale_dynamics`,
`cancellation_waves` and `reference` in its JSON output.

## How to read the evidence

`D` below means the maximum absolute difference between empirical and model CDFs.
For example, `D=0.003` means a maximum probability discrepancy of 0.3 percentage
points. Small discrepancies are encouraging, but different sample sizes and
conditioning rules prevent treating the entire table as one ranking.

Quantities and price depths use **discrete probability masses**, accounting for
rounding and the lower clamp. Time gaps and lifetimes use continuous densities
in seconds. Model likelihoods are compared only on the same observations and
support. Higher log likelihood / lower negative log likelihood is better.

This is exploratory reconstruction on one tape. Thresholds and candidate
constants were investigated using this tape; the time halves are stability
checks, **not untouched holdouts**. Regime labels sometimes use future events
within the same second or ten-second block. No post-selection significance
claims, calibrated p-values, or profitable trading claims are made.

## 1. Quantity distributions

### Ordinary IOC quantities: the original result survives stronger comparisons

Exclude the 1,490 periodic 160-lot children, retaining the 66 isolated 160s.
There are **56,955** remaining IOC quantities.

| Candidate, rounded and clamped to at least 1 | Fitted parameters | D | Negative log mass/order |
| --- | --- | ---: | ---: |
| Lognormal | median 59.9809, log-SD 1.40049 | **0.002913** | **5.849290** |
| Weibull | shape 0.71233, scale 120.795 | 0.062241 | 5.929288 |
| Gamma | shape 0.62302, scale 256.791 | 0.107336 | 5.983722 |
| Exponential | mean 159.988 | 0.191898 | 6.073421 |

The simple expression remains:

```python
q = max(1, round(rng.lognormal(log(60), 1.4)))
```

Its fixed-parameter `D=0.002963`. Replacing rounding with flooring, then refitting,
costs **43.14 log-likelihood nats**, and gives `D=0.005821`. This is evidence about
the discretization, not just the continuous family.

Fits remain similar by side and placement regime: medians 59.70–60.91 and log-SDs
1.391–1.410. Lag-one log-size correlation is 0.0041; size versus next waiting time
has Spearman correlation 0.0029, and size versus aggressiveness −0.0007. Those
diagnostics support a largely independent quantity draw, without proving full
independence.

### Background passive quantities: another very clean lognormal component

The full limit-order population mixes ordinary flow with extra liquidity around
40–60 and 100–400 lots. To avoid fitting those bumps as noise, use quantities
**at most 20 or at least 600**: **641,853** observations. The likelihood is
explicitly conditioned on that selection; it does not pretend the middle is
missing at random.

| Conditional candidate | Parameters | D | Negative log mass/order |
| --- | --- | ---: | ---: |
| Rounded lognormal | **median 14.2759, log-SD 1.79906** | **0.000927** | **3.062695** |
| Rounded Weibull | shape 0.60917, scale 60.6516 | 0.061127 | 3.103967 |
| Rounded gamma | shape 0.53665, scale 212.394 | 0.062745 | 3.165709 |
| Rounded exponential | mean 128.853 | 0.240867 | 3.350456 |
| Floored lognormal | median 16.3945, log-SD 1.70366 | 0.016508 | 3.065355 |

The effective candidate is:

```python
q_background = max(1, round(rng.lognormal(log(14.28), 1.8)))
```

The **1.8** shape is strikingly stable: six 1,000-second fits give 1.7960–1.8031.
The median varies from 14.175 to 14.404. First-/second-half fits give medians
14.193/14.359 and `D=0.000585/0.001370`.

This is strong evidence for a component, not a universal law for all limit orders.
The effective median is not 15; no upstream scaling operation explaining 14.28
was identified. Selection boundaries were explored, and small contamination can
remain. The fit extrapolates approximately **1,072,291** background orders from
the selected tails, versus 1,170,078 total limit inserts.

### Ladder quantities: bounded uniform jitter, not a lognormal

There are 10,662 conservatively identified ladder chains. Their overall sizes mix
different scales, so fitting one distribution to all quantities is misleading.
Instead, inspect the ratio `R=max(q)/min(q)` within each chain; the unknown common
scale cancels.

For independent `Uniform(a,b)` quantities in a chain of length `n`,

```text
P(R <= r) = (r-1)^(n-1) * (b^n/r^(n-1) - a^n) / (b-a)^n
```

on `1 <= r <= b/a`, with CDF zero/one outside. Weight this CDF by the observed
chain-length frequencies. Fitting a symmetric relative width gives:

| Check | Relative width | D |
| --- | ---: | ---: |
| Fixed candidate | **0.25** | 0.015588 |
| Fitted to all chains | **0.25047** | 0.013955 |
| First half | 0.24950 | 0.013212 |
| Second half | 0.25148 | 0.014592 |
| Competing multiplicative lognormal | log-SD 0.15173 | 0.093862 |

A plausible expression is `round(batch_scale * Uniform(0.75,1.25))`.
The inferred endpoints are relative to an unidentified scale; equivalent
rescalings of the interval cannot be distinguished. This diagnostic ignores
integer rounding, which affects low quantities. It retains all chains, including
five with ratios above 1.7 that may combine different scale populations.

Only **5/10,662** ratios exceed 1.7. The fitted lognormal alternative predicts
about **6.59%** above 1.7, clearly missing the bounded shape. Its CDF is evaluated
with 200,001 fixed-seed reference draws, so its quoted error has Monte Carlo noise.
The uniform CDF is analytic and checked against numerical integration.
Within individual length groups the discrepancy is about .014–.047, largest for
six-order chains. Bounded jitter is better supported than an exact IID uniform
law for every chain; integer rounding and changing within-chain scales can matter.

## 2. Arrival clocks

A pooled distribution hides the clearest constants. Ordinary IOC waiting times
pooled across the whole tape fit a Weibull with shape 0.9511 (`D=0.003454`) better
than one exponential (`D=0.018731`). After separating placement regimes, the
Weibull/gamma shape parameters become essentially **one**.

| Stream | Exposure | Events | Fitted rate/s | Simple candidate | Candidate D | Gap CV |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| Calm ordinary IOCs | 3,610 s | 28,759 | 7.9665 | **Poisson(8/s)** | 0.004428 | 1.0003 |
| Turbulent ordinary IOCs | 1,200 s | 14,300 | 11.9167 | **Poisson(12/s)** | 0.008923 | 1.0012 |
| Background limits, inferred by thinning | 5,900.4 s | 20,076 selected | 180.234 | **Poisson(180/s)** | 0.003719 on selected clock | 1.0024 |
| Limits during quiet windows | 58.8 s | 3,196 | 54.3537 | **Poisson(54/s)** | 0.015799 | 1.0063 |

For a Poisson clock, the candidate interarrival law is
`rng.exponential(scale=1/rate)`. The quiet rate is consistent with
**180 × 0.3**.

Calm/turbulent labels use ten-second blocks where the fraction of ordinary IOCs
priced at least two ticks through the opposite touch is `<0.3` / `>0.6`.
Blocks touching a quiet window or its following ten seconds are excluded.
These thresholds are exploratory; the labels are not verified latent states.
The clock analysis concatenates selected exposure windows, removing excluded
time; its gap distribution relies on treating those selected intervals as
instances of the same stationary process.

Count variance/mean in ten-second calm/turbulent blocks is **1.0111/0.9974**.
Gap lag-one correlations are **0.0067/−0.0099**. First-/second-half rates are
**7.9754/7.9577** and **11.9344/11.8964**. Gamma and Weibull add parameters without
meaningful likelihood gains; AIC slightly prefers exponential in both regimes.

The background-limit estimate uses quantities **≥600**, above every detected
ladder quantity. The fitted background mark law gives probability **0.0188781**
of this event. Its observed clock is 3.40248/s; dividing by the tail probability
gives **180.234/s**. First-/second-half implied rates are 178.603/181.862.
This extrapolation assumes the fitted size law applies to background orders and
that the size selection independently thins their arrival process.

## 3. Placement distributions

These are effective laws relative to the reconstructed touch. Conditioning on
an unchanged midpoint over an entire second is retrospective and can select a
different distribution from the producer's unobserved reference-price sampler.
Negative distances and missing quotes are excluded explicitly, not clamped.

### Small passive orders in unchanged-midpoint seconds

For quantities ≤20, there are **103,456** nonnegative depths behind the own-side
touch. The fitted law is:

```text
P(depth=0) = 0.557599
depth | depth>0 ~ Geometric(p=0.875225), on {1,2,3,...}
```

`D=0.000315`. Competing single geometric, Poisson, and rounded exponential
distributions give `D=0.106645`, `0.045622`, and `0.031547` respectively.
First-/second-half estimates are `(p0,p)=(.558759,.876344)` and
`(.556355,.874033)`, making **p0≈0.56 and p≈0.875** useful effective constants.

The positive tail falls by roughly **1/8 per extra tick**. The parameters change
with state: when the within-second midpoint range is at most two ticks,
`p0=.546932,p=.828434,D=.000873`; above two ticks,
`p0=.369281,p=.417713,D=.015006`. A single global placement law misses this.

### Ordinary IOC aggressiveness in unchanged-midpoint seconds

On **6,828** nonnegative distances through the opposite touch, with 35 negative
observations excluded:

```text
P(distance=0) = 0.524458
P(distance=1) = 0.430434
otherwise distance = 1 + Geometric(p=0.298161)
```

The tail probability is 0.045108, and `D=0.000855`; a single rounded exponential
gives `D=0.067325`. The simple tail parameter **p≈0.3** is plausible, but only
308 tail observations support it. The tail estimates across halves are
0.2837/0.3165. Mixture weights are condition-specific, not recovered universal
probabilities.

## 4. Cancellation lifetimes

For **1,169,997** observed limit-order lifetimes:

| Family | Parameters, seconds | D | Mean log density |
| --- | --- | ---: | ---: |
| Lognormal | median .296001, log-SD 1.072008 | **.019957** | **−.271078** |
| Weibull | shape .903754, scale .502419 | .064529 | −.361956 |
| Gamma | shape .978160, scale .546803 | .075472 | −.374092 |
| Exponential | mean .534860 | .077153 | −.374250 |

The lognormal is a useful pooled approximation, but its roughly two-point CDF
error persists in separate time windows. It is materially less convincing as an
exact rule than the quantity fits. Accounting for the 81 terminal right-censored
orders changes its median only to .296015 and log-SD to 1.072041.

Conditional fits change. For quantities ≤20 in low-/high-IOC-penetration periods,
empirical median lifetimes are **.3272/.2283 seconds**. Gamma fits the low group
better than lognormal; lognormal fits the high group better, with log-SD about
**1.0022** and `D=.011840`.

Supplementary regressions find effectively no quantity exponent after excluding
the extra-liquidity size band: `log(life)` versus `log(quantity)` slope −.000296.
The residual log-SD is near one but its distribution remains asymmetric. Adding
a linear depth effect does not repair the mismatch. These checks did not recover
a simple multiplicative lifetime rule; they are not included in the main audit's
model table.

Neither an observed lognormal-like marginal nor a later no-op cancel establishes
that every lifetime was drawn in advance. Conditional timers, state-triggered
cancellations, and mixtures remain observationally plausible. A universal
advance-drawn lognormal timer should not be treated as a recovered fact.

## 5. Episodes, pauses, and bursts

| Pattern | Fit / candidate | Evidence and limitation |
| --- | --- | --- |
| Quiet-window duration | Approximately **fixed 3 s** | 28 windows; mean 3.016 s, SD .054 s. Boundary inference contributes error. |
| Quiet-window start gaps | Approximate `Uniform(150,300)` | **Weak:** 27 gaps, D=.2421, and two gaps below 150. Not an exact supported rule. |
| Periodic episode length | `DiscreteUniform(21,...,60)` children | 37 episodes; mean40.27, range22–58, D=.08784. Compatible with a `Uniform(10,30)` second duration followed by a .5s clock; bounds/rounding unidentified. |
| End of episode to next start | `Exponential(mean150 s)` | 36 waits; fitted mean142.79 s, candidateD=.10868. Plausible but weak. |
| Episode side | Bernoulli(.5) | 21 buy /16 sell episodes; too few to identify a small bias. |
| Detected ladder start gaps | Lognormal approximation | median .08931 s, log-SD1.4613, D=.05260; gap CV5.98 and serial correlation .163. Trigger/regime mixing is more plausible than an IID clock. |

Quiet windows are detected from low insertion counts and refined with a
180→54→180 Poisson change-point model. The separate interior-rate diagnostic
uses a conservative 2.1-second portion of each detected window. The resulting
three-second duration estimate depends on that detector and refinement model;
the approximately two-second description in the earlier market-structure notes
does not describe the whole detected low-rate interval.

Ordinary IOC arrivals show a transient surge after quiet periods. The best of
three equal-parameter intensity models is a **finite triangular pulse**:

```text
lambda(t) = b + A * (1 - (t-d)/T),  d <= t <= d+T
lambda(t) = b,                     otherwise
b=9.336/s, A=44.693/s, T=3.125 s, d=.1216 s
```

On identical 0.1-second count bins aligned to estimated quiet ends, this beats an
exponential-decay pulse by **46.33 likelihood nats** and a rectangle by **76.54**.
All have four fitted parameters. This recovers an intensity shape, not exact
constants; uncertain alignment and pooled heterogeneous bursts can produce a
similar shape.

## 6. Price changes and jumps

The price observations are the latest **pre-insert midpoint** carried forward
to a one-second grid. They ignore intervening cancellation effects until the next
insertion and are a quote proxy, not the hidden reference price.

Pooling regimes gives poor simple fits. Among 5,998 one-second returns, 25.31%
are zero. Rounded Normal/Laplace/Student-t give `D=.2221/.1138/.0581`. Adding an
explicit zero atom improves the Student-t discrepancy to .03944 but still leaves
substantial structure.

Conditioning and the correct price lattice matter:

| Selected population | Candidate | n | D |
| --- | --- | ---: | ---: |
| Calm blocks, both endpoint spreads one tick | Integer-rounded Laplace(location−.02227, scale.92771) | 2,858 | .010903 |
| Same, simple candidate | **Integer-rounded Laplace(0,1)** | 2,858 | .014450 |
| Turbulent blocks | Half-tick-rounded Normal(mean−.41482, SD8.48133) | 1,080 | .015752 |

With one-tick endpoint spreads, both midpoints are half-integers, so their
difference is an **integer**. Using a half-tick distribution there creates a
false missing-mass problem. The fixed calm Laplace candidate predicts 39.35%
zero returns, versus 39.54% observed, and its half-period D values are
.02110/.01712. A rounded Normal in that same sample has D=.05244.

These are promising conditional observable laws. Endpoint selection and
retrospective regime labels change the sample, and returns remain dependent;
none establishes an IID latent-price process.

For 28 quiet-end jump proxies, a Normal fit has mean **3.64**, SD **62.60** ticks,
and D=.09071. A simple **Normal(0,60)** gives D=.11791. Normal and Laplace differ
by only .025 likelihood nats/jump: this sample cannot distinguish them reliably.
Jump magnitudes compare local median quotes before and after estimated quiet
ends, so placement of the measuring windows also matters.

## 7. Coverage audit: what has actually been checked

“Every possible pattern” is not a finite statistical claim: a single trace admits
many observationally equivalent generators. The useful standard here is coverage
of every raw field, the observable event lifecycle, major conditional populations,
and the most consequential joint dependencies.

| Area | Checks performed | Status / unresolved part |
| --- | --- | --- |
| Schema, IDs, timestamps, event types | All rows, monotonicity, consecutive IDs, cancel linkage, terminal censoring, short-gap operation pairs | Serialization formula still unidentified; 1 µs excess has multiple causes |
| Ordinary IOC quantities | Discrete family comparisons, floor/round, sides/regimes, time halves, block bootstrap, extreme exceedances | Strong rounded-lognormal candidate; seed and draw order unknown |
| Passive quantities | Conditional likelihood outside mixture bumps, alternatives, halves, bootstrap, extreme tails, transferred ladder components | Most remaining size excess explained by shared ladder mark laws; individual membership unidentified |
| Arrival times | Exponential/gamma/Weibull/lognormal, block widths 2–60 s, count scales .1–10 s, cross-stream correlations, alternative state labels | Poisson approximation works locally; whole-tape stationary independence does not |
| Order direction | Buy frequencies, runs, lags 1–100, Bernoulli/Markov comparison, causal passive-flow covariates | Passive coin law strong; IOC latent direction still incompletely explained |
| Ladder structure | Exact and neighboring clocks, skipped levels, lengths, joint rounded jitter/scale likelihood, pre-root queues, competing trigger hazards | Two size modes and state dependence recovered approximately; exact trigger/termination and scale dynamics unresolved |
| Placement prices | Discrete atom/geometric alternatives, side/state conditioning, missing/negative accounting | Effective touch-relative laws; source reference price unidentified |
| Cancellation lifecycle | Marginal families, censoring, fill delays, conditional hazards, time transfer, interval resolution, first-passage barriers, clock phases, constrained permutations | State-dependent hazard fits better; latent timers and causal triggers remain observationally ambiguous |
| Periodic executions | Exact timestamps, lengths, sides, start/idle gaps, alternative duration families | 37 episodes limit inference about scheduling and duration bounds |
| Quiet/turbulent regimes | Detector sensitivity, censored dwell likelihoods, Poisson-emission HMM, quiet timing/profile sensitivity, pulse shapes | Approximate 120 s calm waiting scale; exact quiet-gap uniform law fails, labels and transition process unresolved |
| Price process | Marginal/lattice fits, exact post-event states, moments, causal response, OU/AR/oscillator alternatives, innovations, direction controls | Momentum transfers; single fixed-level OU and exact oscillator not established; reference price unidentified |
| Fills, queues, spreads | Quantity conservation, per-order fill outcomes, target queues, exact time weighting, 50 ms depth summaries | Derived matching outcomes checked; not falsely treated as independent generator draws |
| Timing search | Full-data exact pairs on 24 prespecified delays from 1 µs to 2 s; additional sampled local scans | Finite search; arbitrary frequencies, nonstationary clocks and weak components not ruled out |
| Validation limits | Numerical self-checks, full native replay, temporal transfer, fixed-seed block bootstrap, alternative selectors | No second independent tape; model-search and detector uncertainty not fully calibrated |

A bounded seed/stream search is described below; it is not an exhaustive search
over generators, distributions or frequencies, or proof of unique source-code
recovery. No competition submission or strategy modification is part of this analysis.

## 8. Parameter uncertainty, tail checks, and temporal transfer

Resampling **60 whole 100-second blocks**, with **128 bootstrap replicates**, gives
these approximate 95% percentile intervals. They are conditional on the chosen
families and population definitions; they do not include all model-selection or
component-classification uncertainty.

| Parameter | Estimate | Approximate block-bootstrap interval |
| --- | ---: | ---: |
| Ordinary IOC median | 59.9809 | 59.398–60.508 |
| Ordinary IOC log-SD | 1.40049 | 1.39227–1.40799 |
| Background passive median | 14.2759 | 14.194–14.354 |
| Background passive log-SD | 1.79906 | 1.79637–1.80159 |

The simple constants **60, 1.4, and 1.8** remain well supported. A passive median
of 15 does not fit the same selected-component estimate; its effective scale
should not be silently rounded to a nicer number.

First-half parameters transfer well to the second half. For ordinary IOC sizes,
the second-half negative log mass/order is **5.858571** using the first-half fit,
versus **5.858459** after refitting to the second half. For passive selected tails,
the values are **3.066361/3.066346**. This checks temporal stability within the
explored tape, not performance on an untouched dataset.

The tails also fit substantially beyond the central CDF:

| Population and threshold | Observed orders | Model expectation |
| --- | ---: | ---: |
| Background limits ≥1,000 | 9,748 | 9,755.4 |
| Background limits ≥5,000 | 605 | 604.9 |
| Background limits ≥10,000 | 138 | 145.2 |
| Background limits ≥50,000 | 3 | 3.07 |
| Ordinary IOCs ≥1,000 | 1,320 | 1,267.6 |
| Ordinary IOCs ≥5,000 | 39 | 45.1 |
| Ordinary IOCs ≥10,000 | 4 | 7.35 |
| Ordinary IOCs ≥20,000 | 0 | .95 |

The passive expectations use the inferred background count; the IOC expectations
use the fixed median-60/log-SD-1.4 candidate. There is no compelling evidence here
for an additional hard cap. Sparse extremes cannot establish absence of a cap.

## 9. Side laws and robustness of the clocks

Small passive orders give another unusually clean sampling rule:

```python
buy = rng.random() < 0.5
```

For **621,643** limits with quantity ≤20, buy frequency is **.500123**, lag-one
side correlation **−.000463**, and completed same-side runs fit
`Geometric(.5)` with **D=.000567**. Boundary-censored runs are removed. The
largest completed run has length 20. This supports the ordinary passive-flow
component; whole-book flow contains same-side ladder batches and is not IID.

Ordinary IOC directions require a persistent state. Lag-one and lag-two
correlations are **.07995/.07175**; a stationary first-order Markov sign model
would predict approximately **.00639** at lag two. For IOCs penetrating at least
two ticks, the correlations are **.60005/.48137**, and the longest completed
same-side run is 114.

A causal covariate explains some of this. Let `L` be mean new ask depth minus mean
new bid depth, using only small passive orders in the preceding completed 200 ms
bin, with at least three observations on each side. Then a useful effective law is:

```python
p_buy_ioc = clip(0.5 + 0.05 * L, 0.01, 0.99)
```

The fitted slope is **.04796**, with half-period slopes **.04898/.04646** across
51,197 eligible ordinary IOCs. Logistic and probit links fit similarly: the exact
link and clipping bounds are not identified. Lag-one residual side correlation
remains about **.041**, so this is not a complete state model. The covariate is
causal; exclusion of quiet windows is retrospective, and reported comparisons
remain observational.

The arrival-rate constants are robust to several reasonable labels. For state
blocks of **2–20 s**, calm rates range **7.951–7.985/s**, turbulent rates
**11.917–11.984/s**, and candidate exponential discrepancies stay below .009.
Labels derived from a different population—small passive depths—give
**7.928/12.053/s**. These are still book-coupled, retrospective labels, not
independent validation.

At **30/60 s**, state mixing substantially changes count dispersion. Approximate
Poisson timing within a selected state must not be promoted to stationary IID
flow over the whole recording, nor to independence of quantities, signs and prices.

Turbulent-episode detection also matters: changing smoothing and thresholds gives
**31–37 episodes**, with median observed durations **38–54 s**. Under the default
detector, 34 episodes include one still active at tape end; its observed duration
is a lower bound. The **33 complete episodes** average **53.03 s**. Excluding the
boundary-censored episode, conditional rounded Weibull and gamma fits have
**D=.0781/.0899** and similar likelihoods. The detector itself enforces a six-second
minimum and merges short gaps, and excluding incomplete episodes can favor shorter
durations. Neither family is identified as the original duration sampler.

## 10. A previously missed immediate 15-lot stream

There are **710** specifically identified `G`, quantity-15 inserts exactly one
microsecond after an IOC or cancellation:

| Prior event | Identified orders | Side relationship | At current same-side touch | Already-positive target queue |
| --- | ---: | --- | ---: | ---: |
| IOC | 364 | All opposite to the IOC | 364/364 | 364/364 |
| Cancel | 346 | 344/346 match the cancelled order's side | 345/346 | 346/346 |

Before the post-IOC insertion, target-queue quantity has median **958.5**, minimum
2. Before the post-cancel insertion, median is **48**, minimum 1. Thus the native
book does **not** support describing these as repairs of an empty target queue.
Only 95/364 preceding IOCs execute at least the quantity at their original touch.
The purpose of this stream or its relationship to an upstream reference book
remains unknown.

This changes the timestamp inference too. The one-microsecond excess includes
structured event sequences. It is not clean evidence that all such gaps came
from a chronological collision-repair rule.

The full-data exact-delay scan confirms the 2 ms ladder harmonics and 500 ms
execution harmonics. Removing the known periodic IOC children leaves **zero**
ordinary-IOC pairs at 500 ms, 1 s and 2 s. No additional robust clock emerged on
the tested grid; clocks outside that finite grid are not excluded.

## 11. Cancellation is a joint-process problem

Actual fill histories strengthen the case against the tested coarse independent
timer model, while also ruling out a simple deterministic cleanup delay.

All 157,515 fully filled limit orders later receive tape cancels. Their fill-to-
cancel delay has median **107.5 ms**, p90 **526.5 ms**, p99 **1.548 s**. A fixed
immediate post-fill timer is not supported.

For **77,635 ordinary fully filled orders**, compare cancellation within the next
50 ms with the empirical residual-lifetime distribution of other surviving
orders matched on ten-second birth cohort, side, initial depth and size class.
The target order is excluded from its controls, and each control set has at least
30 survivors:

| Sample | Observed next-50-ms cancel probability | Matched-cohort expectation |
| --- | ---: | ---: |
| All eligible full fills | **23.53%** | **12.49%** |
| First half | 23.37% | 12.46% |
| Second half | 23.68% | 12.52% |
| Add birth-queue controls, n=42,888 | 23.74% | 12.30% |
| Also match birth spread, n=31,877 | 21.51% | 11.80% |

Current state also matters before any fill. Among small orders not yet filled at
age 400 ms, born within one tick of midpoint in high-penetration periods, the
next-50-ms cancel probability is **20.60%** when currently within one tick
(n=534), versus **9.15%** at depth `(2,4]` ticks (n=4,732). These orders may fill later.

These associations do not prove that fills or current prices cause cancellations.
Unobserved birth-time state, shared subsequent price paths and upstream tape
conversion are alternatives. They show why matching the marginal lifetime CDF
alone is insufficient for reproducing the joint process.

Ordinary same-price cancellation clustering is modest: 2.487% of tested pairs
cancel within 10 ms, versus 2.015–2.062% across five within-cohort permutations.
Long-lived pairs do not show a clear excess. The striking early ladder examples
should not be generalized to every order. Five permutations are a diagnostic,
not a calibrated significance test.

## 12. Exact native states and rejected price-process hypotheses

The expanded replay records every post-event bid and ask and samples that state
on a 50 ms grid. This removes the earlier pre-insert-midpoint approximation from
the new dynamics checks. Missing-book states are preserved or excluded explicitly,
not replaced by the last complete quote.

Future price changes relate strongly to the preceding completed-bin passive lean.
After excluding intervals around quiet windows:

| Horizon | Regression slope on prior lean | Correlation |
| --- | ---: | ---: |
| .5 s | .9956 | .6282 |
| 1 s | 1.6584 | .6084 |
| 5 s | 3.7115 | .3983 |
| 20 s | 1.9403 | .0962 |

A first-half .5-second regression transfers to the second half with R²≈.360;
retaining quiet/jump windows gives R²≈.294. These are overlapping observational
returns, not independent trials or a trading backtest.

The response builds and then decays. A descriptive curve
`A*(1-exp(-h/fast))*exp(-h/slow)` fitted to first-half slopes gives
`A≈7.60, fast≈3.72 s, slow≈14.00 s`. Its second-half slope RMSE is .274, versus
.372 for a permanent-plateau alternative. Those constants are effective response
parameters; long-horizon half stability deteriorates, and the exact hidden
process remains unidentified. Nonoverlapping-return correlations change from
about **+.48 at 1 s** to **−.10 at 10 s / −.19 at 20 s**, contradicting an IID
increment description in this selected population.

An apparently attractive “future-price oracle” hypothesis fails an important
control. Regressing later returns on aggressive IOC price alone gives a near-unit
two-second slope. After subtracting immediate matching impact and adding IOC
direction and prior passive lean, precise IOC limit price adds little:

| Horizon | Second-half R², side + lean | Add IOC price |
| --- | ---: | ---: |
| .5 s | .47413 | .47617 |
| 1 s | .44424 | .44610 |
| 2 s | .34913 | .35037 |

The near-unit scalar slope was substantially an omitted-variable artifact.
Original IOC request prices are also not directly exposed through the strategy
feed. Neither this regression nor the causal lean establishes a usable future-
price oracle or an exact latent-price sampler.

## 13. Remaining mixture and exact matching outcomes

The count balance exposes a concrete remaining gap. The selected-tail law implies
approximately **1,072,291 background limits**. Removing **63,488** orders in exact
outward 2 ms chains, including two-order chains, leaves **1,106,590** limits—about
**34,299 more** than that background estimate, or **2.9% of all limit inserts**.

This is a model-based excess, not an exact list of classified orders. It is
concentrated around 31–60 and 100–400 lots. Examining skipped-level chains, target
queues and batch-scale variation did not recover a clean trigger or universal
batch-scale law. Singleton/incomplete provision events, additional populations,
and modest component-model error remain possibilities. This gap prevents calling
the entire insertion generator reproduced.

The matching/accounting checks close exactly: passive-maker and IOC-taker
executed quantity both equal **7,707,294**. No order fills more than its original
quantity. Among limit orders, 84.44% never fill, 2.10% partially fill and 13.46%
fully fill; among IOCs the corresponding fractions are 3.78%, 4.95% and 91.27%.
These are replay outcomes from the existing matching mechanism, not independent
sampling laws to bolt onto a generator.

Exact interval weighting of the native book gives a one-tick spread for **80.97%**
of time when both sides exist, versus the earlier insertion-weighted 80.44%.
Both sides are present for 5,996.492 seconds of the observed tape interval;
one or both are absent for 3.501 seconds. On the uniform 50 ms grid, median bid/ask
touch quantities are 530/540, and median eight-tick depths are 4,909/4,893.

These were the gaps motivating the next pass. Sections 14–16 substantially narrow
the extra-flow mixture and conditional cancellation law while testing the remaining
trigger and latent-price hypotheses directly.

## 14. Extra passive flow shares the ladder size components

Allowing skipped price levels while retaining exact same-side 2 ms links recovers
**2,006 additional orders**: **65,494 orders in 21,590 chains**. Nearby delays
1,900/1,998/1,999/2,001/2,002/2,100 µs have only 106–150 links each, versus
43,904 at exactly 2,000 µs. This supports a specific clock, although short chains
can still contain accidental links. **99.56%** of broader chain quantity ranges
are compatible with a common scale and rounded ±25% uniform child jitter.

The chain-length counts are 10,531 pairs, 4,683 triples, 3,174 four-child,
1,630 five-child and 1,494 six-child chains, with 78 longer chains. A geometric
stopping law truncated at six children gives D=.0187 pooled but .1066 for the
high-size mode. It is not a universal termination rule.

For **10,768** feasible, strictly outward chains with at least three children,
fit the joint integer likelihood, integrating over a common latent scale `S`:

```python
child_q = round(S * rng.uniform(0.75, 1.25))
```

| Scale distribution fitted to first-half chains | Parameters | First-half NLL/chain | Second-half NLL/chain |
| --- | --- | ---: | ---: |
| One lognormal | median 51.89, log-SD .4736 | 15.7373 | 15.3802 |
| Two lognormals | medians **45.57 / 214.31**, log-SDs **.1897 / .2331** | **15.1770** | 15.3061 |
| Two lognormals, simple fixed parameters | medians **45 / 215**, log-SDs **.20 / .25** | 15.1809 | **15.2670** |

The fitted mixture weights .9154/.0846 apply to the selected ≥3-child chains.
High-size batches are more often pairs, so these weights are not source event
frequencies. Fixed scales alone also fail: `{45,215}` accommodates only 42.7%
of feasible chains; `{50,200}` accommodates 47.9%.

Refitting the second half gives medians **47.07 / 215.82**, but log-SDs
**.2883 / .2680**. Mode centers are stable; the low-mode width changes materially.
There are 122 clean batches with mean quantity below 25, all in the second half
and at least 18.9 seconds from a quiet-window start. Thus the lognormal scale
components are useful approximations, not an established stationary IID sampler.

Apply the first-half ladder mark distributions to orders outside the broader
chains. Fit their amplitudes plus the background and a quantity-15 atom:

| Sample | Background count | Extra low-size | Extra high-size | q15 excess | Mixture D | Background-only D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full tape | 1,072,290 | **11,832** | **19,501** | 603 | **.00104** | .01874 |
| First half | 535,748 | 5,815 | 10,153 | 243 | .00105 | .01881 |
| Second half | 536,542 | 6,018 | 9,348 | 360 | **.00195** | .01880 |

This explains most of the approximately 32,294-order excess left after broader
chain removal. The component shapes transfer from first-half ladders; **amplitudes
are independently fitted in each sample**, and the background shape was estimated
earlier using the full tape. These rows are not untouched predictive validation.
The second-half likelihood gain is .001887 nats per remaining order; most rows
are background, which also makes the small overall CDF discrepancy less demanding
than a separate exact fit to the extra population.

Freeing the background count gives 1,072,763 background, 11,759 low, 19,467 high
and 596 q15 orders, with D=.00110. The conclusion is insensitive to this modest
background correction. The fitted q15 atom is not an exact count of the 710
timestamp-identified events. The components overlap, and a few hundred orders of
normalization/model error remain. Singleton or incomplete provision is a plausible
interpretation; individual extra-order membership remains unidentified.

The remaining excess is spatially concentrated: about 15,312 at native own-side
depth 2, 5,383 at depth 5, and 8,319 at depth 7; little remains at depths 0, 1,
3 or 8. Pre-root native queues reject a universal empty-level trigger. Only
7–8% of selected levels at depths 2–4 are empty, while some skipped deeper levels
are empty too. A fitted queue threshold has second-half selection error 40.8%
versus a 49.4% majority baseline, and performs worse than the majority baseline
within the high-size mode. Queue-state capture was independently checked against
21,503 native root target queues, with zero quantity/count mismatches.

Regime dependence is much stronger: among quiet-excluded labeled batches,
**89.75% of calm batches are high-size**, while **99.45% of turbulent batches
are low-size**. Consecutive mode agreement is 98.84%. These labels use other IOC
events in the same ten-second block, so they are retrospective state associations.
Within modes, tested base-times-deficit/volatility scale formulas have negative
second-half R². Tested single sinusoidal multipliers also explain little.

Trigger hazards are predictable, but no exact scheduler emerged. Predicting a
detected same-side batch in the next 50 ms, a logistic model using current depth,
touch quantity, spread, elapsed time since the last batch and preceding volatility
has second-half log loss **.2197/.2171** for ask/bid, versus **.2783/.2752** for a
constant hazard; AUC is approximately .838. The risk decreases with time since
the last batch, supporting persistent provision-active states. Closely spaced
roots contradict a universal 5/10/50 ms cooldown. Neither this regression nor the
size fit identifies the exact scheduling and termination code.

## 15. Conditional cancellation laws, barriers, and shared waves

Fit a piecewise-exponential hazard, `lambda=exp(sum categorical coefficients)`,
using age, birth state and then evolving native book/fill state. Integer-microsecond
exposure ensures exactly one event per uncensored order, retaining partial final
exposures. The primary systematic sample contains **116,866 G orders**, including
11 terminal censors, at 50 ms resolution. Forward fits use only intervals ending
by 3,000 s, then score later birth cohorts; reverse comparisons score earlier
birth cohorts using coefficients fitted to later ones.

| Hazard predictors | Forward NLL/order | Reverse NLL/order | Next-50-ms Brier |
| --- | ---: | ---: | ---: |
| Age | .2622 | .2789 | .08121 |
| Age + birth side/size/depth/queue/spread | .2508 | .2660 | .08107 |
| Also current depth/spread, displacement and fill history | **.1383** | **.1458** | **.07888** |

State is sampled immediately before each interval starts; missing book sides
remain explicit categories. The gain persists for ordinary small orders and
the medium-size mixture. Adding book state alone improves likelihood by about
**.0858 nats/order**, with a conditional 100-second-block bootstrap interval
**.0744–.0973**; fill history alone improves it by **.0377**, interval
**.0315–.0444**. A simpler 40-coefficient model adding only current depth and
fill status gains about .0730 nats/order.

An independent random 5% sample at 25 ms resolution retains a state gain of
about **.1322 nats/order**, interval **.1200–.1450**. These checks reduce concerns
about index-sampling aliases and coarse state observation. Integrated-hazard
uniform discrepancies remain around .011 for every model: improved conditional
prediction does not necessarily improve an already-calibrated pooled survival
curve. Those diagnostic discrepancies exclude the 11 terminal-censored orders;
they are not exact censor-adjusted or post-selection goodness-of-fit tests.

The fit could drive an approximate conditional resampler by drawing an Exp(1)
threshold and accumulating the state-dependent hazard. It does not establish
whether the original producer used reactive timers, latent birth marks, shared
price paths or an upstream tape transformation.

Universal price barriers also fail. Among 7,768 ordinary orders checked against
every native event, 43.18% cross ±1 midpoint tick before cancellation; only 6.85%
of all orders cancel within 50 ms of the first crossing, and 0.669% within 5 ms.
The crossed-order median delay is 212.9 ms. Signed/absolute thresholds of
1, 2, 4 and 8 ticks give broad delays. Heterogeneous competing timers/barriers
remain possible, but a fixed threshold plus fixed response latency is inadequate.

Post-full-fill cancellation delay favors a **log-logistic** approximation:
first-half shape **1.3799**, scale **.10711 s** gives second-half D=.01433 and
mean log density .58918, versus lognormal D=.02440 and .58029. These fits split
by birth cohort and retain complete lifetimes. This is a selected residual law,
not proof that an independent new timer starts at fill, and it must not be added
on top of the general hazard as another cancel without a competing-risk model.

No exact 50 ms delay multiples occur among the 157,515 full fills. Full-data cancel
phases modulo 1/5/10/50/100/1000 ms have 20-bin max/min ratios only 1.013–1.026:
there is no obvious dominant global clock. A 50 ms phase covariate also adds little,
but it repeats an order's birth phase on this interval grid and therefore cannot
exclude subinterval clock modulation by itself.

Short cancellation waves survive controls:

| Count window | All-G Fano | Conditional timer-shuffle range | Ordinary-G Fano | Ordinary shuffle range |
| --- | ---: | ---: | ---: | ---: |
| 10 ms | 1.2807 | 1.0337–1.0391 | 1.0980 | 1.0060–1.0115 |
| 100 ms | 2.3581 | 1.3329–1.3496 | 1.4399 | 1.0863–1.0939 |

Ten permutations preserve one-second birth cohort, side, initial depth category,
size class and birth timestamps. They miss some shared cancellation activity,
even among ordinary-size orders. They do not preserve every latent state or batch;
ten permutations are a diagnostic, not calibrated significance evidence.

## 16. Reference-price alternatives and transition laws

On the same eligible native one-second observations, fit first-half coefficients
and evaluate the second half, excluding quiet/jump neighborhoods:

| Observable price model | Second-half squared error |
| --- | ---: |
| Random walk plus fitted drift | 19.1110 |
| Fixed-reference OU level regression | 19.1256 |
| Previous-return momentum | **14.9395** |
| Level plus previous-return momentum | 15.0272 |

The momentum coefficient is **.5206**. A fixed-reference pull adds no useful
transfer here. This compares observable regressions, not latent continuous-time
models; a moving unobserved reference remains possible.

Split small passive orders into disjoint alternating subsets and construct two
200 ms lean proxies. Pooled cross-covariance is 2.690 at lag zero, 1.100 at one
second, .164 at five seconds, and **−.122/−.126/−.114 at 10/15/20 seconds**.
Conditional 100-second-block intervals at those last lags are
**[−.262,−.005]/[−.274,−.022]/[−.189,−.037]**. Both proxies share the same book;
this does not prove independent measurement errors or isolate the latent price.
The intervals also condition on inspected lags and detector choices.

Calm lean covariance decays much faster than turbulent covariance. A first-half
single-exponential curve has time constants approximately **.323 s / 2.134 s**
in calm/turbulent labels. Yet the long turbulent tail changes across halves.
An oscillator does not resolve this: its fitted frequency hits the lower bound,
and its pooled second-half covariance RMSE **.267** is worse than **.213** for
a positive two-exponential approximation. AR2 roots are real, and AR2/AR5 improve
one-step lean prediction little beyond AR1. An exact oscillation period is not
identified. The negative pooled tail constrains simple OU interpretations without
making the tested oscillator the correct replacement.

Calm lean innovations are approximately Gaussian; turbulent and pooled residuals
are heavier-tailed. Pooled AR5 residual excess kurtosis is 4.82 versus .13 in calm
labels. Midpoint-return likelihood comparisons use half-tick probability masses.
No model removes all serial dependence. Smoothing lean and adding preceding price
momentum barely improves IOC-direction log loss **.679851 → .679671**, while
residual lag-one correlation stays around .047. No materially better reconstructed
reference price emerged from these tested filters.

The transition analysis now includes the survival likelihood of the final
right-censored turbulent episode:

| Detector-conditioned turbulent dwell law | Parameters | AIC |
| --- | --- | ---: |
| Exponential | scale 49.06 s | 324.94 |
| Gamma | shape 2.675, scale 20.07 s | 318.64 |
| Weibull | shape 1.738, scale 59.64 s | **318.28** |
| Lognormal | median 44.74 s, log-SD .6651 | 321.67 |

Gamma and Weibull remain essentially tied. For 33 complete calm gaps, excluding
the initial left-censored gap, an **exponential scale 120.44 s** wins AIC over
gamma/Weibull shapes near one. The likelihood conditions on the detector's minimum
six seconds, so 120.44 is a residual exponential scale, not a proven source clock.

An alternative two-state Poisson-emission HMM recovers total rates **7.946/11.851
orders/s**, consistent with 8/12, but finds **48 turbulent segments**, including
15 shorter than six seconds, versus 34 under the smoothed detector. This material
segmentation sensitivity prevents identifying exact dwell laws or labels.

The quiet-window bounds need a correction. Refitting windows at a fixed three-second
duration, using all G events and separately small G events, still produces **two
start gaps below 150 s**, with minimum **148.63 s**. Boundary profile uncertainty
under the fitted clock is too small to explain the discrepancy. Thus exact
`Uniform(150,300)` is unsupported for these observed start gaps. Modified bounds,
scheduling offsets or another clock remain possible. A common duration profile
prefers 3.008 s using all G and 3.037 s using small G, but those precise estimates
assume independent fixed-rate Poisson events and omit structured flow and detector
bias. Three seconds remains an approximate duration.

Native-state quiet-end jumps have mean **2.40**, SD **63.75 ticks**, slightly
different from the old pre-insert proxy. Correlations with preceding quiet gap,
quiet duration and preceding jump sign are weak in 28 observations. Normal(0,60)
remains a descriptive candidate; this small sample does not identify the jump law.

## 17. Immediate 15-lot lifetimes: a different candidate timer

The 710 immediate 15-lot events also have a distinctive cancellation distribution.
Their mean lifetime is **.61803 s**, CV **.9462**, and first-/second-half means
**.61779/.61826 s**. A 2,000-replicate bootstrap of 100-second blocks gives an
approximate mean interval of **.5602–.6788 s**.

| Lifetime family, location fixed at zero | Fitted parameters | D | AIC |
| --- | --- | ---: | ---: |
| Exponential | mean .61803 s | .04725 | **738.67** |
| Gamma | shape 1.03649, scale .59627 s | .04327 | 740.09 |
| Weibull | shape 1.03414, scale .62627 s | .03955 | 739.41 |
| Lognormal | median .35494 s, log-SD 1.25276 | .10120 | 868.06 |

The exponential is competitive with the extra shape parameters, and substantially
better than the lognormal here. **`Exponential(mean=.6 s)`** is a plausible simple
candidate, with D=.05792; its larger half-period discrepancies and serial
dependence prevent treating it as an established IID law. The other 15,750
quantity-15 limits instead favor a lognormal among these families.

The stream is heavily concentrated in low-penetration periods: 637 events over
4,100 s in calm ten-second blocks, versus 10 over 1,270 s in turbulent blocks
(remaining events belong to intermediate blocks). These labels are retrospective
and this comparison retains quiet windows. Only 95/710 preceding events change
either native touch, and just 7/346 post-cancel inserts use the cancelled order's
price. This further weakens a simple native-book empty-level repair explanation.

## 18. Bounded random-stream search and independent-data availability

The first 12 ordinary IOC quantities were compared with rounded, clamped
`LogNormal(log(60),1.4)` draws from four implementations: NumPy `PCG64`, NumPy
`Generator(MT19937)`, legacy NumPy `RandomState`, and Python
`Random.lognormvariate`. Each implementation tested **10,009 seeds** (0–9,999
plus nine explicit common/large candidates), **1,024 initial draw offsets**, and
fixed draw strides **1–8**: **327,974,912 candidate alignments**.

There was **no match of five or more consecutive target quantities**. The longest
matches were three quantities for PCG64 and four for the other implementations.
Under the fixed IID size model, about 2.26 four-quantity alignments are expected
across this search, so short coincidences are not seed recovery. The expected
number of eight-quantity matches is about 1.9×10⁻⁹.

This tests a specific implementation hypothesis: a separate size stream with a
fixed stride. It does not exclude these generators with other seeds, parameter
values, implementation versions, or a shared stream consuming heterogeneous draws
in an unknown order. An unlimited seed search without that draw schedule would
not make the mechanism identifiable.

The local data inventory contains the original Round 4 CSV and its compressed
copy, but no separately identified second Round 4 recording. Other rounds,
derived snapshots and unrelated generated scenarios are not independent Round 4
validation. Temporal-transfer checks therefore remain within this one tape.

## 19. A near-hard three-order provider capacity

The aggregate queue-volume tests missed a much sharper pattern in identified
ladder orders. Retain **20,917** broader chains whose own-side touch is unchanged
at child timestamps, prices move strictly outward within depths 2–7, and quantities
permit one ±25% scale. These are retrospective component labels, not actual source
ownership IDs.

**95.927%** of these chains emit a contiguous depth interval. The remaining 852
chains skip **2,000 interior levels**, and **all 2,000 were already occupied before
the root**. This concerns levels inside the emitted range; unselected levels beyond
the range can be empty. An independent six-depth Bernoulli subset model, conditioned
on at least two children, predicts only 31.94% contiguity and second-half NLL
3.7723 per batch. Adding one adjacent-depth interaction predicts 95.92% contiguity
and improves NLL to **2.6129**. Connected outward emission is much better supported
than independent selection of six depths.

Immediately before each of the **62,536 clean children**, count surviving earlier
clean-chain orders at that same absolute price. Native book counts agree exactly
with independently reconstructed birth-to-fill/cancel active intervals:

| Prior surviving identified-provider orders | Incoming children |
| --- | ---: |
| 0 | 29,573 |
| 1 | 22,110 |
| 2 | **10,850** |
| 3 | **3** |
| 4 or more | **0** |

The empirical frequency of encountering at least three is **.00480%**. Shuffle
active lifetimes while preserving birth time, absolute price, side and local cohort:

| Lifetime-shuffle controls, ten repetitions each | Frequency encountering ≥3 |
| --- | ---: |
| Ten-second birth cohort | **1.001–1.071%** |
| Hundred-second cohort | 1.402–1.462% |
| Hundred-second cohort plus initial depth | **.804–.915%** |

Thus the constraint is far sharper than ordinary local lifetime marginals explain.
The controls break matching paths and other shared state, so these are diagnostic
ranges rather than calibrated p-values. The three exceptions include a different
size-mode predecessor and orders expiring 12–24 ms later. Missing singleton
ownership and imperfect chain classification prevent claiming literal recovered
source code, but an effective **three-live-order limit per provider/price** is a
strong new candidate. Aggregate native queues have much larger order counts.

Provider occupancy also helps explain stopping. Conditional stop models exclude
the first child, since the selection requires a second, and exclude the depth-seven
boundary. Depth, batch age, size mode and native queue quantities improve prediction;
adding identified-provider occupancy improves it further. All occupancy covariates
come from the pre-root book, with component membership determined retrospectively.
The combined second-half log loss is about .60 versus .69 for a constant stop chance.

Nevertheless, **17.94%** of selected chains terminate with at least one deeper
level empty before the root. No selected chain starts with an empty shallower level
inside depths 2–7. Starting at the shallowest eligible depth is plausible, but always
completing all six depths fails. The emitting range or stopping budget remains unknown.

Freeing a slot is not followed by a universal immediate replacement. Among 5,147
departures that reduce identified occupancy from three to two while the price remains
in depths 2–7, only **.194%/.505%/2.448%** receive another identified clean birth
within **5/10/50 ms**, before price exits the range. The median observed reactivation
is **316 ms**. Missing singleton replacements limit this conclusion to the detected
multi-order population.

Timestamp repair cannot explain most missed batches: only three compatible outward
continuations occur at 2,001 µs after a chain end, none at 1,999 µs, and one at
1,998 µs. Opposite-side roots have zero exact matches at 2/4/6/8/10 ms; the broader
`n*2 ms ±2 µs` grid through 20 ms contains only nine root-pair matches. One serialized
bid-then-ask emission call is not the dominant observed timing pattern.

Root intensity also supports shared activity. After controlling for retrospective
one-second IOC-penetration state and the current book, opposite-side root age predicts
better than own-side root age. Second-half Poisson NLL per 50 ms falls:

| Root-intensity model | Ask | Bid |
| --- | ---: | ---: |
| State + book | .25349 | .25214 |
| Add own-side root age | .24885 | .24715 |
| Add opposite-side root age | .24630 | .24526 |
| Add both ages | **.24599** | **.24475** |

This is consistent with a shared provision-active state, without identifying causal
self-excitation. Fine detector conditioning still leaves non-Poisson gaps and counts;
capacity filtering and omitted singletons can distort any underlying source clock.

## 20. Scale families and a slowly varying common component

The two scale modes are much better established than their exact distributions.
On the same 10,768 selected batches, fit a two-component latent-scale distribution
through the joint rounded-uniform child likelihood:

| Scale family | First-half NLL/chain | Second-half NLL/chain |
| --- | ---: | ---: |
| Lognormal | **15.17696** | 15.30616 |
| Gamma | 15.18442 | 15.28213 |
| Positive-truncated Normal | 15.21159 | 15.23540 |
| Weibull | 15.25663 | **15.19125** |

The lognormal wins first-half fit, but Weibull transfers better. Its two scale
parameters are **50.11 / 237.32**, with Weibull shapes **5.36 / 4.25**. Gamma fits
have means 46.40/219.86 and coefficients of variation .1899/.2342. This ranking
reversal, together with the previously measured width drift, argues against treating
the earlier lognormal scale fit as an identified stationary source distribution.

Near-contemporaneous opposite-side batches share size variation: among clean same-mode
pairs within 100 ms, log batch-mean correlations are **.276** for low-size batches
(4,124 pairs) and **.632** for high-size batches (193 pairs). Pairs reuse batches and
share state, so these are descriptive correlations. Broader paired-chain checks reject
one exactly shared scale for roughly 27% of close same-mode pairs; shared variation
does not imply one common draw or emission call.

Within each observed low/high size group, compare IID Gaussian log batch means with
an irregular-time OU common component plus independent batch noise. The measurement
variance from averaging ±25% child jitter is approximated by `.25**2/(3*n)` on the
log scale. Parameters fit first-half completed batches; later batches are scored
sequentially using only previously completed observations.

| Observed size group | IID second-half log-mean MSE | OU + independent noise MSE | IID / dynamic density NLL |
| --- | ---: | ---: | ---: |
| Low | .08764 | **.07034** | .3820 / .2957 |
| High | .08924 | **.07219** | .2590 / .1320 |

Multiple optimizer starts select effective common-component timescales around
324/184 s, stationary log-SDs .120/.106, and extra per-batch log noise .160/.207.
These are descriptive parameters: groups are selected using observed batch sizes,
the log-jitter variance is approximate, and innovations retain lag-one correlations
**−.119/.244** and Normal CDF discrepancies .123/.095. The models predict marks
at batch completion; they are not automatically root-time generator forecasts.
Fast OU models with child jitter as the only measurement noise fit poorly and
choose timescales comparable with the batch duration.

Price level, preceding passive lean and native placement/queue variables explain
little additional within-mode scale variation. Previous completed opposite-side
batch sizes are more useful than these covariates, but still do not identify the
shared scale process. Density scores for log batch means in this table are not
comparable with the integer joint-chain likelihoods above.

## 21. Shared state accounts for most ordinary cancellation waves

A count-level model now complements the per-order hazard. At each 10 ms boundary,
sum next-10-ms cancellation probabilities over orders alive immediately before the
boundary, using training-only age/size hazards. New births inside the forecast bin
are omitted and a training intercept calibrates the count. Component hazards use
exposure from time zero to the cutoff; count-model coefficients and covariate
standardization use time 100 s to the cutoff. Every training exposure is censored
at that cutoff.

Add seven shared factors: past-100-ms IOC executed volume, full fills, G births and
absolute price changes; current spread, lagged depth and prior-200-ms passive lean.
Missing states receive an explicit indicator. Add strictly lagged cancellation-count
averages at 50/200/1,000 ms as a separate positive-history model. All comparisons use
identical forecast bins and populations.

| Late-period model, fit before 3,000 s | All-G NLL/10 ms | Ordinary-G NLL/10 ms |
| --- | ---: | ---: |
| Age/size timer risk set | 1.776940 | 1.362663 |
| Shared native/flow state | 1.728529 | 1.345729 |
| Cancellation history | 1.745322 | 1.354136 |
| Shared state + history | **1.722709** | **1.343814** |
| Post-fill clock + state + history | **1.720333** | **1.343195** |

The primary state+history gain over the timer is **.05423 nats/10 ms** for all G
orders, with paired 100-second-block interval **.04500–.06470**. For ordinary-size
orders it is **.01885**, interval **.01627–.02177**. A second forward check, fitting
before 1,500 s and scoring 1,500–3,000 s, retains the gains. History adds a smaller
positive increment after native state in both checks. Because the baseline risk set
already depends on past cancellations and shared omitted state remains, its positive
history weights are not identified Hawkes branching ratios or causal feedback.

Using predicted means, later-period Pearson dispersion
`mean((sum(Y-mu))**2/sum(mu))` becomes:

| Population/model | 10 ms | 100 ms | 1 s |
| --- | ---: | ---: | ---: |
| All G, timer only | 1.334 | 2.767 | 5.261 |
| All G, state + history | **1.146** | **1.178** | **1.262** |
| Ordinary G, timer only | 1.136 | 1.700 | 3.397 |
| Ordinary G, state + history | **1.047** | **1.028** | **1.062** |

Ordinary residual lag-one correlation is approximately −.0006 at 10 ms; all-G
retains .0338. Most ordinary wave structure is accounted for at these tested scales,
while the mixed population retains short clustering. Near-Poisson dispersion does
not prove conditional independence.

The flow response has a useful distributional interpretation. On a finer 5 ms grid,
IOC executed volume leads cancellation-count peaks by roughly **25–35 ms** across
halves and populations. The censor-aware post-full-fill log-logistic shape 1.3798
and scale .107108 s imply density mode
`scale*((shape-1)/(shape+1))**(1/shape) = 28.33 ms`.
The ordinary-size mode is 31.70 ms. Actual delay histograms have broad nearby peaks.
This connects the response scale with a fitted residual law; it does not prove that
an independent new timer starts at full fill. The fine-lag diagnostic divides the
10 ms baseline into two bins and is descriptive, not a separately fitted 5 ms model.

Component timers differ materially. First-half fits with cutoff censoring give a
low-ladder gamma candidate with shape **1.3748**, scale **.4821 s**, and second-half
D=.0332. High-size ladders have median lifetime 2.865 s and a near-exponential scale
**4.432 s** that beats lognormal by later log density, although lognormal has smaller
CDF error (.0278 versus .0543). No single pooled timer reproduces all components.

Some batch-level clustering remains even without fills: 6.42% of low-size batches
cancel entirely within 50 ms, versus 1.07–1.38% in birth/side/mode/depth-matched
permutations. Of those 630 clusters, **73% never fill**. All 33 corresponding high-size
clusters never fill. Cleanup after fills cannot explain these clusters; the controls
also omit subsequent price paths and continuous batch-scale state, so an exact shared
batch timer is not established.

## 22. Joint center, outward offset and noise in passive prices

Small passive prices are always non-crossing in the complete native book, including
11,647 orders improving their own touch. Compare rounded noise laws around a common
directional center while respecting the opposite-touch boundary. Every model uses the
same **554,124** eligible small-G orders: **275,704** first-half fitting rows and
**278,420** second-half scoring rows. Quiet neighborhoods and insufficient observations
in either disjoint subset of a 200 ms bin are excluded.

Let `L` be the contemporaneous lean from the *other* passive-order subset and `z` the
five-second ordinary-IOC deep-penetration fraction. A model for raw quote prices is:

```text
reference = native_midpoint + alpha*L
raw_price = reference - side_sign*h(z) + noise(scale=b(z))
price = integer-rounded raw price, with a non-crossing clamp or rejection rule
```

Here `side_sign=+1` for buys and `−1` for sells. The best tested freely fitted
Laplace/clamp model has:

```text
h(z) = .80875 + 1.67637*z ticks
alpha = .56715
b(z) = .44211 * exp(1.04221*z) ticks
```

These are effective conditional parameters. Both the other-subset lean and `z`
include contemporaneous information, so this fit does not supply an autonomous
causal reference-price generator.

The outward offset is essential to interpreting the clipping mechanism:

| Conditional model | Second-half negative log mass/order |
| --- | ---: |
| No directional/state covariates | 1.37092 |
| Regime-only logistic placement | 1.20747 |
| Touch atom + geometric tail, regime and other-subset lean | 1.05871 |
| Fixed-offset Laplace, clamp | 1.04055 |
| Fixed-offset Laplace, truncate/resample | 1.01813 |
| Variable-offset Laplace, clamp | **.96136** |
| Variable-offset Laplace, truncate/resample | .96390 |

With a fixed offset, truncation wins. Once the offset changes with state, clamping
wins within **each** tested Normal/Laplace/logistic family. The variable-offset
Laplace clamp gain is .002546 nats/order, conditional block interval
**.000971–.004496**. This is a concrete omitted-variable reversal: the clipping rule
cannot be inferred reliably from the simpler fit.

A simpler candidate is nearly as competitive:

```python
active = deep_ioc_fraction_5s > 0.4  # retrospective detector in this analysis
reference = midpoint + 0.5 * other_subset_lean
offset = 2 if active else 1
noise_scale = 1.0 if active else 0.5
raw_price = reference - side_sign * offset + rng.laplace(0, noise_scale)
# Round to integer ticks, then keep buys <= ask-1 and sells >= bid+1.
```

It scores **.96449** per order versus .96136 for free parameters. This is a useful
source-like approximation, not proof of these constants. Conditional boundary
calibration still fails in places: in turbulent, direction-neutral observations,
the fitted clamp predicts 12.17% at the non-crossing boundary versus **6.62% observed**.

Inverting the placement likelihood gives an improved cross-subset displacement
estimate. The book-relative inverse scores **.95091**, versus .98192 for a common
fixed absolute reference throughout each 200 ms bin. This prefers a moving relative
description at that resolution; it does not recover a unique fair-price path.

For a separate causal check, replace retrospective IOC regime information with
prior-bin passive dispersion and use only completed 200 ms bins. Fit the inverse
parameters before 3,000 s, then test additional information beyond lean controls:

| Later-period outcome | Lean controls | Add causal inverse state |
| --- | ---: | ---: |
| IOC buy/sell log loss | .679768 | **.679300** |
| IOC penetration ≥2 ticks log loss | .396326 | **.394623** |
| .5-second future-midpoint MSE | 4.3651 | **4.2936** |
| 1-second future-midpoint MSE | 12.7905 | **12.5211** |
| 5-second future-midpoint MSE | 186.0347 | **184.9482** |

Paired block intervals for the IOC gains are .000200–.000716 and .001002–.002535
nats/order. The gains are modest, quiet exclusions remain retrospective, and future
returns overlap. This improves the observable state proxy without establishing a
trading result or exact latent process.

There is also a genuine identification limit. When a Laplace proposal's location
lies beyond the non-crossing boundary and only its exponential tail is retained,
shifting that location farther outside changes no conditional rounded price
probabilities: normalization cancels the location factor. This one-sided truncated
law leaves its location unidentified; opposite-side observations or additional
restrictions may still identify a shared center. The analysis includes an
algebraic/numerical self-check of the one-sided equality, not a proof that every
joint reference-price model is unidentified.

## Best current partial recipe

The high-confidence statistical pieces are consistent with:

```python
limit_rate = 180 * (0.3 if quiet else 1)
ioc_rate = 12 if turbulent else 8
limit_wait = rng.exponential(1 / limit_rate)
ioc_wait = rng.exponential(1 / ioc_rate)
background_limit_q = max(1, round(rng.lognormal(log(14.28), 1.8)))
ordinary_ioc_q = max(1, round(rng.lognormal(log(60), 1.4)))
ordinary_limit_buy = rng.random() < 0.5
ladder_q = round(batch_scale * rng.uniform(0.75, 1.25))
```

The mechanism pass adds several conditional approximations:

| Component | Current approximation | What prevents exact reproduction |
| --- | --- | --- |
| Ladder/extra passive sizes | Low/high lognormal scale near 45/215, then rounded ±25% uniform child jitter | Scale widths change; source mode weights, singleton membership and triggers unknown |
| Ordinary cancellation | Age/birth/current-depth/fill conditional hazard | Shared cancellation waves and unobserved state remain |
| Immediate 15-lot cancellation | Approximately exponential, mean .6 s | Effective candidate from 710 selected events; insertion trigger unknown |
| Calm residence | Detector-conditioned exponential scale near 120 s | State labels and minimum-duration selection depend on detector |
| Observable price changes | Regime-dependent momentum and transient lean response | Reference-price sampler and joint innovations unidentified |

Together with the identified periodic 160-lot episodes and quiet-event bursts,
these are a substantially fuller statistical reconstruction. The exact coupled
state/price/trigger mechanisms, RNG draw schedule and independent-tape behavior
remain unresolved; this is not recovered source code or a validated replacement
generator.

The final combined run completed on all **2,398,520 original events**, reconciled
**7,707,294 executed lots** on both maker and taker sides, passed numerical and
event-accounting assertions, and exported finite JSON plus standalone charts.
The original compressed and decompressed tape hashes remain unchanged.
