---
title: "Which Database to Choose: SQL vs NoSQL, Graph and Vector"
description: "SQL or NoSQL: how to choose a database for a Python application. Relational, document, graph or vector, each shape of data checked on SQLite."
---

# Which Database to Choose: SQL vs NoSQL, Graph and Vector

Anna finds four requests in an old email from Iryna: store orders with arbitrary extras, see sales by dish, know which customer invited whom, and search dishes with words like "something warm and sweet". Anna draws a diagram with four databases: document, relational, graph, vector. "Each is the best at its own thing," she says. "And each has to be installed, updated, backed up and kept consistent with the others," answers Maksym. "Which of these questions can one database not handle? Have you checked?"

Solomiia pointed at four copies of one surname. Anna put her pencil down.

“Four wishes, four stores. If a customer changes her name, how many answers will I have to correct?”

> Try the first three questions against one filing system. Which query actually stops you?

“I’ll try one database first. For every extra store I want a query that is demonstrably too slow or inaccurate.”

**In short.** You choose a database by the **questions you ask of the data**, not by fashion and not by future scale. Start with one relational database: it can do documents, simple graphs and search. Add a second system when you can name a specific question the first one failed at, and when you agree to pay for keeping two copies consistent.

The examples on this page continue one another: run them from top to bottom. They run on SQLite without third-party libraries; one block shows a query to the Neo4j graph database.

## The naive attempt: "the schema is flexible, let us store documents"

A document database stores an order whole, as one JSON document. To avoid installing anything, a Python dictionary stands in for it: for our question there is no difference.

```python
import json

documents = {
    "A-17": {"customer": "Olena", "items": [{"dish": "latte", "qty": 1, "price": 75, "extras": {"syrup": "caramel"}},
                                      {"dish": "croissant", "qty": 1, "price": 80}]},
    "B-04": {"customer": "Taras", "items": [{"dish": "latte", "qty": 2, "price": 75}]},
}

# 1. Show an order: one read, everything together
print(json.dumps(documents["A-17"]["items"][0], ensure_ascii=False))

# 2. The dish was renamed on the menu; new orders carry the new name
documents["C-01"] = {"customer": "Maria", "items": [{"dish": "classic latte", "qty": 3, "price": 75}]}

sold = {}
for order in documents.values():                # read all the documents
    for item in order["items"]:
        sold[item["dish"]] = sold.get(item["dish"], 0) + item["qty"]
print(sold)
```

```text
{"dish": "latte", "qty": 1, "price": 75, "extras": {"syrup": "caramel"}}
{'latte': 3, 'croissant': 1, 'classic latte': 3}
```

The document solves the first question perfectly: an order is read whole, and the extras bother nobody. On the second it stumbled twice. To count the sales we had to read *all* the orders, and one dish turned into two, because the name is copied into every document.

