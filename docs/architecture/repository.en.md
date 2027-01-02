---
title: "Repository Pattern in Python: Example with SQLite and Tests"
description: "The Repository pattern in Python with SQLite: hide SQL behind get and save, test the rules without a database and catch a fake that lies."
---

# Repository Pattern in Python: Example with SQLite and Tests

Anna picks one rule from the practice project and writes a test: "a paid order cannot be paid twice". The test takes thirty lines: create a database, a table and a row, call the function, read the row back. "Are you testing the rule or SQLite?" asks Maksym.

Anna selected the first twenty lines of the test. Her finger hovered over Delete.

“Take out the database and the test gets shorter. How will the second call know there was a first?”

> Solomiia put the paid slip in a drawer. What would let you retrieve that same slip a minute later?

“An ID, a lookup and a way to save. A dictionary can hold the slips in a test. I’ll check the actual database against the same agreement separately.”

**In short.** A repository hides the database behind a few methods, for example `get` and `save`. The use case asks for an order and knows nothing about SQL, and in tests a dictionary replaces the database. You need it when there are rules you want to check without a database; for simple forms an ORM is enough.

| Card | |
|---|---|
| **Intent** | The illusion of a collection of objects in memory: take an order, put an order back. *How* they are stored is hidden |
| **Problem** | Use cases should not know about SQL, an ORM or files; tests need a fast fake instead of a database |
| **Interface** | minimal: `get(ref)`, `save(order)` or `add(order)`, sometimes `list()` |
| **Layer** | the port is in the use cases, the implementations are in the adapters |
| **Pythonic form** | a `Protocol` + a dictionary as a fake; in Django the manager `Order.objects` partly plays the role of a repository |

The examples on this page continue one another: run them from top to bottom.

## The naive attempt: the rule inside the SQL

```python
import sqlite3


def open_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, customer TEXT, total INTEGER, status TEXT)")
    db.execute("INSERT INTO orders VALUES ('A-1', 'Olena', 155, 'new')")
    return db


def pay(db, ref):
    row = db.execute("SELECT status FROM orders WHERE ref = ?", (ref,)).fetchone()
    if row[0] != "new":
        raise ValueError(f"{ref}: already {row[0]}")
    db.execute("UPDATE orders SET status = 'paid' WHERE ref = ?", (ref,))


db = open_db()
pay(db, "A-1")
print(db.execute("SELECT ref, status FROM orders").fetchall())
```

```text
[('A-1', 'paid')]
```

The code works. But the rule itself is one line with `if`, and there are two SQL commands around it. "Cancel" and "hand over to a courier" will repeat the same `SELECT`. Rename the column `status`, and you have to look for it in every one of them.

> 🤔 **Predict first:** which two methods would the use case "pay for an order" need if there were no database at all?

## The solution: a port and two adapters

Take an order and put it back. That is the whole port. The rule moves into `Order`, and the SQL moves into an adapter.

```mermaid
classDiagram
    direction LR
    class OrderRepository {
        <<interface>>
        +get(ref) Order
        +save(order)
    }
    class SqlOrderRepository {
        -db
        +get(ref) Order
        +save(order)
    }
    class FakeOrderRepository {
        -dict _orders
        +get(ref) Order
        +save(order)
    }
    OrderRepository <|.. SqlOrderRepository
    OrderRepository <|.. FakeOrderRepository
    pay_order --> OrderRepository
```

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Order:                                    # the domain: no SQL
    ref: str
    customer: str
    total: int
    status: str = "new"

    def pay(self):
        if self.status != "new":
            raise ValueError(f"{self.ref}: already {self.status}")
        self.status = "paid"


class OrderRepository(Protocol):                # the port
    def get(self, ref: str) -> Order: ...
    def save(self, order: Order) -> None: ...


class SqlOrderRepository:                       # the adapter for the program
    def __init__(self, db):
        self.db = db

    def get(self, ref):
        row = self.db.execute("SELECT ref, customer, total, status FROM orders WHERE ref = ?", (ref,)).fetchone()
        if row is None:
            raise LookupError(f"no such order: {ref}")
        return Order(*row)

    def save(self, order):
        self.db.execute(
            "INSERT INTO orders VALUES (?, ?, ?, ?) ON CONFLICT (ref) DO UPDATE SET status = excluded.status",
            (order.ref, order.customer, order.total, order.status))


class FakeOrderRepository:                      # the adapter for tests
    def __init__(self, *orders):
        self._orders = {order.ref: order for order in orders}

    def get(self, ref):
        if ref not in self._orders:
            raise LookupError(f"no such order: {ref}")
        return self._orders[ref]

    def save(self, order):
        self._orders[order.ref] = order


def pay_order(ref, orders: OrderRepository):    # the use case knows only the port
    order = orders.get(ref)
    order.pay()
    orders.save(order)


for orders in (SqlOrderRepository(open_db()), FakeOrderRepository(Order("A-1", "Olena", 155))):
    pay_order("A-1", orders)
    print(type(orders).__name__, orders.get("A-1").status)
