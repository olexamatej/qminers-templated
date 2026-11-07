# Algo Trade Arena: Getting Started

> Zdroj: [`Algo Trade Arena Getting Started.pdf`](Algo%20Trade%20Arena%20Getting%20Started.pdf) — 51-slajdový deck, IMPAKT, MFF UK Prague, 07. november 2026.
> Tento Markdown je verným prevodom obsahu PDF; diagramy sú prepísané ako ASCII/text.

**From an empty repo. To your first strategy.**

## Today — six steps

| # | Krok | Čo ťa čaká |
|---|------|------------|
| 01 | Get the repo | Private copy, cloned |
| 02 | Install uv | It brings Python |
| 03 | First run | Sync, unzip, backtest |
| 04 | The exchange | Basics, book, matching, latency, score |
| 05 | Backtest explorer | See what your strategy did |
| 06 | First strategy | A trend follower, line by line |

## Steps 01–03 · Get set up

*Private repo · uv · first backtest.*

### 01 · Get the repo — Make your own private copy

1. Open `github.com/QminersOrg/qminers-algo-arena`
2. Click **Use this template → Create a new repository**
3. Owner: you · Name: anything · ◉ Private
4. Click **Create repository**

**Why not “Fork”?**
A fork of a public repo stays public: your strategy would be visible to everyone.

**In a team?**
One person creates it, then Settings → Collaborators → add teammates.

### 01 · Get the repo — Clone it to your computer

```bash
git clone https://github.com/<you>/<your-repo>.git
cd <your-repo>
```