This is not a defect of a particular product but a property of the shape. Martin Fowler links document databases to aggregates: the approach "works really well when data access is aligned with the aggregates", and an analysis of sales "cuts across the aggregate structure" ([AggregateOrientedDatabase](https://martinfowler.com/bliki/AggregateOrientedDatabase.html)).

> 🤔 **Predict first:** the extras really are different for every dish, and a table with a column per extra would be terrible. Does it mean that tables have to be given up?

## Step 1. A document inside a table

What is constant goes into columns, and what really varies goes into one JSON column. SQLite can read JSON in queries ([JSON functions](https://www.sqlite.org/json1.html)), and PostgreSQL has the type [`jsonb`](https://www.postgresql.org/docs/current/datatype-json.html) for it.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
    CREATE TABLE menu_items (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE) STRICT;
    CREATE TABLE order_items (
        order_ref    TEXT NOT NULL,
        menu_item_id INTEGER NOT NULL REFERENCES menu_items (id),
        quantity     INTEGER NOT NULL CHECK (quantity > 0),
        unit_price   INTEGER NOT NULL,
        extras       TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(extras))
    ) STRICT;
    INSERT INTO menu_items VALUES (1, 'latte'), (2, 'croissant');
    INSERT INTO order_items VALUES
        ('A-17', 1, 1, 75, '{"syrup": "caramel"}'),
        ('A-17', 2, 1, 80, '{}'),
        ('B-04', 1, 2, 75, '{"milk": "oat"}');
    UPDATE menu_items SET name = 'classic latte' WHERE id = 1;
    INSERT INTO order_items VALUES ('C-01', 1, 3, 75, '{"milk": "oat"}');
""")

print(db.execute("""SELECT name, sum(quantity) FROM order_items
                    JOIN menu_items ON menu_items.id = menu_item_id
                    GROUP BY name ORDER BY name""").fetchall())
print(db.execute("""SELECT order_ref, quantity FROM order_items
                    WHERE extras ->> 'milk' = 'oat'""").fetchall())
```

```text
[('classic latte', 6), ('croissant', 1)]
[('B-04', 2), ('C-01', 3)]
```

The dish is one again, six portions, and the arbitrary extras are in place: you can even search by them. Two of Iryna's four wishes are covered by one database.

There is a limit here too. If a field from the JSON is searched all the time or is required, it belongs in a column. And large documents are inconvenient: the PostgreSQL documentation reminds that "any update acquires a row-level lock on the whole row".

### When a document database does fit

When the data really lives as self-contained documents: they are written and read whole, and there are almost no queries across them. Form drafts, product cards from a hundred suppliers, events from devices. The MongoDB documentation states the same principle: "data that's accessed together should be stored together". And it names the price honestly: "MongoDB does not currently enforce foreign key constraints. If you use references, your application must keep related data consistent" ([source](https://www.mongodb.com/docs/manual/data-modeling/)).

## Step 2. "Who invited whom": a graph in SQL

The links between customers are a graph: people are nodes and invitations are edges. In a table an edge takes one row. A query that walks along the edges is called recursive: it takes the people found and looks for their acquaintances while there is anyone to look for.

```python
db.executescript("""
    CREATE TABLE invited (who TEXT NOT NULL, whom TEXT NOT NULL, PRIMARY KEY (who, whom)) STRICT;
    INSERT INTO invited VALUES
        ('Olena', 'Taras'), ('Olena', 'Maria'), ('Taras', 'Dmytro'),
        ('Maria', 'Sofia'), ('Sofia', 'Dmytro'), ('Dmytro', 'Olena');
""")

REACHED = """
    WITH RECURSIVE reached (person, steps) AS (
        SELECT 'Olena', 0
        UNION
        SELECT whom, steps + 1 FROM reached JOIN invited ON who = person WHERE steps < 3
    )
    SELECT person, min(steps) FROM reached GROUP BY person ORDER BY 2, 1
"""
print(db.execute(REACHED).fetchall())
```

```text
[('Olena', 0), ('Maria', 1), ('Taras', 1), ('Dmytro', 2), ('Sofia', 2)]
```

Six lines of SQL, and the third wish is covered too. Note `steps < 3`: Dmytro invited Olena, there is a cycle in the graph, and without a limit the query would walk in circles forever.

> 🤔 **Predict first:** what if the question is not "who" but "**by what path**"? In a network of 40 people everyone invited four. How many different paths of up to seven steps start from one person?

```python
db.execute("CREATE TABLE knows (who INTEGER, whom INTEGER, PRIMARY KEY (who, whom))")
db.executemany("INSERT INTO knows VALUES (?, ?)",
               [(person, (person + step) % 40) for person in range(40) for step in (1, 3, 7, 12)])

PATHS = """
    WITH RECURSIVE walk (person, path, steps) AS (
        SELECT 0, '-0-', 0
        UNION ALL
        SELECT whom, path || whom || '-', steps + 1 FROM walk JOIN knows ON who = person
        WHERE steps < ? AND instr(path, '-' || whom || '-') = 0     -- do not go back to visited people
    )
    SELECT count(*), count(DISTINCT person) FROM walk
"""
for depth in (1, 3, 5, 7):
    paths, people = db.execute(PATHS, (depth,)).fetchone()
    print(f"depth {depth}: people {people:>2}, paths {paths}")
```

```text
depth 1: people  5, paths 5
depth 3: people 29, paths 85
depth 5: people 40, paths 1340
depth 7: people 40, paths 19006
```

There are only forty people, and already thousands of paths, and every step multiplies them by almost four. While the question is "who is reachable", SQL copes. When the answer is the *path itself*, especially the shortest one, the query tries everything in turn.

### The same task in a graph database

A graph database has a separate language for this. Here is a Cypher query to the same small graph of invitations: the shortest chain from Maria to Olena. It was run on Neo4j Community 2026.11.0 in Docker.

```cypher
MATCH path = SHORTEST 1 (a:Person {name: "Maria"})-[:INVITED]->+(b:Person {name: "Olena"})
RETURN [person IN nodes(path) | person.name] AS chain;
```

```text
chain
["Maria", "Sofia", "Dmytro", "Olena"]
```

The query describes the *picture* of a path, not the way to search for it: an arrow with a plus means "one or more steps", and `SHORTEST 1` asks for the shortest ([documentation](https://neo4j.com/docs/cypher-manual/current/patterns/shortest-paths/)). This is what a graph database gives an application: a shorter notation for complex routes and ready-made algorithms.

So a graph database fits when paths are the **main** question: logistics, fraudulent chains of payments, dependencies between parts. For "who invited whom" in a café a table is enough.

!!! warning "Graph queries in PostgreSQL 19"
    Articles of 2026 may tell you that PostgreSQL 19 got SQL/PGQ graph queries (`GRAPH_TABLE`). They were indeed added, but on 7 September 2026 they were reverted before the release: the feature "will not ship in PostgreSQL 19" ([Neon](https://neon.com/postgresql/postgresql-19/sql-pgq-graph-queries), [release notes](https://www.postgresql.org/docs/19/release-19.html)). Recursive queries work as before.

## Step 3. "Something warm and sweet": search by meaning

The fourth wish. Ordinary search looks for words, and Olena describes the *meaning*.

```python
import math

MENU = {                                        # sweet, warm, coffee
    "cocoa with marshmallow": (0.9, 0.9, 0.1),
    "latte": (0.3, 0.9, 0.9),
    "ice cream": (0.9, 0.0, 0.0),
    "pumpkin soup": (0.1, 0.9, 0.0),
}
wanted = (0.9, 0.8, 0.0)                        # "something warm and sweet"


def similarity(a, b):                           # the cosine of the angle: 1 means the same direction
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


print([dish for dish in MENU if "warm" in dish])
for dish in sorted(MENU, key=lambda dish: -similarity(MENU[dish], wanted)):
    print(f"{similarity(MENU[dish], wanted):.2f}", dish)
```

```text
[]
1.00 cocoa with marshmallow
0.75 ice cream
0.74 pumpkin soup
0.63 latte
```

The word search found nothing, and the comparison of vectors put cocoa first. Here three numbers are written by hand to make the idea visible. In real life an embedding model gives a vector of hundreds of numbers, and the rest is the same: find the nearest.

For a menu of two hundred dishes a loop like this is enough. When there are many vectors, a special index is needed. In PostgreSQL the extension [pgvector](https://github.com/pgvector/pgvector) adds it, and the vector lies in the same table as the dish. A separate vector database becomes a question when pgvector turned out to be too small on *your* data, and that has to be measured.

## What a second database costs

> 🤔 **Predict first:** Anna installs a separate search database anyway. A new dish is written first to the main one, then to the search one. What does a customer see if the server restarted between the two writes?

```python
search_index = {name for (name,) in db.execute("SELECT name FROM menu_items")}     # the second "database"


def add_dish(name, crash=False):
    with db:
        db.execute("INSERT INTO menu_items (name) VALUES (?)", (name,))
    if crash:
        raise ConnectionError("the server restarted")
    search_index.add(name)


try:
    add_dish("cocoa", crash=True)
except ConnectionError as error:
    print("ConnectionError:", error)

in_menu = {name for (name,) in db.execute("SELECT name FROM menu_items")}
print("in the menu, not in the search:", in_menu - search_index)

search_index = set(in_menu)                     # rebuild the copy from the source
print("after the rebuild:", in_menu - search_index)
```

```text
ConnectionError: the server restarted
in the menu, not in the search: {'cocoa'}
after the rebuild: set()
```

The dish exists, but it cannot be found. Two databases have no shared transaction, so such divergence is not an accident but the norm to prepare for. The rule that saves you: **one database is the source of truth, and the others are its copies** that can be rebuilt at any time. The [outbox](domain_events.md) can deliver changes to the copies reliably.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    App["the application"] -->|"writes here"| Main[("relational database<br>the source of truth")]
    Main -->|"events from the outbox"| Copies{"copies that<br>can be rebuilt"}
    Copies --> Search["search"]
    Copies --> Graph["graph"]
    Copies --> Cache["cache"]

    class App step
    class Main success
    class Copies decision
    class Search,Graph,Cache step
```

Fowler called an application with several stores polyglot persistence and warned about the price at once: "Each data storage mechanism introduces a new interface to be learned" ([article](https://martinfowler.com/bliki/PolyglotPersistence.html)). Add to that backups, updates, access rights and a person who knows what to do at three in the morning.

## How to choose

First write down the questions to the data, then look for them in the table. It is assembled from the examples of this page and the documentation; it is a guideline, not a law.

| Question to the data | Where to start | When to add a separate system |
|---|---|---|
| different cuts: by dish, customer, month | a relational database | reports have started to disturb the application |
| rules across several tables | a relational database | — |
| arbitrary fields in a part of the data | a JSON column next to ordinary ones | almost everything is self-contained documents |
| who is linked to whom within a few steps | a recursive query | the answer is the path itself, graph algorithms |
| similar in meaning | a loop, then pgvector | a measured limit on your own data |
| one value by key, very often | the same database with an index | a cache such as [Valkey](https://valkey.io/); its data may be lost |

To keep a wrong choice from becoming a verdict, hold data access behind a [repository](repository.md): the use cases will not know what stands behind the port. It cannot hide the difference completely. The method `sales_by_dish()` is one query in a relational database and a read of everything in a document one.

### SQLite, PostgreSQL and a managed database in the cloud

| | When it fits | What stays with you |
|---|---|---|
| **SQLite** | one server or an application on a device, learning, tests | a copy of the database file |
| **PostgreSQL on your own server** | several processes write at once; there is someone to look after it | everything: backups, updates, recovery |
| **Managed PostgreSQL in the cloud** | there is nobody to look after the database | the schema, indexes, rights, the bill, and checking that a backup really restores |

The cloud takes over the care of the server but not the decisions of this page: a badly chosen data shape is just as inconvenient in the cloud, only you also pay for it every month.

## Write the decision down

In a year nobody will remember why this was chosen. Five lines in the repository are enough; such a record is called an ADR (architecture decision record).

```markdown
# Decision 4: one PostgreSQL database
- **Questions:** sales by dish, extras, invitations, search by meaning
- **Decision:** tables + jsonb for extras + a recursive query + pgvector
- **Rejected:** document, graph and vector databases: no question requires them
- **We will revisit if:** search by meaning takes longer than 200 ms on the real menu
```

The last line is the most valuable: it says which event changes the decision. Until it happens, a second database is not needed.

## Check your understanding

<details markdown="1">
<summary>Why did "latte" split into two dishes in the example with documents and not in the tables?</summary>

The document holds a copy of the name, and the old copy does not change with the menu. The table holds the reference `menu_item_id`, and the name is recorded once. It is the rule "each fact once" from the [chapter on the schema](schema_design.md).

</details>

<details markdown="1">
<summary>Why does the recursive query have the limit <code>steps &lt; 3</code>?</summary>

The graph has a cycle: Olena → Taras → Dmytro → Olena. The number of steps is different every time, so `UNION` does not consider the rows repeats, and the query would not stop by itself.

</details>

<details markdown="1">
<summary>The search database crashed and lost all its data. How bad is it?</summary>

If it is a copy, it is unpleasant: the search does not work until it is rebuilt from the main database. If it held something that exists nowhere else, the data is lost. So the rule "there is one source of truth" is worth checking before an accident.

</details>

**Change one requirement.** "Smachno" becomes a chain of 300 cafés, and each of them writes orders around the clock. Which of the questions on this page change, and which do not? Which line of the ADR fires first?

**What comes next.** One line of the table was left without an answer: "reports have started to disturb the application". The [chapter on data for reports](analytics_data.md) starts from it.

<!-- links -->

## Related pages and links

- **In this book:** [Data for reports](analytics_data.md) · [Database design](schema_design.md) · [Classes and tables](classes_and_tables.md) · [Repository](repository.md) · [Events and the outbox](domain_events.md) · [CQRS](cqrs_and_events.md)
- **Other books:** [data analysis and DuckDB](https://nikoriak.dev/data-science-visualization/) · [PostgreSQL in the Django book](https://nikoriak.dev/notes_chat_app/) · [databases in FastAPI](https://nikoriak.dev/news_hub/)
- **Documentation:** [recursive queries in SQLite](https://www.sqlite.org/lang_with.html) · [and in PostgreSQL](https://www.postgresql.org/docs/current/queries-with.html) · [JSON (PostgreSQL)](https://www.postgresql.org/docs/current/datatype-json.html) · [full-text search](https://www.postgresql.org/docs/current/textsearch.html) · [Cypher](https://neo4j.com/docs/cypher-manual/current/introduction/) · [pgvector](https://github.com/pgvector/pgvector)
- **Read more:** [AggregateOrientedDatabase (Fowler)](https://martinfowler.com/bliki/AggregateOrientedDatabase.html) · [PolyglotPersistence (Fowler)](https://martinfowler.com/bliki/PolyglotPersistence.html) · [Data modeling (MongoDB)](https://www.mongodb.com/docs/manual/data-modeling/)
