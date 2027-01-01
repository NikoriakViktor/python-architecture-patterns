---
title: "CQRS in Python: Example, Read Model and the N+1 Problem"
description: "CQRS in Python with SQLite: why an orders page makes 101 queries, how to read it with one, and when a separate table for reading is worth it."
---

# CQRS in Python: Example, Read Model and the N+1 Problem

## Monday afternoon. Which ninety? { #summary }

Anna had sorted out [the subscriber list](../behavioral/observer.md#crates) before lunch. Now Marta Petrivna wanted two figures. How much had she approved and how much still needed a decision?

The agent suggested making the totals editable. Anna tried two fictional requests. A for UAH 60 was approved, B for UAH 90 was pending.

“Tap the ninety and it moves into the next column. Nothing pending, a hundred and fifty approved.”

Solomiia turned card B over. On the back she wrote two requests for 40 and 50.

“Now approve just the one for forty.”

Nothing on the screen had changed. The same 60 and 90.

“I’ll add the number of requests,” Anna said.

Solomiia replaced 40 and 50 with 30 and 60. Anna took the pencil from her.

“Wait. If I add every number and amount, I’ll have the whole register back. You wanted two figures you could read on your phone. How am I supposed to get an individual request back out of two figures?”

> Which two sets of records give the same totals even with a count? What exactly is missing for a decision?

Marta Petrivna held up the summary sheet.

“Anna, where do I usually sign?”

“On the request. Oh. I’ve brought you the bottom line of the report to sign.”

Anna turned card B back over.

“I’ll calculate two totals for the overview. From there you can open a list. When you choose B, I’ll pass its ID and check again whether it can be approved. Even if you’ve had an old page open for an hour.”

She gave the agent two different jobs. A **query** returns a summary designed for reading. A **command** identifies a specific request and goes through the rules for changing it. Building separate read and write models is called **CQRS**. Here they share the same records. Permission checks are a separate requirement and apply regardless of what the screen shows.

### Follow one decision through the layers

| Question | Who answers it in this exercise? |
|---|---|
| Which request did the user select? | The interface supplies an ID |
| May this person approve expenses? | The application use case checks permissions |
| Can an approved request be approved again? | The domain object rejects a repeat |
| Where is the decision stored? | In a dictionary for now. Real storage can sit behind a [Repository](repository.md) |
| What will the board see? | The read model returns two totals |

**Before running it**, predict what Anna will see after trying to approve a request herself. Where will Marta Petrivna’s second attempt stop? Names stand for already established identities here. An application would get the identity from a verified session.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Expense:
    amount: int
    approved: bool = False

    def approve(self):
        if self.approved:
            raise ValueError("already approved")
        return Expense(self.amount, True)


def approve_expense(store, key, actor):
    if actor not in approvers:
        raise PermissionError(actor)
    store[key] = store[key].approve()


def summary(store):
    return {
        "approved": sum(e.amount for e in store.values() if e.approved),
        "pending": sum(e.amount for e in store.values() if not e.approved),
    }


approvers = {"Marta"}
records = {"A": Expense(60, True), "B": Expense(90)}
before = records.copy()
print(summary(records))
assert records == before
try:
    approve_expense(records, "B", "Anna")
except PermissionError:
    pass
assert records == before
approve_expense(records, "B", "Marta")
print(summary(records))
assert summary(records) == {"approved": 150, "pending": 0}
```

```text
{'approved': 60, 'pending': 90}
{'approved': 150, 'pending': 0}
```

**Test the agent’s design.** Replace B with requests C and D for UAH 40 and 50. Approve only C. If you see 100 and 50, try approving C again. Which check must still run even if the button is still visible?

**Switch domains.** A map shows the daily mean water level. Can you correct one faulty reading from that mean? Name the data you need for the display and the data you need to locate the original record. If one simple form will do, keep it simple.

[Tuesday. Four decisions Anna can explain without naming a pattern](../foundations/four_questions.md)

## From Anna’s old notebook. A hundred orders at Smachno

Once Iryna had to wait for the café’s order list to load. Anna thought opening one page meant one database query. Test her assumption below. Extra database calls can also be eliminated without CQRS.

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
