---
title: "CQRS in Python: Example, Read Model and the N+1 Problem"
description: "CQRS in Python with SQLite: why an orders page makes 101 queries, how to read it with one, and when a separate table for reading is worth it."
---

# CQRS in Python: Example, Read Model and the N+1 Problem

**In short.** CQRS separates writing from reading. Changes go through the model with its rules, and a page reads data with a separate function, in one query. This needs neither a second database nor a queue. A separate table for reading is added only when a measurement has shown that the query is slow.

Iryna opens the page "Today's orders" and waits. Anna did everything right: she took the orders from the repository and calculated the sums with the method `total()`. "How many queries does this page make?" asks Maksym. Anna thinks it is one.

**CQS** (Bertrand Meyer): a method either **changes** state (a command) or **returns** data (a query), but not both. **CQRS** (Command-Query Responsibility Segregation, Greg Young) applies this idea to architecture. The path for writing goes through aggregates, the [Unit of Work](unit_of_work.md) and the rules. The path for reading is direct: a query returns exactly what the page shows, without objects of the model.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    UI["client"] -- "command<br>PayOrder" --> W["service → aggregate<br>→ UoW.commit"]
    W --> DB[("storage")]
    DB --> V["read function<br>orders_page()"]
    UI -- "query<br>my orders" --> V

    class UI step
    class W warning
    class DB decision
    class V success
```

The examples on this page continue one another: run them from top to bottom.

## The naive attempt: a page built from aggregates

A hundred orders with two items each. SQLite can report every query, so we count instead of guessing.

```python
import sqlite3
from dataclasses import dataclass

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, status TEXT);
    CREATE TABLE items (order_id INTEGER, dish TEXT, price INTEGER);
""")
for n in range(1, 101):
    db.execute("INSERT INTO orders VALUES (?, ?, 'new')", (n, f"customer {n}"))
    db.executemany("INSERT INTO items VALUES (?, ?, ?)", [(n, "borsch", 120), (n, "uzvar", 35)])
db.commit()

queries = []
db.set_trace_callback(queries.append)


@dataclass
class Order:                                    # an aggregate: needed to change an order
    id: int
    customer: str
    status: str
    prices: list

    def total(self):
        return sum(self.prices)


class OrderRepository:
    def get(self, id_):
        customer, status = db.execute("SELECT customer, status FROM orders WHERE id = ?", (id_,)).fetchone()
        return self._build(id_, customer, status)

    def list(self):
        return [self._build(*row) for row in db.execute("SELECT id, customer, status FROM orders").fetchall()]

    def _build(self, id_, customer, status):
        prices = [p for (p,) in db.execute("SELECT price FROM items WHERE order_id = ?", (id_,))]
        return Order(id_, customer, status, prices)


page = [(o.id, o.customer, o.total()) for o in OrderRepository().list()]
print(page[0], len(page))
print("queries:", len(queries))
```

```text
(1, 'customer 1', 155) 100
queries: 101
```

One query for the list and one more for every order. This is the well-known **N+1** problem. The page has three columns, and the program built a hundred full aggregates with rules that nobody asked about.

> 🤔 **Predict first:** does the page need the class `Order`? What does it do with it apart from reading?

## The solution: a separate function for reading

```python
def orders_page(limit=100):                     # a query: changes nothing
    return db.execute("""
        SELECT o.id, o.customer, sum(i.price)
        FROM orders o JOIN items i ON i.order_id = o.id
        GROUP BY o.id ORDER BY o.id LIMIT ?""", (limit,)).fetchall()


queries.clear()
fast = orders_page()
print(fast[0], len(fast), "| queries:", len(queries))
print("the same result:", fast == page)
```

```text
(1, 'customer 1', 155) 100 | queries: 1
the same result: True
```

The same result with one query. The rules stay in `Order` and work where an order is changed:

| | Writing (a command) | Reading (a query) |
|---|---|---|
| Example | `pay_order(ref, uow)` | `orders_page()` |
| Works with | one aggregate | rows from many tables |
| Rules | checks them | needs none |
| Returns | nothing or an id | exactly what is on the screen |
| Can be cached | no | yes |

This is CQRS already. It needs neither a second database nor a queue.

## The next step: a table for reading

If the page is opened thousands of times and the sums take long to calculate, the result can be stored ready. Such a table is called a **projection** (a read model). A handler of an [event](domain_events.md) updates it.

```python
db.execute("CREATE TABLE revenue (customer TEXT PRIMARY KEY, total INTEGER)")
waiting = []                                    # events that are not handled yet


def pay_order(id_):                             # a command
    order = OrderRepository().get(id_)
    db.execute("UPDATE orders SET status = 'paid' WHERE id = ?", (id_,))
    waiting.append((order.customer, order.total()))


def update_revenue():                           # the event handler
    while waiting:
        db.execute("INSERT INTO revenue VALUES (?, ?) ON CONFLICT (customer) "
                   "DO UPDATE SET total = total + excluded.total", waiting.pop(0))


def revenue_page():                             # a query
    return db.execute("SELECT * FROM revenue").fetchall()


pay_order(7)
print("at once:", revenue_page())
update_revenue()
print("later: ", revenue_page())
```

```text
at once: []
later:  [('customer 7', 155)]
```

Here is the price: between the command and the update of the projection, the page shows an old truth. This is called **eventual consistency**. For a revenue report it does not matter. For the word "paid" right after the payment it does: the customer will press the button again.

## Three levels, from the simplest

| Level | What is separate | When |
|---|---|---|
| 1 | functions: services write, selectors read | almost always |
| 2 | a projection table in the same database | the query is measured to be slow, and an index did not help |
| 3 | a separate database for reading | reading and writing must scale separately |

Move to the next level after a measurement, not in advance. Each one adds a place where the data can drift apart.

## In real projects

- **Django.** The first level is the pair of services and selectors, as in [Notes Chat App](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_selectors_full/). There `select_related`, `prefetch_related` and `annotate` remove N+1.
- **PostgreSQL.** The database itself can keep the projection: a `MATERIALIZED VIEW` refreshed on a schedule.

## Check your understanding

<details markdown="1">
<summary>Why may <code>orders_page</code> go around the repository?</summary>

The repository protects the rules when something changes. Reading changes nothing, so there is no rule to break.

</details>

<details markdown="1">
<summary>May the SQL query for the page calculate a discount?</summary>

It is risky: the rule of the discount would live in two places, and they would drift apart. Save the discounted price when you write, and let the page only show it.

</details>

<details markdown="1">
<summary>The handler of the projection got the same event twice. What happens to the revenue?</summary>

The amount is added twice. You need an idempotent handler, as in the chapter on [events](domain_events.md), or a projection that can be rebuilt from the table of orders.

</details>

**Change one requirement.** Iryna also wants to see the most expensive dish of each order. What do you change: the aggregate, the repository or the read function?

**What comes next.** We have seen each pattern on its own. Do they get along in one program: [all together](all_together.md).

<!-- links -->

## Related pages and links

- **In this book:** [Domain events](domain_events.md) · [Repository: the database behind a port](repository.md) · [All together](all_together.md)
- **Notes Chat App (Django):** [Django Selectors](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_selectors_full/)
- **Python documentation:** [`sqlite3`](https://docs.python.org/3/library/sqlite3.html)
- **Read more:** [Architecture Patterns with Python: CQRS](https://www.cosmicpython.com/book/chapter_12_cqrs.html)
