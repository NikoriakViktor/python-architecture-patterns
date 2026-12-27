---
title: "Domain Events and the Transactional Outbox Pattern in Python"
description: "Domain events in Python: a payment that does not depend on SMS, a simple message bus, an outbox table against lost events and repeated delivery."
---

# Domain Events and the Transactional Outbox Pattern in Python

**In short.** A domain event is a fact that has already happened, for example “the order is paid”. The main action announces the fact, and the consequences are handled separately, so an SMS failure does not stop the payment. So that the event is not lost, it is written to an `outbox` table in the same transaction, and the handler is made safe to repeat.

On Friday evening the SMS service did not answer, and payments stopped working together with it. "Why does the money depend on messages?" asks Iryna. Anna looks at the code: after a payment it also had to text the customer, add points and wake up the kitchen, and all of it is in one function.

| Card | |
|---|---|
| **Domain Event** | an immutable object that records a **fact** that has already happened: `OrderPaid`, `DriverAssigned` |
| **Command** | a request to do something: `PayOrder`. A command may be refused, an event may not |
| **Message Bus** | a dispatcher: it takes an event and calls the registered **handlers** |
| **Problem** | the main action should not know about all its consequences and fail together with them |
| **Related pattern** | [Observer](../behavioral/observer.md), raised to the level of the application |

The examples on this page continue one another: run them from top to bottom.

## The naive attempt: everything in one use case

```python
points = {}
kitchen = []


def send_sms(customer, text):
    raise ConnectionError("the SMS service does not answer")


def pay_order(order):
    order["status"] = "paid"
    send_sms(order["customer"], f"Paid {order['total']} UAH")
    points[order["customer"]] = points.get(order["customer"], 0) + order["total"] // 10
    kitchen.append(order["ref"])


order = {"ref": "A-1", "customer": "Olena", "total": 155, "status": "new"}
try:
    pay_order(order)
except ConnectionError as error:
    print("ConnectionError:", error)
print(order["status"], points, kitchen)
```

```text
ConnectionError: the SMS service does not answer
paid {} []
```

The money is paid, and the kitchen does not know about the order. A consequence that you can live without stopped one that you cannot.

> 🤔 **Predict first:** which of these four lines must happen together, and which may be a little late?

## The solution: the order reports a fact

`Order` writes the event into its own list and does not know who will react. The use case saves the payment, and only after the `commit` the bus hands the event out.

```mermaid
sequenceDiagram
    participant S as pay_order
    participant O as Order
    participant U as UnitOfWork
    participant B as MessageBus
    participant H as handlers
    S->>O: pay()
    O->>O: events.append(OrderPaid)
    S->>U: commit()
    S->>B: publish(OrderPaid)
    B->>H: notify_customer
    B->>H: add_points
    B->>H: tell_kitchen
```

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class OrderPaid:                                # a fact: past tense, no methods
    ref: str
    customer: str
    total: int


@dataclass
class Order:
    ref: str
    customer: str
    total: int
    status: str = "new"
    events: list = field(default_factory=list)

    def pay(self):
        if self.status != "new":
            raise ValueError(f"{self.ref}: {self.status}")
        self.status = "paid"
        self.events.append(OrderPaid(self.ref, self.customer, self.total))


def notify_customer(event):
    send_sms(event.customer, f"Paid {event.total} UAH")


def add_points(event):
    points[event.customer] = points.get(event.customer, 0) + event.total // 10


def tell_kitchen(event):
    kitchen.append(event.ref)


HANDLERS = {OrderPaid: [notify_customer, add_points, tell_kitchen]}


def publish(event):                             # the whole bus
    for handler in HANDLERS.get(type(event), []):
        try:
            handler(event)
        except Exception as error:              # one handler does not stop the rest
            print(f"   ! {handler.__name__}: {error}")


def pay_order(order, commit):
    order.pay()
    commit()
    while order.events:
        publish(order.events.pop(0))


points.clear(), kitchen.clear()
pay_order(Order("A-1", "Olena", 155), commit=lambda: print("   commit"))
print(points, kitchen)
```

```text
   commit
   ! notify_customer: the SMS service does not answer
{'Olena': 15} ['A-1']
```

The SMS did not go out, but the points are added and the kitchen is cooking. A new consequence, such as a letter to the accountant, is one more function in `HANDLERS`, and `pay_order` stays the same.

There is a price too: when you read `pay_order`, you no longer see what happens next. The list `HANDLERS` becomes the place to look at first.

## An event that got lost

> 🤔 **Predict first:** the server went down right after `commit` and before `publish`. Who learns about the payment after a restart?

Nobody: the event lived only in memory. If you publish before the `commit`, it is the other way round: the kitchen starts cooking an order that the database does not have. Two writes to different places cannot be one action.

Then write both to **one** place. The event goes into a table `outbox` in the same transaction as the payment, and a separate process hands it out later. This technique is called **Transactional Outbox**.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Pay["pay_order"] -->|"one transaction"| DB[("orders + outbox")]
    DB --> Relay["relay: a separate process"]
    Relay --> Handlers["handlers"]
    Relay -->|"after success"| Mark["done = 1"]

    class Pay warning
    class DB decision
    class Relay step
    class Handlers,Mark success
```

