---
title: "Database Schema Design: Steps, Normalization, Example"
description: "How to design a database schema: each fact once, normalization through three failures, keys, constraints, money as integers, an index. Examples in SQLite."
---

# Database Schema Design: Steps, Normalization, Example

Anna gives Solomiia a copy of an old spreadsheet with fictional names. For years Iryna kept the orders of "Smachno" in a spreadsheet: a row per order, with the customer, the phone, the list of dishes and the total in it. Anna moves it into a database as it is. A week later Olena changes her phone number, and she has two phones in the database. "Which one is right?" asks Iryna. "Both are recorded with the same confidence," says Maksym. "The database does not know that this is one fact: we did not tell it."

Anna found both of Olena’s orders.

“Overwrite the old number and I lose yesterday’s contact. Keep both and whom do I call today?”

> Ask what each number describes. The person now or a particular delivery then?

“Two different facts. The current contact belongs to the customer. If history matters, I’ll also keep the number used for that delivery.”

**In short.** A schema is designed from a list of facts about the domain. Two questions for every table: is each fact recorded **once**, and is every rule that binds everyone recorded as a **constraint in the database**. Code can be bypassed: there is a second service, a script, a manual fix. A database constraint cannot.

The examples on this page continue one another: run them from top to bottom. They run on SQLite from the [`sqlite3`](https://docs.python.org/3/library/sqlite3.html) module; the differences in PostgreSQL are collected in a table at the end.

## The naive attempt: a table like a notebook

```python
import sqlite3

flat = sqlite3.connect(":memory:")
flat.executescript("""
    CREATE TABLE orders_flat (order_id INTEGER, customer TEXT, phone TEXT, items TEXT, total INTEGER);
    INSERT INTO orders_flat VALUES
        (1, 'Olena', '050-111', 'latte, croissant', 155),
        (2, 'Olena', '050-111', 'espresso, espresso', 100),
        (3, 'Taras', '067-222', 'latte', 75);
""")

# 1. Olena changed her phone; it was fixed in the latest order
flat.execute("UPDATE orders_flat SET phone = '050-999' WHERE order_id = 2")
print(flat.execute("SELECT DISTINCT customer, phone FROM orders_flat WHERE customer = 'Olena'").fetchall())

# 2. How many espressos were sold?
print(flat.execute("SELECT count(*) FROM orders_flat WHERE items LIKE '%espresso%'").fetchone())

# 3. Taras's order was cancelled and deleted
flat.execute("DELETE FROM orders_flat WHERE order_id = 3")
print(flat.execute("SELECT count(*) FROM orders_flat WHERE customer = 'Taras'").fetchone())
```

```text
[('Olena', '050-111'), ('Olena', '050-999')]
(1,)
(0,)
```

Three queries, three failures:

1. Olena has two phones. The phone is recorded in each of her orders, and it is easy to forget to fix it "everywhere".
2. Two espressos were sold, and the database says "one": it sees one line of text, not two dishes.
3. Taras disappeared together with the order. His phone lived only in that row.

> 🤔 **Predict first:** how many different facts are recorded in one row of this table? Try to list them as sentences: "a customer has…", "an order contains…".

## Step 1. Facts first, tables second

Let us write down what we know about the café in plain sentences. Each sentence is one kind of fact.

| Fact | Where it lives |
|---|---|
| A customer has a name and a phone. | `customers` |
| A dish has a name and a current price. | `menu_items` |
| A customer placed an order; it has a status. | `orders` |
| An order contains a dish in some quantity at the price of that moment. | `order_items` |
| A payment arrived for an order. | `payments` |

The fourth row is easy to miss: nobody says "an order line" in a conversation. But this relationship has its own data (the quantity, the price), so it becomes a table.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Customers["customers<br>name, phone"]
    Orders["orders<br>status"]
    Items["order_items<br>quantity, price then"]
    Menu["menu_items<br>name, price now"]
    Payments["payments<br>amount, status"]

    Orders -->|customer_id| Customers
    Items -->|order_id| Orders
    Items -->|menu_item_id| Menu
    Payments -->|order_id| Orders

    class Customers,Menu step
    class Orders warning
    class Items,Payments decision
```

An arrow goes from the table that stores a reference to the table it refers to. The reference always lies on the "many" side: a customer has many orders, so `customer_id` is in `orders`.

```python
def connect():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")      # in SQLite foreign keys have to be switched on
    return db


SCHEMA = """
    CREATE TABLE customers (
        id    INTEGER PRIMARY KEY,
        name  TEXT NOT NULL,
        phone TEXT NOT NULL UNIQUE
    ) STRICT;
    CREATE TABLE menu_items (
        id    INTEGER PRIMARY KEY,
        name  TEXT NOT NULL UNIQUE,
        price INTEGER NOT NULL CHECK (price > 0)
    ) STRICT;
    CREATE TABLE orders (
        id          INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers (id) ON DELETE RESTRICT,
        status      TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'paid', 'refunded'))
    ) STRICT;
    CREATE TABLE order_items (
        id           INTEGER PRIMARY KEY,
        order_id     INTEGER NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
        menu_item_id INTEGER NOT NULL REFERENCES menu_items (id),
        quantity     INTEGER NOT NULL CHECK (quantity > 0),
        unit_price   INTEGER NOT NULL CHECK (unit_price > 0),
        UNIQUE (order_id, menu_item_id)
    ) STRICT;
    CREATE TABLE payments (
        id       INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL REFERENCES orders (id),
        amount   INTEGER NOT NULL CHECK (amount > 0),
        status   TEXT NOT NULL CHECK (status IN ('failed', 'succeeded'))
    ) STRICT;
    CREATE UNIQUE INDEX one_successful_payment ON payments (order_id) WHERE status = 'succeeded';
"""
DATA = """
    INSERT INTO customers VALUES (1, 'Olena', '050-111'), (2, 'Taras', '067-222');
    INSERT INTO menu_items VALUES (1, 'latte', 75), (2, 'croissant', 80), (3, 'espresso', 50);
    INSERT INTO orders (id, customer_id) VALUES (1, 1), (2, 1), (3, 2);
    INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES
        (1, 1, 1, 75), (1, 2, 1, 80), (2, 3, 2, 50), (3, 1, 1, 75);
"""
db = connect()
db.executescript(SCHEMA + DATA)

db.execute("UPDATE customers SET phone = '050-999' WHERE id = 1")
print(db.execute("SELECT name, phone FROM customers WHERE id = 1").fetchall())

print(db.execute("""SELECT sum(quantity) FROM order_items
                    JOIN menu_items ON menu_items.id = menu_item_id
                    WHERE name = 'espresso'""").fetchone())

db.execute("DELETE FROM orders WHERE id = 3")
print(db.execute("SELECT name, phone FROM customers WHERE id = 2").fetchall())
print(db.execute("SELECT count(*) FROM order_items WHERE order_id = 3").fetchone())
```

```text
[('Olena', '050-999')]
(2,)
[('Taras', '067-222')]
(0,)
```

The same three actions and not a single failure: one phone, two espressos, Taras stayed. The lines of the deleted order went with it, because the schema says so: `ON DELETE CASCADE`. A line without an order makes no sense, and a customer without orders does, so `RESTRICT` stands there.

### What it is called

What we did is called **normalization**, and the three failures at the start are violations of the three **normal forms**. In 1983 William Kent described each of them in one sentence ([the paper](https://www.bkent.net/Doc/simple5.htm)):

| Form | In Kent's words | In the café |
|---|---|---|
| first | «First normal form excludes variable repeating fields and groups» | `'espresso, espresso'` in one field |
| second | «Second normal form is violated when a non-key field is a fact about a subset of a key» | the dish name recorded in every order line |
| third | «Third normal form is violated when a non-key field is a fact about another non-key field» | the phone in an order: it is a fact about the customer, not about the order |

You may forget the names of the forms. The question behind them is one: **what is this column about?** If it is not about the thing that the table's key identifies, it belongs in another table.

## Step 2. The same value is not yet the same fact

> 🤔 **Predict first:** the price of a latte is in `menu_items.price` and in `order_items.unit_price`. Is it duplication that has to be removed?

```python
TOTAL = "SELECT sum(quantity * unit_price) FROM order_items WHERE order_id = 1"
print("before the price change:", db.execute(TOTAL).fetchone())

db.execute("UPDATE menu_items SET price = 85 WHERE name = 'latte'")
print("after:", db.execute(TOTAL).fetchone())
print(db.execute("SELECT price FROM menu_items WHERE name = 'latte'").fetchone())
```

```text
before the price change: (155,)
after: (155,)
(85,)
```

No, these are two different facts: "a latte costs 85 now" and "Olena paid 75 for a latte then". If the order total were computed from the menu, every price change would rewrite the past. The rule "each fact once" is about facts, not about numbers that happen to coincide.

## Step 3. Rules that the database checks

Every `NOT NULL`, `UNIQUE`, `CHECK` and `REFERENCES` in the schema is a domain rule. Let us try to break them all.

```python
db.execute("INSERT INTO payments (order_id, amount, status) VALUES (1, 155, 'failed'), (1, 155, 'succeeded')")

attempts = [
    ("an order of a missing customer", "INSERT INTO orders (customer_id) VALUES (999)"),
    ("zero dishes in a line", "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (2, 1, 0, 85)"),
    ("no quantity given", "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (2, 1, NULL, 85)"),
    ("the same dish a second time", "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (2, 3, 1, 50)"),
    ("someone else's phone", "INSERT INTO customers (name, phone) VALUES ('Dmytro', '067-222')"),
    ("an invented status", "UPDATE orders SET status = 'done' WHERE id = 1"),
    ("a second successful payment", "INSERT INTO payments (order_id, amount, status) VALUES (1, 155, 'succeeded')"),
    ("a price as a word", "UPDATE menu_items SET price = 'expensive' WHERE id = 1"),
    ("delete a customer with orders", "DELETE FROM customers WHERE id = 1"),
]
for title, sql in attempts:
    try:
        db.execute(sql)
        print(f"{title}: accepted")
    except sqlite3.Error as error:
        print(f"{title}:\n    {error}")
```

```text
an order of a missing customer:
    FOREIGN KEY constraint failed
zero dishes in a line:
    CHECK constraint failed: quantity > 0
no quantity given:
    NOT NULL constraint failed: order_items.quantity
the same dish a second time:
    UNIQUE constraint failed: order_items.order_id, order_items.menu_item_id
someone else's phone:
    UNIQUE constraint failed: customers.phone
an invented status:
    CHECK constraint failed: status IN ('new', 'paid', 'refunded')
a second successful payment:
    UNIQUE constraint failed: payments.order_id
a price as a word:
    cannot store TEXT value in INTEGER column menu_items.price
delete a customer with orders:
    FOREIGN KEY constraint failed
```

Nine attempts, nine refusals, and not a line of Python for the checks. A few things are worth noticing:

- **A failed and a successful payment went through, and a second successful one did not.** A *partial unique index* did that: uniqueness applies only to the rows where `status = 'succeeded'`. Beginners usually write the rule "an order is paid once" in code; the database can do it by itself.
- **`STRICT` stopped the price as a word.** Without it SQLite would store text in a numeric column ([STRICT tables](https://www.sqlite.org/stricttables.html)).
- **`NOT NULL` stopped the `NULL`, not `CHECK`.** The condition `quantity > 0` is not false for `NULL`, so `CHECK` lets it through. If a value is required, write `NOT NULL`.

### The SQLite trap: foreign keys are off

```python
forgetful = sqlite3.connect(":memory:")         # without PRAGMA foreign_keys = ON
forgetful.executescript(SCHEMA)
forgetful.execute("INSERT INTO orders (customer_id) VALUES (999)")
print(forgetful.execute("SELECT id, customer_id FROM orders").fetchall())
```

```text
[(1, 999)]
```

The same schema accepted an order of a customer who does not exist. The SQLite documentation says it plainly: "Foreign key constraints are disabled by default (for backwards compatibility), so must be enabled separately for each database connection" ([source](https://www.sqlite.org/foreignkeys.html)). That is why one function, `connect()`, creates the connection in the examples of this book. In PostgreSQL foreign keys always work.

### What a constraint cannot do

`CHECK` sees only one row. The rule "the sum of refunds does not exceed the payment" is about several rows, and it cannot be written as a `CHECK`; the PostgreSQL documentation says that the database "does not support CHECK constraints that reference table data other than the new or updated row being checked" ([source](https://www.postgresql.org/docs/current/ddl-constraints.html)). Code checks such rules inside one transaction. That is the job of an aggregate from the [chapter on DDD](ddd_building_blocks.md) and the subject of the [next chapter](class_design.md).

| Rule | How to record it |
|---|---|
| a value is required | `NOT NULL` |
| a rule about one row | `CHECK` |
| no two alike | `UNIQUE` or a partial unique index |
| a reference to an existing row | `REFERENCES` + `ON DELETE` |
| a rule about several rows | code in one transaction (an aggregate) |
| a rule about the outside world | application code |

## Keys: `id` and the natural key together

A **natural key** is what a thing is recognised by in real life: the customer's phone, the dish name. A **surrogate key** is a number that means nothing, our `id`. The schema above has both, and each has its own job:

- other tables refer to `id`: it never changes, even when Olena changes her phone;
- `UNIQUE` on the natural key prevents the same thing from being created twice.

A typical mistake: add `id` and consider uniqueness ensured. Without `UNIQUE (phone)` two Olenas with different `id` values appear in the database. The same in `order_items`: `id` for references plus `UNIQUE (order_id, menu_item_id)`, so that the same dish does not stand in an order as two rows.

## Money: integers, not floats

```python
print(db.execute("SELECT 0.1 + 0.2 = 0.3, 10 + 20 = 30").fetchone())
print(db.execute("SELECT 0.1 + 0.2").fetchone())
```

```text
(0, 1)
(0.30000000000000004,)
```

For the database, 0.1 + 0.2 does not equal 0.3. It is a property of binary fractions, not a bug in SQLite; its documentation warns: "If you need an exact answer, you should not use binary-64 floating-point values, in SQLite or in any other product" ([source](https://www.sqlite.org/floatingpoint.html)). So money is stored as an integer in the smallest units: cents, or kopiykas for the hryvnia. The prices in the examples of this book are integers too, but in whole hryvnias: the numbers are easier to read that way. PostgreSQL also has the exact type `numeric`, and its documentation recommends it: "If you require exact storage and calculations (such as for monetary amounts), use the numeric type instead" ([source](https://www.postgresql.org/docs/current/datatype-numeric.html)).

## An index: a copy for a known query

> 🤔 **Predict first:** the "My orders" page looks for orders by `customer_id`. There is a foreign key on this column. Is there an index on it?

```python
PLAN = "EXPLAIN QUERY PLAN SELECT id, status FROM orders WHERE customer_id = 1"
print(db.execute(PLAN).fetchone()[-1])

db.execute("CREATE INDEX orders_by_customer ON orders (customer_id)")
print(db.execute(PLAN).fetchone()[-1])
```

```text
SCAN orders
SEARCH orders USING INDEX orders_by_customer (customer_id=?)
```

`SCAN` means that the database reads the whole table; `SEARCH ... USING INDEX` means that it goes straight to the rows it needs. A foreign key does not create an index: you add it separately, and this is true for PostgreSQL too.

An index is not free. Markus Winand puts it this way: "an index is pure redundancy" ([Use The Index, Luke](https://use-the-index-luke.com/sql/anatomy)): it is an ordered copy of a part of the table that the database updates on every write. So indexes are not added "just in case". The starting set is simple: the foreign key columns you search by, and whatever already has `UNIQUE`. The rest is added when a plan shows `SCAN` on a large table.

## A table card

Before the code of a class you fill in a class card; we get to it in the [next chapter](class_design.md). Tables have a card of their own, and it is worth filling in before `CREATE TABLE`:

| Question | `order_items` |
|---|---|
| What fact does a row store? | an order contains a dish in some quantity at the price of that moment |
| What identifies a row in real life? | order + dish → `UNIQUE (order_id, menu_item_id)` |
| What does it refer to? | `orders` (goes away with the order), `menu_items` |
| What is always true? | the quantity and the price are greater than zero, both required |
| Which queries read it? | all lines of an order → the index already exists thanks to `UNIQUE` |

## SQLite and PostgreSQL

| | SQLite | PostgreSQL |
|---|---|---|
| Foreign keys | switch on in every connection | always on |
| Column types | strict only in `STRICT` tables | always strict |
| Surrogate key | `INTEGER PRIMARY KEY` | [`GENERATED ALWAYS AS IDENTITY`](https://www.postgresql.org/docs/current/ddl-identity-columns.html) |
| Money | an integer | an integer or `numeric` |
| A point in time | text in ISO 8601 format | [`timestamptz`](https://www.postgresql.org/docs/current/datatype-datetime.html) |
| Partial unique index | [yes](https://www.sqlite.org/partialindex.html) | [yes](https://www.postgresql.org/docs/current/indexes-partial.html) |

The community page ["Don't Do This"](https://wiki.postgresql.org/wiki/Don%27t_Do_This) lists what is better avoided in PostgreSQL (`serial`, `timestamp` without a time zone, the `money` type).

## When you do not need it

- One-off data: parse a file, count, throw away. A flat table is fine here.
- Reports and analytics. There data is deliberately kept in wide tables with repetition, because it is only read. Kent admitted this cost of normalization: the normal forms, in his words, "tend to penalize retrieval".

## Check your understanding

<details markdown="1">
<summary>Why is <code>customer_id</code> in <code>orders</code> and not a list of orders in <code>customers</code>?</summary>

A list in one field is the same `'espresso, espresso'`: the database can neither count nor check it. The reference goes on the "many" side, one per row.

</details>

<details markdown="1">
<summary>Why <code>UNIQUE (phone)</code> if the table already has <code>id</code>?</summary>

`id` tells rows apart, not people. Without `UNIQUE` the same customer appears twice with different `id` values, and her orders are split between two records.

</details>

<details markdown="1">
<summary>The check "the quantity is greater than zero" is both in the class and in the database. Is it duplication?</summary>

These are two lines of defence with different jobs. The class gives a clear error early, to the person writing code. The database stops everyone else: a script, a second service, a manual fix. If you have to choose one, keep the one in the database.

</details>

<details markdown="1">
<summary>Why was the order total not stored as a column <code>total</code> in <code>orders</code>?</summary>

It can be computed from the lines, so a separate column would be a second record of the same fact, and the two could diverge. If computing it becomes slow, a copy is added deliberately and updated in the same transaction.

</details>

**Change one requirement.** Iryna wants discounts for regular customers: each has their own percentage. What fact is it, in which table does it live, and which constraint does it need?

**What comes next.** The tables are ready, and the first idea now is a class for each of them. The [next chapter](class_design.md) shows why this leaves a rule without an owner.

<!-- links -->

## Related pages and links

- **In this book:** [Class design: from a scenario to responsibilities](class_design.md) · [Repository: the database behind a port](repository.md) · [DDD: entity, value object, aggregate](ddd_building_blocks.md)
- **Other books:** [SQL and pandas in the data analysis book](https://nikoriak.dev/data-science-visualization/) · [Django models](https://nikoriak.dev/notes_chat_app/) · [databases in FastAPI](https://nikoriak.dev/news_hub/)
- **Documentation:** [constraints in PostgreSQL](https://www.postgresql.org/docs/current/ddl-constraints.html) · [foreign keys in SQLite](https://www.sqlite.org/foreignkeys.html) · [EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html) · [`sqlite3`](https://docs.python.org/3/library/sqlite3.html)
- **Read more:** [A Simple Guide to Five Normal Forms (William Kent, 1983)](https://www.bkent.net/Doc/simple5.htm) · [Use The Index, Luke (Markus Winand)](https://use-the-index-luke.com/) · [Don't Do This (PostgreSQL wiki)](https://wiki.postgresql.org/wiki/Don%27t_Do_This)