```

```text
SqlOrderRepository paid
FakeOrderRepository paid
```

The same use case works with a database and with a dictionary. And the test of the rule does not even need a repository: `Order("A-1", "Olena", 155).pay()`.

## The trap: a fake that lies

Anna is in a hurry and forgets the line `orders.save(order)`.

> 🤔 **Predict first:** will a test with the fake repository notice it?

```python
def pay_and_forget(ref, orders):
    orders.get(ref).pay()                       # save is missing


for orders in (FakeOrderRepository(Order("A-1", "Olena", 155)), SqlOrderRepository(open_db())):
    pay_and_forget("A-1", orders)
    print(type(orders).__name__, orders.get("A-1").status)
```

```text
FakeOrderRepository paid
SqlOrderRepository new
```

It will not. The fake handed out *the same* object that it stores, so the change "saved itself". The database returned a copy. The test is green, and nobody recorded the customer's payment.

A fake must behave like the real thing. Let it return copies too:

```python
from dataclasses import replace


class HonestFakeRepository(FakeOrderRepository):
    def get(self, ref):
        return replace(super().get(ref))        # a copy, as from a database

    def save(self, order):
        super().save(replace(order))


orders = HonestFakeRepository(Order("A-1", "Olena", 155))
pay_and_forget("A-1", orders)
print(orders.get("A-1").status)
```

```text
new
```

## One test for both adapters

To stop guessing whether the fake resembles the database, check both with the same code. This is a **contract test**:

```python
def check_contract(orders):
    orders.save(Order("T-1", "test", 10))
    loaded = orders.get("T-1")
    loaded.pay()
    if orders.get("T-1").status != "new":
        return "a change was saved without save"
    orders.save(loaded)
    if orders.get("T-1").status != "paid":
        return "save did not save the change"
    try:
        orders.get("T-404")
    except LookupError:
        return "ok"
    return "no error for an unknown number"


for orders in (SqlOrderRepository(open_db()), HonestFakeRepository(), FakeOrderRepository()):
    print(f"{type(orders).__name__}: {check_contract(orders)}")
```

```text
SqlOrderRepository: ok
HonestFakeRepository: ok
FakeOrderRepository: a change was saved without save
```

## What does not belong in a repository

| Temptation | Why not | Where to |
|---|---|---|
| check whether the order may be paid | the rule hides from tests without a database | `Order` |
| call `commit` inside `save` | two saves of one use case can no longer be undone together | [Unit of Work](unit_of_work.md) |
| return a `QuerySet` or a `Select` | the query leaks out, and the use case depends on the ORM again | ready objects |
| build reports over ten tables | a report does not need objects with rules | [CQRS](cqrs_and_events.md) |

## In real projects

- **SQLAlchemy.** The session tracks the loaded objects itself, so there is usually no `save` method: `add` for new objects is enough. A full example with `BaseRepository` and `NewsRepository` is in [News Hub](https://nikoriak.dev/news_hub/tutorials/03_sqlalchemy_alembic/repository/) (in Ukrainian).
- **Django.** The model, the manager and `save()` are already joined in the ORM. Instead of a separate repository, people usually write [selectors and services](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/services_selectors/) there.

## When you do not need it

- The application only shows and edits table rows, and there are almost no rules.
- A program of a hundred lines with one query.
- "To replace the database one day." People rarely replace it. The reason to take a repository is rules that you want to test separately, today.

## Check your understanding

<details markdown="1">
<summary>Why does <code>get</code> raise <code>LookupError</code> instead of returning <code>None</code>?</summary>

The use case asks for a particular order and cannot go on without it. With `None` the error would come later and be unclear: `'NoneType' object has no attribute 'pay'`.

</details>

<details markdown="1">
<summary>How many repositories does an order need if its items live in a second table?</summary>

One. A repository exists for an aggregate, not for a table: it loads and saves the order together with its items.

</details>

<details markdown="1">
<summary>The tests with the fake are green. Do you still need a test with a real database?</summary>

Yes, the contract test. The fake knows nothing about a mistake in the SQL or a constraint of the table.

</details>

**Change one requirement.** Iryna wants to see all unpaid orders. Which method do you add to the port, and what do you add to the contract test?

**What comes next.** One repository saves one aggregate. And if two must change and the program crashes between them: [Unit of Work](unit_of_work.md).

<!-- links -->

## Related pages and links

- **In this book:** [Unit of Work: all or nothing](unit_of_work.md) · [DDD: entity, value object and aggregate](ddd_building_blocks.md) · [Clean architecture](../foundations/clean_architecture.md)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/) (in Ukrainian)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/services_selectors/)
- **Python documentation:** [`sqlite3`](https://docs.python.org/3/library/sqlite3.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Read more:** [Architecture Patterns with Python: Repository](https://www.cosmicpython.com/book/chapter_02_repository.html)