- **No Git yet?** Install it from [git-scm.com](https://git-scm.com).
- **Asked to sign in?** It’s a private repo: use the browser pop-up, an SSH key, or GitHub Desktop → Clone.

**What you get:**

| Adresár | Obsah |
|---------|-------|
| `strategies/` | your code + two examples |
| `data/` | market data (CSV) |
| `logs/` | backtest results |
| `simulator/` | the exchange (same code as scoring) |
| `explorer/` | the backtest explorer app |

### 02 · Install uv — One tool. It brings Python.

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

- **Check:** new terminal → `uv --version`
- **No Python install needed:** uv downloads Python 3.13 for this project by itself.

### 03 · First run — Install packages, unzip the data

```bash
uv sync                                      # Python 3.13 + packages → .venv/
uv run python -m gzip -d data/sample.csv.gz # the simulator reads plain CSV
```

- `sample.csv` — 1 synthetic hour, trending prices. A playground to check your code runs.
- **Plain CSV only** — the simulator can’t read `.gz`: unzip every data file first.
- **Any OS** — same two commands on Windows, macOS and Linux.

### 03 · First run — Run your first backtest

```bash
uv run exchange-simulator \
    --strategy strategies/trend_follower.py \
    --backtest data/sample.csv \
    --log-dir logs/sample \
    --progress
```

Outputs:

| Súbor | Obsah |
|-------|-------|
| `result.json` | `pnl` = your score on this data (run: `fills=305`, `breach_penalty=0.00`, `pnl=1878.00`) |
| `pnl.csv` | PnL every second |
| `events` · `trades` · `book_deltas` | full logs for the explorer |

> **Only need the score?** Add `--no-logs` — writes just `result.json` and `pnl.csv`: much faster.

## Before step 04 · Trading basics

*One instrument · order book · orders · PnL.*

### What we simulate

One instrument. A tape of other traders’ orders is replayed through an exchange, your bot trades alongside it, and your profit is the score.

| | | |
|---|---|---|
| **1** instrument | anonymised: no name, no news, only its orders | |
| **1h** of synthetic orders | in `sample.csv` to start on | |
| **5 ms** | from your call to the exchange acting on it | |
| **±100** lots | you can hold without a penalty | |

> Your job: **buy lower than you sell, and never hold too much.**

### Bid, ask, spread, mid

Book at t = 40 s (mid price over time, 0 s → 60 s, mid = 10000.5):

```text
price | size
10003 |  23
10002 |  59
10001 |  24
10000 |  90     ← mid 10000.5
 9999 | 101
 9998 |  49
```

| Pojem | Význam |
|-------|--------|
| BID | a price someone waits to buy at |
| ASK | a price someone waits to sell at |
| SPREAD | best ask − best bid: 1 tick here |
| MID | halfway between them: the price line |

### Two order types

**LIMIT · tape code G — wait for your price.**

```text
BUY 10 @ 9999
```

Nobody sells at 9999 or less, so it rests in the book as a new bid and waits. **Maker: you earn the spread.**

**IOC · tape code F — trade now or never.**

```text
BUY 10 @ 10001
```

Takes up to 10 lots from asks at 10001 or less right now. Whatever is left is cancelled. **Taker: you pay the spread.**

> No separate “market order”: an IOC priced through the book does that job.

### What happens to orders

| Event | Meaning | On the tape | Your call |
|-------|---------|-------------|-----------|
| Insert | A new order arrives: it trades if it can, else it rests | Insert | `send_order()` |
| Cancel | A resting order is pulled from the book | Cancel | `cancel_order()` |
| Modify | A resting order is made smaller and keeps its place | — | `modify_order()` |
| Fill | Two orders trade. Only part of an order: a partial fill | — | none: you’re told |

> The tape is only inserts and cancels. Every trade is the exchange matching them.

### Position and PnL

```text
BUY 10 @ 10001      →  inventory +10 (long) · cash −100,010
SELL 10 @ 10003     →  inventory 0 (flat) · cash +20
PnL +20            =  cash + value of what you still hold − penalty
```

| Pojem | Význam |
|-------|--------|
| LOT | one unit of size; sizes are whole lots |
| INVENTORY | lots bought − lots sold, your position |
| LONG · SHORT · FLAT | inventory above, below, at zero |
| CASH | money in from sells − money out on buys |

### Cheat sheet

| The market | Meaning | You | Meaning |
|------------|---------|-----|---------|
| Tick | smallest price step | Maker / taker | rests in the book / trades into it |
| Lot | smallest size unit | Fill | a trade of your order, full or partial |
| Bid / ask | buy / sell price waiting in the book | Inventory | lots bought − lots sold |
| Touch | best bid and best ask | Long / short / flat | inventory > 0 / < 0 / = 0 |
| Spread | best ask − best bid | Cash | money from sells − money for buys |
| Level | all orders at one price | Markout | inventory valued against the book |
| Depth | levels you see: 20 per side | PnL | cash + markout − penalty: the score |

## Step 04 · How the exchange works

*Tape · order book · matching · latency · limits · score.*

### The big picture

```text
Market tape              →   Order book               →   Your strategy
CSV of market orders         matching engine              one Python class
rows, in time order          the book, trades, your fills
                             your orders join the same book
                                  ↑ send · cancel · modify
                                  arrive 5 ms later
```

- **Market tape** — fixed: never reacts to you.

### The tape: one row, one action

```text
Time       Operation   OrderId   Side   Volume   Price   Lifespan
0.003823   Insert      1000001   B      43       9999    G
0.491183   Cancel      1000001
```

| Stĺpec | Význam |
|--------|--------|
| Time | seconds |
| Operation | Insert or Cancel |
| OrderId | which order |
| Side | B buy · A sell |
| Volume | lots |
| Price | ticks |
| Lifespan | G rests · F IOC |

- **53,758** rows in `sample.csv`
- **1 hour** of synthetic market activity
- **Fixed** — the tape never reacts to your orders

### The order book: a queue at every price

Price, front of queue → back (a new order joins the back):

```text
price  → queue (front … back)
10003    9        14
10002    20       8        31
10001    7        12       you 5    ← best ask (lowest sell)
10000    25       you 10   40    new 15    ← best bid (highest buy)
 9999    65       36
 9998    18       22       9
```

- **Spread** = 10001 − 10000 = 1 tick.

### Matching · A big buyer arrives

Incoming IOC — `BUY 100 @ 10002` (above the limit). The best ask is matched first.

- Left to fill: **100** · Trades: none yet.

#### Trade 1 of 6 — 7 lots at 10001

Left to fill: **93** · Trades: `#1 7 @ 10001 market`

#### Trade 2 of 6 — 12 lots at 10001

Left to fill: **81** · Trades: `#1 7 @ 10001 market` · `#2 12 @ 10001 market`

#### Trade 3 of 6 — your 5 lots at 10001

**You sold 5.** Left to fill: **76** · Trades: `#3 5 @ 10001 you`

#### Trade 4 of 6 — 20 lots at 10002

Level 10001 is used up. Left to fill: **56** · Trades: `#4 20 @ 10002 market`

#### Trade 5 of 6 — 8 lots at 10002

Left to fill: **48** · Trades: `#5 8 @ 10002 market`

#### Trade 6 of 6 — 31 lots at 10002

Left to fill: **17** · Trades: `#6 31 @ 10002 market`

#### The end — 17 left, nothing within the limit

Next level is 10003 > 10002: stop.

- **if IOC** — the 17 are cancelled. Done.
- **if LIMIT** — the 17 rest at 10002: the new best bid.

### Matching · Four more rules

- **Market orders fill yours** — your resting orders wait in the same queues.
- **Yours never trade with yours** — your buy skips past your own sell.
- **No fees** — you pay only the spread you cross.
- **Whole numbers only** — prices in ticks, sizes in lots.

### Latency · Every order arrives 5 ms late

```text
0 ms                1.8 ms        3.9 ms        6.3 ms: first event after 5 ms    8.1 ms
market event → you  book moves    book moves    1 · your order is applied         next event
call send_order()                              2 · then this event
                                                3 · your callback
                     └── your order is in flight: not in the book yet ──┘
```

> In a busy market, several events can slip past every order you send.

### Latency · Cancels are late too

```text
0 ms                         2.1 ms                             6.0 ms
you call cancel_order()      a market buyer hits it             your cancel arrives
on your resting sell         → FILLED: you just sold             → REJECTED: nothing left to cancel

                └── cancel in flight: your quote is still live ──┘
```

> **Sent a cancel ≠ cancelled.** Count inventory from fills, not from what you sent.

### The loop · For every row of the tape, in this order

1. **Your orders whose 5 ms are up** — may trade at once · fires `on_private_order_update`
2. **The market row** — may fill your orders · fires `on_private_order_update`
3. **`on_order_book_change`** — new book + all trades since your last call

> 53,758 times on `sample.csv` alone. Keep your callbacks light.

### What you see · Two callbacks

```text
def on_order_book_change(self, snapshot, trades)   # after every market event
def on_private_order_update(self, event)           # instantly, only for your orders
```

**`on_order_book_change(snapshot, trades)`**

- `snapshot.bids` · `snapshot.asks` — every order, best price first, 20 ticks deep
- `.price` · `.quantity` · `.owner` — owner is `'market'` or `'user'` (you)
- `trades` — all trades since the last call, each with price, quantity and `book_side`

**`on_private_order_update(event)`**

- `event.status` — what just happened to the order
- `.filled_quantity` · `.fill_price` — one event per fill
- `.remaining_quantity` · `.order_id` — what’s left, and which order

### Order life · What can happen to your order

```text
send_order() ──▶ ACCEPTED ──▶ PARTIALLY_FILLED ──▶ FILLED
                  (+5 ms,      (one per fill)        (done)
                   in the book)
                  ├─▶ REJECTED  (position limit)
                  ├─▶ CANCELED  (your cancel, or IOC leftover)
                  └─▶ MODIFIED  (shrunk, keeps its place)
```

### What you can do · Four calls

```python
self.send_order(OrderRequest(side, price, quantity, order_type))  # returns the order id at once
self.cancel_order(order_id)          # pull your resting order
self.modify_order(order_id, new_quantity)  # shrink only, keeps queue place
self.now_us()                        # simulation time in µs
```

Enums: `Side.BUY` · `Side.SELL` · `OrderType.LIMIT` · `OrderType.IOC`

### Limits · Your inventory has two walls

```text
rejected −$10,000/s        free        −$10,000/s rejected
      −1000     −100       0       +100      +1000
```

**When an order arrives:** `|I + s·(R + q)| > 1000` → REJECTED

- I inventory · R your resting size on that side · q order size · s = +1 buy, −1 sell

**While you hold it:** `|I| > 100` → −$10,000 per second

- charged for the exact time spent outside ±100, taken off your PnL.

### Score · Your score is PnL

```text
PnL = cash + markout(I) − penalty
```

Holding I = +30? Markout sells it into the resting market bids:

```text
price | size | take
10000 |  12  |  take 12
 9999 |  10  |  take 10
 9998 |  25  |  take 8

12·10000 + 10·9999 + 8·9998 = 299,974
```

**Example:** Bought 30 at 10001 → cash −300,030 · markout +299,974 · **PnL −56**

### Submissions · What a submission may use

**Allowed:**

- Python 3.13 standard library
- `numpy` · `pandas` · `scipy` · `scikit-learn`
- `from simulator.models import …`
- `from simulator.strategy import BaseStrategy`

**Rejected before it runs:**

- `os` `sys` `io` `socket` `subprocess` `threading` `importlib` `inspect` `gc` …
- `open` `eval` `exec` `getattr` `type`
- dunder attributes (`__init__` is fine) · `str.format`
- any other `simulator` import

> One `.py` file, one `BaseStrategy` subclass, no constructor arguments.

## Step 05 · Backtest explorer

*Every order, fill and PnL tick of one run.*

### One screen per run

```bash
uv run backtest-explorer --log-dir logs/sample
# → 127.0.0.1:8050
```

1. Final PnL: your score on this data
2. Bid/ask, trades, your ▲ buys ▼ sells
3. The book at the selected moment
4. PnL every second, penalty included
5. Every event, yours and the market’s

### Zoom in, click, travel in time

- **Zoom one chart** → the other follows
- **Click a point** → book and log jump to that moment
- **Click a log row** → crosshair on both charts
- **Filter the log** → Source: `User` shows only yours

Example: click **1022 s** on the chart → the book and the log jump to that moment.

### Four questions to ask it

- **Filled where I expected?** — compare ▲ ▼ with the bid and ask lines
- **What happens after a fill?** — price running against you means you were picked off
- **Where does PnL drop?** — click the cliff, read the log at that moment
- **Are orders failing?** — type filter: `Add Failed`, `Cancel Failed`

> Needs full logs: it can’t read a `--no-logs` run.

## Step 06 · Your first strategy

*`strategies/trend_follower.py`, from an empty file.*

### sample.csv is also on the website

1. Log in at [arena.qminers.com](https://arena.qminers.com)
2. Dashboard → Download public backtest data
3. Save it in `data/` and unzip it as in step 03

> Everything in this section runs on that file.

### The idea · Trade the way the market just traded

Trades since last call:

```text
+12 · a buyer took the ask
 +5 · a buyer took the ask
 −4 · a seller hit the bid        → net flow +13
```

**Send:** `BUY 1 @ ask` — IOC, at the best ask.

- **One order in flight** — wait for its answer before sending the next.
- **Never the same side twice** — buy, sell, buy… so inventory stays in {−1, 0, +1}.

### Step 1 of 5 · Imports, class, state

```python
from simulator.models import (
    OrderBookSnapshot, OrderRequest, OrderStatus,
    OrderType, PrivateOrderEvent, Side, Trade,
)
from simulator.strategy import BaseStrategy

class TrendFollowerStrategy(BaseStrategy):
    def __init__(self) -> None:
        super().__init__()
        self._order_in_flight: bool = False
        self._current_order_side: None | Side = None
```

- One file, one `BaseStrategy` subclass, no arguments.
- Two pieces of state: busy? and last side traded.

### Step 2 of 5 · Measure the flow

```python
def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
    if self._order_in_flight:
        return

    # Calculate how much was traded in the market
    side_sign = {'ask': 1, 'bid': -1}
    total_traded = sum(t.quantity * side_sign[t.book_side] for t in trades)
```

- Busy? Skip. The answer takes ≥ 5 ms.
- `'ask'`: a buyer took the ask → + · `'bid'`: a seller hit the bid → −

### Step 3 of 5 · Pick a side and a price

```python
# Pick order side and price based on direction of trading and book
if total_traded == 0:
    return
elif total_traded > 0:
    if not snapshot.asks or self._current_order_side == Side.BUY:
        return
    self._current_order_side, best_price = Side.BUY, snapshot.asks[0].price
else:
    if not snapshot.bids or self._current_order_side == Side.SELL:
        return
    self._current_order_side, best_price = Side.SELL, snapshot.bids[0].price
```

- No net flow, or empty side: do nothing.
- Same side as last time: skip — inventory stays in {−1, 0, +1}.

### Step 4 of 5 · Send it

```python
# Send order
self.send_order(
    OrderRequest(
        side=self._current_order_side,
        price=best_price,
        quantity=1,
        order_type=OrderType.IOC,
    )
)
self._order_in_flight = True
```

- IOC at the touch: trade now or not at all.
- Book moved in 5 ms? It misses: `CANCELED`.
- Mark busy until we hear back.

### Step 5 of 5 · Listen for the answer

```python
def on_private_order_update(self, event: PrivateOrderEvent) -> None:
    if event.status == OrderStatus.FILLED:
        self._order_in_flight = False
    elif event.status == OrderStatus.REJECTED or event.status == OrderStatus.CANCELED:
        self._order_in_flight = False  # free the slot on a miss too
        self._current_order_side = Side.BUY if self._current_order_side == Side.SELL else Side.SELL
```

- **FILLED** — we traded. Free the slot; the side stays, so next time we go the other way.
- **CANCELED or REJECTED** — we didn’t trade. Free the slot and undo the side, so the same side may retry.

> Without the side-undo line the first missed IOC leaves the strategy waiting forever.

## Live demo · Submitting your strategy

[arena.qminers.com](https://arena.qminers.com) → Dashboard → **Submit strategy**.

## Your turn

> write, backtest, look, submit

| Krok | Čo robiť |
|------|----------|
| STEP_01 | **Copy the template** — `strategies/template_strategy.py` → your own file |
| STEP_02 | **Backtest it** — `--no-logs` when you only need the score |
| STEP_03 | **Look when surprised** — full logs, then the explorer |
| STEP_04 | **Submit** — arena.qminers.com |

*Questions?*
