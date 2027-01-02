---
title: "Python Architecture Example: All Patterns in One Program"
description: "An aggregate, Repository, Unit of Work, a service, events with an outbox, CQRS and bootstrap in one Python and SQLite example that you can run."
---

# Python Architecture Example: All Patterns in One Program

Anna combines three incidents from her old notebook into one test. Imagine everything failing at once on a Friday: a customer pressed "Pay" twice, Telegram did not answer, and the server restarted in the middle of the evening. Anna rewrote the payment following the chapters of this part. "It is Friday again," says Maksym. "Before you run it, tell me what happens in each of the three cases."

Anna covered the last line of the log.

“Roll everything back because Telegram failed? The customer already paid. Leave it alone? Who remembers the message after a restart?”

> Make two columns. What will still be on disk after a crash and what was only in memory?

“I’ll persist payment and notification work together, recognise a repeated payment by its key and test a crash after sending but before recording success.”

**In short.** This is one program where an aggregate, Repository, Unit of Work, a service layer, events with an outbox, CQRS and a Composition Root work together. The Python standard library is enough for it, so you can run the example as it is. Treat it as a map: take only what your application really lacks.

Below is one program in four parts. It runs on SQLite from the Python library, so you can run it as it is. Each part repeats a chapter where it is explained in detail.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Boot["bootstrap()"] -.->|"wires"| Route
    Route["post_pay<br>the entrance"] --> Service["pay_order<br>the use case"]
    Service --> Order["Order.pay()<br>the rule + an event"]
    Service --> UoW["SqlUnitOfWork.commit()"]
    UoW -->|"one transaction"| DB[("orders + outbox")]
    DB --> Relay["relay"]
    Relay --> Notify["notify_customer"]
    Relay --> Revenue["add_to_revenue"]
    Revenue --> View[("revenue")]
    View --> Query["the revenue page"]

    class Route,Relay,Notify,Revenue,Query step
    class Service,Boot warning
    class Order,UoW decision
    class DB,View success
```

## 1. The domain: a rule and a fact

```python
import json
import sqlite3
from dataclasses import asdict, dataclass, field
from functools import partial


@dataclass(frozen=True)
class OrderPaid:                              # an event: a fact in the past tense
    ref: str
    customer: str
    total: int


@dataclass(frozen=True)
class PayOrder:                               # a command: an intention in the imperative
    ref: str


class OrderError(Exception):
    pass


class OrderNotFound(OrderError):
    pass


class AlreadyPaid(OrderError):
    pass


@dataclass(eq=False)                          # an entity: identity by object, not by fields
class Order:
    ref: str
    customer: str
    total: int
    status: str = "new"
    events: list = field(default_factory=list)

    def pay(self):
        if self.status != "new":
            raise AlreadyPaid(f"{self.ref}: already {self.status}")
        self.status = "paid"
        self.events.append(OrderPaid(self.ref, self.customer, self.total))
```

There is no SQL and no HTTP here. In detail: [DDD](ddd_building_blocks.md) and [events](domain_events.md).

## 2. The adapters: a repository and a Unit of Work

```python
def open_db():
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.executescript("""
        CREATE TABLE orders (ref TEXT PRIMARY KEY, customer TEXT, total INTEGER, status TEXT);
        CREATE TABLE outbox (id INTEGER PRIMARY KEY, body TEXT, done INTEGER DEFAULT 0);
        CREATE TABLE handled (event_id INTEGER, handler TEXT, PRIMARY KEY (event_id, handler));
        CREATE TABLE revenue (customer TEXT PRIMARY KEY, total INTEGER);
    """)
    return db


class SqlOrders:
    def __init__(self, db):
        self.db = db
        self.seen = []

    def get(self, ref):
        row = self.db.execute("SELECT ref, customer, total, status FROM orders WHERE ref = ?", (ref,)).fetchone()
        if row is None:
            raise OrderNotFound(f"{ref}: no such order")
        order = Order(*row)
        self.seen.append(order)               # remember it to collect the events
        return order

    def save(self, order):
        self.db.execute("UPDATE orders SET status = ? WHERE ref = ?", (order.status, order.ref))


