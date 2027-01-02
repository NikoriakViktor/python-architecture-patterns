---
title: "Zero-Downtime Database Migrations: Expand, Migrate, Contract"
description: "Changing a database schema under a running application: migrations as scripts, expand – migrate – contract, old and new code side by side. SQLite examples."
---

# Zero-Downtime Database Migrations: Expand, Migrate, Contract

Anna suggests replaying an old Smachno migration on the practice database: the column `phone` becomes `phone_number`. Anna writes one line of `ALTER TABLE`, updates the code and deploys. The site already runs the new version, and the till in the hall runs the old one for another minute. Three orders fail with an error during that minute. "But I changed both the database and the code," says Anna. "At the same moment?" asks Maksym. "There is one database, and there are always two versions of the code during a deployment."

Anna tried replaying that minute backwards.

“Code first and the new field is missing. Database first and the old one is gone. What can possibly go first?”

> Draw the minute when both versions are live. Which name does each read?

“For that minute I need both. Add a field, keep writes consistent, migrate the data. Retire the old field only after checking the last reader.”

**In short.** A schema changes together with the application, and every change is recorded as a **migration**: a small script in the repository, applied once and in order. A dangerous change (rename, split, delete) is broken into steps, each compatible with both the old and the new code: **expand, migrate, contract**.

The examples on this page continue one another: run them from top to bottom. They run on SQLite; a separate section covers what is specific to PostgreSQL.

## The naive attempt: rename in one line

```python
import sqlite3


def fresh():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT) STRICT;
        INSERT INTO customers VALUES (1, 'Olena', '050-111'), (2, 'Taras', '067-222');
    """)
    return db


def code_v1(db):                                # the old version: knows only phone
    db.execute("INSERT INTO customers (name, phone) VALUES ('guest', '000-1')")
    return db.execute("SELECT name, phone FROM customers").fetchall()


def code_v3(db):                                # the new version: knows only phone_number
    db.execute("INSERT INTO customers (name, phone_number) VALUES ('guest', '000-3')")
    return db.execute("SELECT name, phone_number FROM customers").fetchall()


def check(db, code):
    try:
        code(db)
        return "works"
    except sqlite3.Error as error:
        return f"fails ({error})"


db = fresh()
db.execute("ALTER TABLE customers RENAME COLUMN phone TO phone_number")
print("the new version:", check(db, code_v3))
print("the old version:", check(db, code_v1))
```

```text
the new version: works
the old version: fails (table customers has no column named phone)
```

The new version works and the old one fails. If you deploy the code first and change the database afterwards, the new one fails. Whatever the order, there is a gap when one of the versions is incompatible with the schema.

> 🤔 **Predict first:** is there a state of the schema that both versions work with at once? What should it look like?

## Step 1. A change as a script in the repository

First, how changes are recorded at all. An `ALTER TABLE` typed by hand on the server is not visible in the history, cannot be repeated on another machine, and nobody knows whether it has already been run. A migration solves all three problems: it is a file in the repository plus a table in the database that remembers what has been applied.

```python
MIGRATIONS = [
    ("001_add_phone_number", "ALTER TABLE customers ADD COLUMN phone_number TEXT"),
    ("002_copy_phone", "UPDATE customers SET phone_number = phone WHERE phone_number IS NULL"),
    ("003_drop_phone", "ALTER TABLE customers DROP COLUMN phone"),
]


def migrate(db, upto="999"):
    db.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
    applied = {row[0] for row in db.execute("SELECT name FROM schema_migrations")}
    for name, sql in MIGRATIONS:
        if name in applied or name[:3] > upto:
            continue
        with db:                                # the change and its mark in one transaction
            db.execute(sql)
            db.execute("INSERT INTO schema_migrations VALUES (?)", (name,))
        print("applied", name)


db = fresh()
migrate(db, upto="001")
migrate(db, upto="001")                         # a second run does nothing
print([row[1] for row in db.execute("PRAGMA table_info(customers)")])
```

```text
applied 001_add_phone_number
['id', 'name', 'phone', 'phone_number']
```

