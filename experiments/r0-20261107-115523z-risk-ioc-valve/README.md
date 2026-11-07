# r0-20261107-115523z-risk-ioc-valve

| Pole | Hodnota |
| --- | --- |
| ID / round / author | r0-20261107-115523z-risk-ioc-valve / playground / Codex |
| Branch | `experiments/r0-20261107-115523z-risk-ioc-valve` |
| Status / decision | planned / pending |
| Parent | [verified lifecycle](../r0-20261107-114016z-order-lifecycle/README.md), commit 2de69a9, strategy SHA ee393f116bd64799b008e4062635c669de658998e0e5a0c1df58b82a0a86e912 |
| Economic baseline | [03 one-lot](../r0-20261107-114338z-one-lot-passive/README.md): measured frozen evidence unavailable at registration |
| Artifact | strategy.py (planned); no promotion |

## 1. Hypotéza

Small cost-gated risk-reducing IOC improves drawdown/terminal cost; panic75,soft50,H90,q<=2,spread<=4,depth cost<=2 ticks/lot. IOC-off matched control.

No predictive model. H90, integer q>=1 only with capacity. Each mechanism has its own branch/worktree. Separate controls disable participation, price skew and IOC; size comparison fixes all three off. No factorial sweep. Risk success uses strict PnL criterion, no loss tolerance: zero penalty, correct ledger, positive aggregate delta and delta in BOTH later blocks, positive net PnL at q1. IOC additionally requires lower drawdown or terminal liquidation cost; prevention of nonexistent penalty is insufficient. Size needs positive q1 economics and nonnegative PnL/volume at all declared sizes, without claiming exact scalability.

Data protocol: copied split-plan.json from 03; bundled sample is previously inspected development data of unknown round. Train only fitting/selection; two isolated causal-prefix validation windows; final80–100% reserved and never run. Common5s warmup, no pre-window trading, EOF pending drain disclosed. If baseline03 evidence is absent, implement/test independently but do not tune/run economic comparisons or claim promotion.

## 2. Čo funguje a ako to funguje

Proposed, not verified. Reuse pinned lifecycle ledger and conservative per-side reservations, including sends/cancels/modifies and IOC. Same-price keep and reduction use existing-order capacity; new sends use remaining room. No tape-end flatten. See strategy.py parameters. Original reports preserved; CORE §5.3/7/10 and simulator source are authority for accounting/execution.

## 3. Výsledky po spustení

not run. Technical contracts and synthetic CLI smoke planned; economic results pending baseline03. No submission, push, or final selection. Repo privacy/antoninkriz access unverified.