class SqlUnitOfWork:
    def __init__(self, db):
        self.db = db

    def __enter__(self):
        self.db.execute("BEGIN")
        self.orders = SqlOrders(self.db)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.db.in_transaction:
            self.db.execute("ROLLBACK")
            print("   ↩ rollback")

    def commit(self):
        for order in self.orders.seen:        # the events go into the same transaction
            while order.events:
                self.db.execute("INSERT INTO outbox (body) VALUES (?)", (json.dumps(asdict(order.events.pop(0))),))
        self.db.execute("COMMIT")
```

The payment and the record of the event are saved together or not at all. In detail: [Repository](repository.md), [Unit of Work](unit_of_work.md) and the outbox table in the chapter on [events](domain_events.md).

## 3. The use case, the handlers and the delivery of events

```python
def pay_order(cmd, uow):                      # the service layer
    with uow:
        order = uow.orders.get(cmd.ref)
        order.pay()
        uow.orders.save(order)
        uow.commit()


def notify_customer(event, db, notifier):     # a handler: an action outside
    notifier.send(event.customer, f"payment of {event.total} UAH received")


def add_to_revenue(event, db):                # a handler: the read model (CQRS)
    db.execute("INSERT INTO revenue VALUES (?, ?) ON CONFLICT (customer) "
               "DO UPDATE SET total = total + excluded.total", (event.customer, event.total))


def relay(db, handlers):                      # delivery from the outbox
    for event_id, body in db.execute("SELECT id, body FROM outbox WHERE done = 0 ORDER BY id").fetchall():
        event = OrderPaid(**json.loads(body))
        for name, handler in handlers.items():
            if db.execute("SELECT 1 FROM handled WHERE event_id = ? AND handler = ?", (event_id, name)).fetchone():
                continue                      # this handler has already done its job
            db.execute("BEGIN")
            try:
                handler(event, db)
                db.execute("INSERT INTO handled VALUES (?, ?)", (event_id, name))
                db.execute("COMMIT")
            except Exception as error:
                db.execute("ROLLBACK")
                print(f"   ! {name}: {error}")
        count = db.execute("SELECT count(*) FROM handled WHERE event_id = ?", (event_id,)).fetchone()[0]
        if count == len(handlers):
            db.execute("UPDATE outbox SET done = 1 WHERE id = ?", (event_id,))


def revenue_page(db):                         # a query: reads the ready table
    return db.execute("SELECT customer, total FROM revenue ORDER BY customer").fetchall()
```

`relay` records that a handler has done its job in the same transaction as the handler's result. So a repeated run does not add the revenue twice. In detail: [Service Layer](service_layer.md), [events](domain_events.md), [CQRS](cqrs_and_events.md).

## 4. Wiring and the entrance

```python
class Telegram:                               # an adapter that can be "down"
    down = False

    def send(self, customer, text):
        if self.down:
            raise ConnectionError("Telegram does not answer")
        print(f"   [telegram] {customer}, {text}")


def bootstrap(db, notifier):                  # Composition Root
    handlers = {"notify_customer": partial(notify_customer, notifier=notifier),
                "add_to_revenue": add_to_revenue}
    return {"pay": lambda ref: pay_order(PayOrder(ref), SqlUnitOfWork(db)),
            "relay": partial(relay, db, handlers),
            "revenue": partial(revenue_page, db)}


def post_pay(app, ref):                       # what a FastAPI route would do
    print(f"POST /orders/{ref}/pay")
    try:
        app["pay"](ref)
    except OrderNotFound as error:
        return print("   404:", error)
    except OrderError as error:
        return print("   409:", error)
    print("   200")
```

In detail: [Composition Root](composition_root.md).

## Friday

> 🤔 **Predict first:** before you look at the output, answer three questions. What does a customer who pressed "Pay" twice see? Does Taras's payment go through while Telegram is down? How much revenue is recorded for Taras if the delivery of events runs twice: 320 or 640?

```python
db = open_db()
db.execute("INSERT INTO orders VALUES ('A-1', 'Olena', 155, 'new'), ('A-2', 'Taras', 320, 'new')")
telegram = Telegram()
app = bootstrap(db, telegram)

post_pay(app, "A-1")
app["relay"]()
post_pay(app, "A-1")                          # a double click

telegram.down = True                          # Telegram went down
post_pay(app, "A-2")
app["relay"]()
print("   waiting in the outbox:", db.execute("SELECT count(*) FROM outbox WHERE done = 0").fetchone()[0])