This is how [Django migrations](https://docs.djangoproject.com/en/6.1/topics/migrations/) and [Alembic](https://alembic.sqlalchemy.org/en/latest/) for SQLAlchemy work: numbered files and a table of applied ones. Pramod Sadalage and Martin Fowler described this approach as evolutionary database design; their practices include "All database artifacts are version controlled with application code", and about the size of changes they write: "The concept of chaining together a sequence of very small changes is much the same for databases as it is for code" ([Evolutionary Database Design](https://martinfowler.com/articles/evodb.html)).

## Step 2. Expand, migrate, contract

The answer to the question above: yes, such a state exists. It is a schema where **both columns exist at the same time**. A rename is split into three migrations, and between them you deploy an intermediate version of the code that writes to both columns.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    S0["only phone"] -->|"001 expand"| S1["phone + phone_number"]
    S1 -->|"002 migrate"| S2["both, data copied"]
    S2 -->|"003 contract"| S3["only phone_number"]

    class S0 step
    class S1,S2 decision
    class S3 success
```

```python
def code_v2(db):                                # the intermediate version: writes both, reads the new or the old
    db.execute("INSERT INTO customers (name, phone, phone_number) VALUES ('guest', '000-2', '000-2')")
    return db.execute("SELECT name, coalesce(phone_number, phone) FROM customers").fetchall()


STATES = [("before the changes", "000"), ("after 001", "001"),
          ("after 002", "002"), ("after 003", "003")]
VERSIONS = [("v1", code_v1), ("v2", code_v2), ("v3", code_v3)]

import contextlib
import io

for title, upto in STATES:
    cells = []
    for label, code in VERSIONS:
        db = fresh()
        with contextlib.redirect_stdout(io.StringIO()):
            migrate(db, upto)
        ok = check(db, code) == "works"
        cells.append(f"{label} {'✓' if ok else '✗'}")
    print(f"{title:<18}", "  ".join(cells))
```

```text
before the changes v1 ✓  v2 ✗  v3 ✗
after 001          v1 ✓  v2 ✓  v3 ✓
after 002          v1 ✓  v2 ✓  v3 ✓
after 003          v1 ✗  v2 ✗  v3 ✓
```

After migrations 001 and 002 all three versions work with the schema. It is in this interval that you deploy first v2, then v3, and no deployment falls into an incompatible state:

| Step | What we do | Which code versions are alive |
|---|---|---|
| 1 | migration 001: add `phone_number` | v1 |
| 2 | deploy v2: writes to both columns | v1 and v2 |
| 3 | migration 002: copy the old data | v2 |
| 4 | deploy v3: knows only `phone_number` | v2 and v3 |
| 5 | migration 003: drop `phone` | v3 |

This technique is called a **parallel change** or "expand and contract"; Danilo Sato describes its three phases as "expand, migrate, and contract" ([ParallelChange](https://martinfowler.com/bliki/ParallelChange.html)). Five steps instead of one look excessive, but each is safe by itself, and you can stop after any of them.

## Step 3. Working does not yet mean the data is intact

> 🤔 **Predict first:** in the table above v3 "works" right after migration 001. What does the new version see if you deploy it at this step, skipping the copy?

```python
db = fresh()
with contextlib.redirect_stdout(io.StringIO()):
    migrate(db, upto="001")
print(code_v3(db))
```

```text
[('Olena', None), ('Taras', None), ('guest', '000-3')]
```

There is no error, and the phones of Olena and Taras have vanished for the new version: they are in the old column. This is worse than a crash, because nobody notices at once. So the last migration is worth protecting with a check: it does not drop the column while anything in it is not copied.

```python
def drop_phone_safely(db):
    left = db.execute("""SELECT count(*) FROM customers
                         WHERE phone IS NOT NULL AND phone_number IS NOT phone""").fetchone()[0]
    if left:
        raise RuntimeError(f"rows not copied: {left}")
    db.execute("ALTER TABLE customers DROP COLUMN phone")


db = fresh()
with contextlib.redirect_stdout(io.StringIO()):
    migrate(db, upto="002")
code_v1(db)                                     # an old version still runs somewhere and writes only to phone
try:
    drop_phone_safely(db)
except RuntimeError as error:
    print("RuntimeError:", error)

db.execute("UPDATE customers SET phone_number = phone WHERE phone_number IS NULL")
drop_phone_safely(db)
print(db.execute("SELECT name, phone_number FROM customers").fetchall())
```

```text
RuntimeError: rows not copied: 1
[('Olena', '050-111'), ('Taras', '067-222'), ('guest', '000-1')]
```

An old version managed to write a customer after the copy, and the check caught it. Two rules follow: the copy is repeated while the old code is still alive somewhere, and before every drop you check that dropping is already safe.

One more trap in the same place. If the old column were `NOT NULL`, version v3, which does not write to it, would fail until the very drop. Then one more expansion step goes before v3: the old column is made optional.

## A migration generator sees the difference, not the intent

Django and Alembic can write migrations themselves by comparing the classes with the schema. Nobody tells them why the schema changed. A renamed column looks in the difference like "one vanished, another appeared". The Alembic documentation says it plainly: "Changes of column name. Like table name changes, these are detected as a column add/drop pair, which is not at all the same as a name change", and in general: "It is always necessary to manually review and correct the candidate migrations that autogenerate produces" ([source](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)).

A "drop and add" pair means lost data. So a generated migration is always read before it is applied, just like a change in code. This holds for migrations written by an [AI agent](agent_codebase.md) too.

## PostgreSQL: a change can be compatible and still stop the site

On a large table a second danger appears, one you cannot see in SQLite on two rows: **locks**. While the database alters a table, other queries to it wait. This section relies on the PostgreSQL documentation; it was not run on this page.

| Change | How to do it safely |
|---|---|
| add a column with a constant default | fast on any table: "making the ALTER TABLE very fast even on large tables" ([ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)) |
| add an index | `CREATE INDEX CONCURRENTLY`; a plain `CREATE INDEX` blocks writes: "Normally PostgreSQL locks the table to be indexed against writes" ([CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html)) |
| any `ALTER TABLE` on a busy table | first `SET lock_timeout`, so that the change gives up instead of holding a queue ([client settings](https://www.postgresql.org/docs/current/runtime-config-client.html)) |
| copy data in a large table | in batches of a few thousand rows, not in one `UPDATE` |

Linters can check migrations for such traps: [Squawk](https://squawkhq.com/) for SQL and [django-migration-linter](https://github.com/David-Wobrock/django-migration-linter) for Django. A detailed list of a large team's rules is in the [GitLab guide](https://docs.gitlab.com/development/migration_style_guide/); it is one company's experience, not a standard.

## Everyday rules

This is practice that has formed in teams, not requirements of the documentation.

- **One change per migration.** A small migration is easy to read and easy to stop halfway.
- **An applied migration is not rewritten.** On other machines it has already run in its old form; a fix goes as a new migration.
- **A schema change and a data move are kept apart.** The first is fast, the second may take long and has to be repeated.
- **Expand first, contract at the end.** A drop is always last and always with a check.
- **Test on a copy of real data.** On two rows everything is fast and everything succeeds.
- **CI checks that the classes and the migrations have not diverged:** `python manage.py makemigrations --check` in Django, `alembic check` in Alembic.

## When you do not need it

- The application can be stopped for a minute, and there is one version of the code. Then a one-line rename during the stop is perfectly fine.
- The project has no real data yet. Recreating the database from scratch is simpler than keeping compatibility.

## Check your understanding

<details markdown="1">
<summary>Why are the change and the record in <code>schema_migrations</code> made in one transaction?</summary>

Otherwise two bad states are possible after a failure: the change is applied and there is no mark (the next run fails trying to repeat it), or the mark exists and the change does not.

</details>

<details markdown="1">
<summary>Why the intermediate version v2 if you could deploy v3 right after the copy?</summary>

While v1 still runs, it writes only to the old column. Without v2 there is no moment when *all* the live code writes to the new column, so the copy never ends.

</details>

<details markdown="1">
<summary>Migration 003 has already been applied on the server, and then a mistake was noticed in it. Fix the file?</summary>

No: on the server it is marked as applied and will not run again, and on a new machine a different text will be executed. The databases will diverge. The fix is written as migration 004.

</details>

**Change one requirement.** Instead of a rename you have to split `name` into `first_name` and `last_name`. Which migrations and code versions are needed, and what do you do with the name "Olena" without a surname?

**What comes next.** All four chapters quietly assumed that the database is relational. Whether that is always the right choice is tested in the [next group of chapters](choose_database.md), the one about technologies.

<!-- links -->

## Related pages and links

- **In this book:** [Database design](schema_design.md) · [Classes and tables](classes_and_tables.md) · [Events and the outbox](domain_events.md) · [Architecture for AI agents: rules as tests](agent_codebase.md)
- **Other books:** [migrations in the Django book](https://nikoriak.dev/notes_chat_app/) · [Alembic in the FastAPI book](https://nikoriak.dev/news_hub/)
- **Documentation:** [Django migrations](https://docs.djangoproject.com/en/6.1/topics/migrations/) · [Alembic](https://alembic.sqlalchemy.org/en/latest/) · [ALTER TABLE (PostgreSQL)](https://www.postgresql.org/docs/current/sql-altertable.html) · [ALTER TABLE (SQLite)](https://www.sqlite.org/lang_altertable.html)
- **Primary sources:** [Evolutionary Database Design (Sadalage, Fowler)](https://martinfowler.com/articles/evodb.html) · [ParallelChange (Danilo Sato)](https://martinfowler.com/bliki/ParallelChange.html)