```python
import json
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, customer TEXT, total INTEGER, status TEXT)")
db.execute("CREATE TABLE outbox (id INTEGER PRIMARY KEY, body TEXT, done INTEGER DEFAULT 0)")
db.execute("INSERT INTO orders VALUES ('A-1', 'Olena', 155, 'new')")
db.commit()


def pay_with_outbox(ref):
    with db:                                    # commit or rollback for both tables
        customer, total = db.execute("SELECT customer, total FROM orders WHERE ref = ?", (ref,)).fetchone()
        db.execute("UPDATE orders SET status = 'paid' WHERE ref = ?", (ref,))
        body = json.dumps({"ref": ref, "customer": customer, "total": total})
        db.execute("INSERT INTO outbox (body) VALUES (?)", (body,))


def relay(handler, crash=False):
    for id_, body in db.execute("SELECT id, body FROM outbox WHERE done = 0 ORDER BY id").fetchall():
        handler(OrderPaid(**json.loads(body)))
        if crash:
            raise SystemError("the server went down")
        with db:
            db.execute("UPDATE outbox SET done = 1 WHERE id = ?", (id_,))


kitchen.clear()
pay_with_outbox("A-1")                          # and here the program crashed
print("kitchen:", kitchen, "| waiting:", db.execute("SELECT count(*) FROM outbox WHERE done = 0").fetchone()[0])
relay(tell_kitchen)                             # after the restart
print("kitchen:", kitchen, "| waiting:", db.execute("SELECT count(*) FROM outbox WHERE done = 0").fetchone()[0])
```

```text
kitchen: [] | waiting: 1
kitchen: ['A-1'] | waiting: 0
```

## An event that came twice

And what if the server goes down between the handler and the mark `done`?

```python
points.clear()
with db:
    db.execute("UPDATE outbox SET done = 0")
try:
    relay(add_points, crash=True)
except SystemError as error:
    print("SystemError:", error)
relay(add_points)
print(points)
```

```text
SystemError: the server went down
{'Olena': 30}
```

Olena got the points twice: 30 instead of 15. An outbox promises "**at least** once", not "exactly once". So a handler must be **idempotent**: a repeated call changes nothing.

```python
rewarded = set()                                # in a program this is a table with UNIQUE (ref)


def add_points_once(event):
    if event.ref in rewarded:
        return
    rewarded.add(event.ref)
    add_points(event)


points.clear()
with db:
    db.execute("UPDATE outbox SET done = 0")
try:
    relay(add_points_once, crash=True)
except SystemError:
    pass
relay(add_points_once)
print(points)
```

```text
{'Olena': 15}
```

## How much reliability you need

| Consequence | If it gets lost | What is enough |
|---|---|---|
| a log line, a screen update | no harm | a function call after `commit` |
| an SMS, a letter | annoying | a task queue with retries (Celery) |
| the kitchen, money, stock | a customer without dinner | an outbox + an idempotent handler |

## In real projects

- **Django.** `transaction.on_commit(...)` calls a function only after a successful save. In [Notes Chat App](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_tasks_full/) long work goes to Celery. `on_commit` does not protect from a crash between the `commit` and the sending: that needs an outbox.
- **Django signals** look like a bus, but they fire inside the transaction and are not visible in the use case. For the consequences of a business action, an explicit list of handlers is easier to read.

## When you do not need events

There is one consequence, it is fast, and it must happen together with the main action. Then it is an ordinary line of the use case inside the [Unit of Work](unit_of_work.md), and an event would only hide it.

## Check your understanding

<details markdown="1">
<summary>Why is the event called <code>OrderPaid</code> and not <code>SendSms</code>?</summary>

An event says what happened, not what to do. `SendSms` is a command: the order would know about messages again, and the kitchen would need one more.

</details>

<details markdown="1">
<summary>Why does the event carry <code>total</code>, although a handler could read it from the database?</summary>

A handler may run later, when the order has already changed. The event keeps the data as it was at the moment of payment.

</details>

<details markdown="1">
<summary>The bus catches every exception and prints it. What is missing for a real program?</summary>

A log that somebody reads, and a retry. An exception that is caught and forgotten means that the customer never gets the SMS and you never learn about it.

</details>

**Change one requirement.** An order can be cancelled, and the points must be taken back. Which event do you add, and who handles it?

**What comes next.** Side effects are apart from writing. But reading still builds a whole aggregate for one line on the screen: [CQRS](cqrs_and_events.md).

<!-- links -->

## Related pages and links

- **In this book:** [CQRS: writing apart from reading](cqrs_and_events.md) · [Observer](../behavioral/observer.md) · [Command](../behavioral/command.md) · [All together](all_together.md)
- **Notes Chat App (Django):** [Django Tasks and Celery](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_tasks_full/)
- **Django documentation:** [`transaction.on_commit`](https://docs.djangoproject.com/en/stable/topics/db/transactions/#performing-actions-after-commit)
- **Read more:** [Architecture Patterns with Python: Events and the Message Bus](https://www.cosmicpython.com/book/chapter_08_events_and_message_bus.html) · [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)