telegram.down = False                         # the server restarted, Telegram is back
app["relay"]()
app["relay"]()
post_pay(app, "A-9")
print("revenue:", app["revenue"]())
```

```text
POST /orders/A-1/pay
   200
   [telegram] Olena, payment of 155 UAH received
POST /orders/A-1/pay
   ↩ rollback
   409: A-1: already paid
POST /orders/A-2/pay
   200
   ! notify_customer: Telegram does not answer
   waiting in the outbox: 1
   [telegram] Taras, payment of 320 UAH received
POST /orders/A-9/pay
   ↩ rollback
   404: A-9: no such order
revenue: [('Olena', 155), ('Taras', 320)]
```

The three answers:

1. **The double click** was stopped by the aggregate: `Order.pay()` refused, the Unit of Work rolled the transaction back, and the entrance translated it into 409. No event was born, so no handler ran.
2. **Taras's payment went through** although Telegram was down. The message was not lost: it waited in the outbox and went out when the service came back.
3. **The revenue is 320**, not 640. The revenue handler succeeded at the first attempt, and `relay` remembered it.

## Which pattern gives what

| Lines | Pattern |
|---|---|
| `OrderPaid`, `PayOrder`: a `frozen` dataclass | Domain Event, Command (Value Objects) |
| `Order.pay()` checks the status and records the event | Aggregate + Domain Event |
| `SqlOrders.get`, `save` | Repository |
| `with uow: … uow.commit()`; `__exit__` does a `rollback` | Unit of Work |
| `commit` writes the events to `outbox` | Transactional Outbox |
| `pay_order` | Service Layer |
| `relay` + the dictionary of handlers | Message Bus (Observer) |
| the table `handled` | an idempotent handler |
| an event updates `revenue`, `revenue_page` reads it | CQRS: a separate read model |
| `bootstrap`, `partial` | Composition Root |
| `post_pay` | a thin entrance |

## What is deliberately missing

The example shows how the parts hold together. For real load it lacks a few things, and each needs separate thought:

| What is missing | What will happen | How it is solved |
|---|---|---|
| two `relay` processes at once | both take the same event, and the customer gets two messages | `SELECT … FOR UPDATE SKIP LOCKED` in PostgreSQL |
| a limit of attempts | a broken event will be retried forever | a counter of attempts and a separate table for "dead" events |
| two payment requests at the same instant | both read the status `new` | a row lock or a version number of the order |
| a message exactly once | if the program crashes between the sending and the record in `handled`, the message goes out again | an idempotency key on the receiving side |

In a real project only the adapters and the entrance change: SQLite becomes PostgreSQL, Celery or a separate process runs `relay`, and `post_pay` becomes a FastAPI route or a Django view. The domain and the use case stay the same.

## Check your understanding

<details markdown="1">
<summary>Why does the method <code>commit</code> write the events to the outbox, and not the use case <code>pay_order</code>?</summary>

So that no use case can forget it. The Unit of Work already knows which aggregates the use case loaded, so it collects their events itself.

</details>

<details markdown="1">
<summary>Telegram was down, but <code>add_to_revenue</code> ran. Why did one handler not stop the other?</summary>

Each handler has its own transaction and its own row in `handled`. A failure of one rolls back only that one.

</details>

<details markdown="1">
<summary>The revenue page showed Taras's data only after <code>relay</code>. Is it a bug?</summary>

No, it is the price of a separate read model: eventual consistency. If the number is needed at once, calculate it with a query over the orders table.

</details>

**Change one requirement.** After a payment the kitchen must get the order. How many of the four parts of the program do you change, and which lines do you add?

**What comes next.** The parts work, but someone has to create and connect them, and differently for the server and for the tests: [the Composition Root](composition_root.md).

<!-- links -->

## Related pages and links

- **In this book:** [Repository](repository.md) · [Unit of Work](unit_of_work.md) · [Service Layer](service_layer.md) · [Domain events](domain_events.md) · [CQRS](cqrs_and_events.md) · [Composition Root](composition_root.md)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/services_selectors/)
- **Python documentation:** [`sqlite3`](https://docs.python.org/3/library/sqlite3.html) · [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Read more:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
