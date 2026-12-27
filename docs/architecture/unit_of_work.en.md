---
title: "Unit of Work Pattern in Python: Example with commit and rollback"
description: "The Unit of Work pattern in Python with SQLite: a context manager, commit and rollback, a fake for tests and why an SMS must wait for the commit."
---

# Unit of Work Pattern in Python: Example with commit and rollback

**In short.** A Unit of Work unites all the changes of one use case: either everything is saved or nothing. In Python it is a context manager: `commit()` is called explicitly, and leaving without it returns the database to its initial state. It cannot undo an SMS or a payment, so do those after `commit`.

The courier Taras delivered an order and took the cash. In the program the order is "delivered", and the courier's cash does not include the money. "The program crashed right in the middle," says Anna. "What is the middle?" asks Maksym. "Who allowed it to save a half?"

| Card | |
|---|---|
| **Intent** | Join all the changes of one use case into an **atomic operation**: either everything is saved (`commit`) or nothing is (`rollback`) |
| **Problem** | A delivery changes both the order and the courier's cash. If the second change fails, the first one must not stay saved |
| **Participants** | the UoW (gives access to the repositories; `commit()`, `rollback()`); the use case (works inside `with uow:`) |
| **Pythonic form** | a **context manager** ([chapter](https://nikoriak.dev/python-fundamentals/en/04_program/07_context_managers/)): `__exit__` does a `rollback` if there was no `commit` or if an exception happened |
| **Layer** | the port is in the use cases, the implementation (a SQLAlchemy session, `transaction.atomic` in Django) is in the adapters |

The examples on this page continue one another: run them from top to bottom.

## The naive attempt: every query for itself

A courier may carry at most 1000 UAH. Taras has 900 now, and the order costs 155.

```python
import sqlite3


def open_db():
    db = sqlite3.connect(":memory:", isolation_level=None)      # every query is saved at once
    db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, total INTEGER, status TEXT)")
    db.execute("CREATE TABLE couriers (name TEXT PRIMARY KEY, cash INTEGER CHECK (cash <= 1000))")
    db.execute("INSERT INTO orders VALUES ('A-1', 155, 'on the way'), ('A-2', 60, 'on the way')")
    db.execute("INSERT INTO couriers VALUES ('Taras', 900)")
    return db


def show(db):
    print(db.execute("SELECT ref, status FROM orders").fetchall(), db.execute("SELECT * FROM couriers").fetchall())


def deliver(db, ref, courier):
    total = db.execute("SELECT total FROM orders WHERE ref = ?", (ref,)).fetchone()[0]
    db.execute("UPDATE orders SET status = 'delivered' WHERE ref = ?", (ref,))
    db.execute("UPDATE couriers SET cash = cash + ? WHERE name = ?", (total, courier))


db = open_db()
try:
    deliver(db, "A-1", "Taras")
except sqlite3.IntegrityError as error:
    print("IntegrityError:", error)
show(db)
```

```text
IntegrityError: CHECK constraint failed: cash <= 1000
[('A-1', 'delivered'), ('A-2', 'on the way')] [('Taras', 900)]
```

The database refused the second step, but the first one had already been saved. 155 UAH disappeared between two lines of code, and neither query was wrong on its own.

> 🤔 **Predict first:** would it help to swap the steps: first the cash, then the status?

<details markdown="1">
<summary>Check yourself</summary>

Only for this error. If the change of the status fails, the courier has money for an "undelivered" order. The order of steps does not save you. You need a boundary: all together.

</details>

## The solution: a boundary around the use case

```mermaid
sequenceDiagram
    participant S as deliver_order
    participant U as UnitOfWork
    participant D as database
    S->>U: with uow
    U->>D: BEGIN
    S->>D: order: delivered
    S->>D: courier: +155
    alt all is well
        S->>U: commit()
        U->>D: COMMIT
    else an exception or no commit
        U->>D: ROLLBACK
    end
```

```python
from dataclasses import dataclass


@dataclass
class Order:
    ref: str
    total: int
    status: str

    def deliver(self):
        if self.status != "on the way":
            raise ValueError(f"{self.ref}: {self.status}")
        self.status = "delivered"


@dataclass
class Courier:
    name: str
    cash: int

    LIMIT = 1000

    def take(self, amount):
        if self.cash + amount > self.LIMIT:
            raise ValueError(f"{self.name}: hand in the cash first, you have {self.cash}")
        self.cash += amount


class SqlOrders:
    def __init__(self, db):
        self.db = db

    def get(self, ref):
        return Order(*self.db.execute("SELECT * FROM orders WHERE ref = ?", (ref,)).fetchone())

    def save(self, order):
        self.db.execute("UPDATE orders SET status = ? WHERE ref = ?", (order.status, order.ref))


class SqlCouriers:
    def __init__(self, db):
        self.db = db

    def get(self, name):
        return Courier(*self.db.execute("SELECT * FROM couriers WHERE name = ?", (name,)).fetchone())

    def save(self, courier):
        self.db.execute("UPDATE couriers SET cash = ? WHERE name = ?", (courier.cash, courier.name))


class SqlUnitOfWork:
    def __init__(self, db):
        self.db = db
        self.orders, self.couriers = SqlOrders(db), SqlCouriers(db)

    def __enter__(self):
        self.db.execute("BEGIN")
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.db.in_transaction:              # no commit: an exception or a mistake
            self.rollback()

    def commit(self):
        self.db.execute("COMMIT")

    def rollback(self):
        self.db.execute("ROLLBACK")


def deliver_order(ref, courier_name, uow):
    with uow:
        order = uow.orders.get(ref)
        order.deliver()
        uow.orders.save(order)
        courier = uow.couriers.get(courier_name)
        courier.take(order.total)
        uow.couriers.save(courier)
        uow.commit()


db = open_db()
for ref in ("A-1", "A-2"):
    try:
        deliver_order(ref, "Taras", SqlUnitOfWork(db))
    except ValueError as error:
        print("ValueError:", error)
    show(db)
```

```text
ValueError: Taras: hand in the cash first, you have 900
[('A-1', 'on the way'), ('A-2', 'on the way')] [('Taras', 900)]
[('A-1', 'on the way'), ('A-2', 'delivered')] [('Taras', 960)]
```

The first delivery failed, and the order A-1 is still "on the way": no half is left. The second one, for 60 UAH, went through completely. `__exit__` returns `None`, so the exception goes on, and the caller of the use case learns about it.

## A forgotten commit

> 🤔 **Predict first:** there are no errors in the use case, but the line `uow.commit()` is missing. What will be in the database?

```python
db = open_db()
with SqlUnitOfWork(db) as uow:
    order = uow.orders.get("A-2")
    order.deliver()
    uow.orders.save(order)
show(db)
```

```text
[('A-1', 'on the way'), ('A-2', 'on the way')] [('Taras', 900)]
```

Nothing changed. This is a deliberate choice: if the program did not say "save", it does not save. There are other rules too:

| Who decides | Example | If you forget |
|---|---|---|
| the use case, explicitly | `uow.commit()` | the data is not saved, you see it at once |
| leaving `with` without an exception | `with sqlite3_connection:`, `transaction.atomic()` | nothing to forget, but unplanned changes are saved too |

## A test without a database

```python
from dataclasses import replace


class FakeRepo:
    def __init__(self, items):
        self.items = items

    def get(self, key):
        return replace(self.items[key])         # a copy, as from a database

    def save(self, item):
        self.items[getattr(item, "ref", None) or item.name] = replace(item)


class FakeUnitOfWork:
    def __init__(self, orders, couriers):
        self.orders, self.couriers = FakeRepo(orders), FakeRepo(couriers)
        self.committed = False

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass

    def commit(self):
        self.committed = True


for cash in (100, 900):
    uow = FakeUnitOfWork({"A-1": Order("A-1", 155, "on the way")}, {"Maria": Courier("Maria", cash)})
    try:
        deliver_order("A-1", "Maria", uow)
    except ValueError:
        pass
    print(cash, "→", "committed" if uow.committed else "not saved")
```

```text
100 → committed
900 → not saved
```

The test checks the decision of the use case: did it reach `commit`? The fake does not roll anything back. That is checked with a real database, as above.

## What a rollback cannot do

A transaction undoes what was written to the database. It cannot take back an SMS, a letter or a card payment.

```python
sent = []


def deliver_and_text(ref, courier_name, uow):
    with uow:
        order = uow.orders.get(ref)
        order.deliver()
        uow.orders.save(order)
        sent.append(f"{ref}: delivered, enjoy your meal!")     # before the commit
        uow.couriers.get(courier_name).take(order.total)
        uow.commit()


db = open_db()
try:
    deliver_and_text("A-1", "Taras", SqlUnitOfWork(db))
except ValueError:
    pass
print(sent)
show(db)
```

```text
['A-1: delivered, enjoy your meal!']
[('A-1', 'on the way'), ('A-2', 'on the way')] [('Taras', 900)]
```

The customer received a message about a delivery that the database does not know. Do things outside **after** `commit`. How not to lose them if the program crashes right after it is the subject of [domain events](domain_events.md).

The second limit: do not call the network inside `with uow`. While you wait for the bank, the transaction holds the table rows, and the other customers stand in line.

## In real projects

- **Django.** `with transaction.atomic():` plays the role of the UoW, and actions after saving are registered with `transaction.on_commit(...)`. The services of [Notes Chat App](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_services_full/) work this way.
- **SQLAlchemy.** `Session` is a ready-made Unit of Work. In FastAPI it is usually opened for one request: see [the session chapter](https://nikoriak.dev/news_hub/tutorials/03_sqlalchemy_alembic/session_per_request/) in News Hub (in Ukrainian).

## When you do not need it

The use case makes one change with one query: the database already runs it as a whole. You do not need your own UoW class either when `transaction.atomic()` or `Session` already gives you everything and the tests are fast.

## Check your understanding

<details markdown="1">
<summary>Why does <code>__exit__</code> check <code>in_transaction</code> and not the exception?</summary>

One line covers both cases: the use case failed, or it never reached `commit`. After `commit` there is no transaction any more, so there is nothing to roll back.

</details>

<details markdown="1">
<summary>Why does the use case call <code>commit</code> and not the repository in <code>save</code>?</summary>

A repository sees one change. Only the use case knows that the order and the cash must be saved together.

</details>

<details markdown="1">
<summary>The limit "at most 1000" is both in <code>Courier</code> and in the table. Is it duplication?</summary>

They have different jobs. The class gives a clear message and can be tested without a database. `CHECK` protects the data from code that goes around the class.

</details>

**Change one requirement.** For each delivery the courier also gets a point. Where do you add the line so that no point appears without a delivery?

**What comes next.** The changes are saved together. But who opens this unit of work when orders come from both the site and the bot: [the service layer](service_layer.md).

<!-- links -->

## Related pages and links

- **In this book:** [Repository: the database behind a port](repository.md) · [Service Layer: one use case for every entrance](service_layer.md) · [Domain events](domain_events.md)
- **Notes Chat App (Django):** [Django Services](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_services_full/)
- **News Hub (FastAPI):** [Сесія на запит і COMMIT до відповіді](https://nikoriak.dev/news_hub/tutorials/03_sqlalchemy_alembic/session_per_request/) (in Ukrainian)
- **Python documentation:** [transactions in `sqlite3`](https://docs.python.org/3/library/sqlite3.html#transaction-control) · [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Read more:** [Architecture Patterns with Python: Unit of Work](https://www.cosmicpython.com/book/chapter_06_uow.html)
