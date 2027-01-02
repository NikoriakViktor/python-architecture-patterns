---
title: "DuckDB and Parquet in Python: Where to Keep Data for Reports"
description: "Where to keep data for analytics: events instead of current state, files by day, Parquet and DuckDB, a table format, a data lake and the cloud. Python examples."
---

# DuckDB and Parquet in Python: Where to Keep Data for Reports

Anna shows Solomiia why Bread Basket needs a separate copy of the data for reporting. She recreates a Smachno incident on a test server. Iryna asks for a report: revenue by week and how many paid orders were cancelled. Anna writes a query to the working database. While it is counting, the till cannot take an order. And the database has no answer to the second question at all: the row says "cancelled", and nobody knows whether it was "paid" before that. "We need a data lake in the cloud," says Anna. "Maybe we do," answers Maksym. "And what will you put there if you have no history?"

Anna copied both rows onto a clean sheet.

“A copy will free the till. But the copy also says only ‘cancelled’. How can yesterday’s payment appear in it?”

> Compare an order cancelled before payment with one cancelled afterwards. What trace distinguishes them?

“The copy solves load. For the other question we need payment and cancellation events. Copying can’t recover history we never recorded.”

**In short.** An application asks "what is the state now", a report asks "what happened". A report needs **events** that are only appended, and a **copy** apart from the working database. The copy grows in steps: files by day, then the columnar format Parquet and DuckDB on one machine, then a table format over the files, and only then a cloud platform. Every step has a reason you can name.

The examples on this page continue one another: run them from top to bottom. The main ones run on the standard library; two blocks with DuckDB need `pip install duckdb`.

## The naive attempt: a report straight from the working database

```python
import pathlib
import sqlite3
import tempfile

home = pathlib.Path(tempfile.mkdtemp())
till = sqlite3.connect(home / "cafe.db", timeout=0)     # the till
till.executescript("""
    CREATE TABLE orders (ref TEXT PRIMARY KEY, total INTEGER NOT NULL, status TEXT NOT NULL) STRICT;
    INSERT INTO orders VALUES ('A-17', 155, 'cancelled'), ('B-04', 150, 'paid'), ('C-01', 225, 'cancelled');
""")

report = sqlite3.connect(home / "cafe.db")              # the report: another connection
rows = report.execute("SELECT status, total FROM orders")
print(next(rows))                                       # the report has read the first row and goes on counting

try:
    with till:
        till.execute("INSERT INTO orders VALUES ('D-09', 80, 'paid')")
except sqlite3.OperationalError as error:
    print("the till:", error)

rows.close()                                            # the report is over
print(report.execute("SELECT count(*) FROM orders WHERE status = 'cancelled'").fetchone(), "cancelled; how many of them were paid?")
```

```text
('cancelled', 155)
the till: database is locked
(2,) cancelled; how many of them were paid?
```

Two different failures.

- **The report disturbs the work.** In its ordinary mode SQLite does not allow writing while someone reads: "no other thread or process is allowed to write to the database file while one or more SHARED locks are active" ([documentation](https://www.sqlite.org/lockingv3.html)). The [WAL](https://www.sqlite.org/wal.html) mode and PostgreSQL lift this restriction, but the report and the till still share the processor, the memory and the disk.
- **There is no history.** A faster database does not help here: an `UPDATE` erased the previous status.

> 🤔 **Predict first:** what should have been recorded from the first day to answer the second question today? Does the application already have something like it?

## Step 1. Events instead of state

It does: the [outbox](domain_events.md) table. Every event in it is recorded once and forever, in the same transaction as the change.

```python
till.executescript("""
    CREATE TABLE outbox (id INTEGER PRIMARY KEY, day TEXT NOT NULL, ref TEXT NOT NULL,
                         type TEXT NOT NULL, amount INTEGER NOT NULL) STRICT;
    INSERT INTO outbox (day, ref, type, amount) VALUES
        ('2026-12-01', 'A-17', 'paid', 155), ('2026-12-01', 'B-04', 'paid', 150),
        ('2026-12-01', 'A-17', 'cancelled', 155),
        ('2026-12-02', 'C-01', 'placed', 225), ('2026-12-02', 'C-01', 'cancelled', 225),
        ('2026-12-02', 'D-09', 'paid', 80);
""")
print(till.execute("""
    SELECT ref FROM outbox WHERE type = 'cancelled'
    AND ref IN (SELECT ref FROM outbox WHERE type = 'paid')
""").fetchall())
```

```text
[('A-17',)]
```

There is an answer: two orders were cancelled, and one of them was paid. History cannot be written in retrospect, so events are worth recording before the first report appears. A field missing from an event will not appear by itself either: put in what will be asked about (the amount, the dish, the café) and leave out what is not needed (the phone, the address).

## Step 2. A copy in files, one per day

Now let us take the report out of the working database: once a day the events are exported to a file. The first idea is to append new rows to the end.

> 🤔 **Predict first:** the nightly job crashed in the middle and was started again. What revenue will the report show?

```python
import csv


def paid_of(day):
    return till.execute("SELECT ref, amount FROM outbox WHERE type = 'paid' AND day = ?", (day,)).fetchall()


def append_export(day):                         # append to one file
    with open(home / "all.csv", "a", newline="") as file:
        csv.writer(file).writerows(paid_of(day))


def daily_export(day):                          # overwrite the file of its own day
    folder = home / "paid" / f"day={day}"
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "part.csv", "w", newline="") as file:
        csv.writer(file).writerows(paid_of(day))


def revenue(files):
    total = 0
    for path in files:
        with open(path, newline="") as file:
            total += sum(int(amount) for ref, amount in csv.reader(file))
    return total


for export in (append_export, daily_export):
    for day in ("2026-12-01", "2026-12-02", "2026-12-02"):      # the last day is run twice
        export(day)

print("appended:", revenue([home / "all.csv"]))
print("a file per day:", revenue(sorted((home / "paid").glob("*/part.csv"))))
```

```text
appended: 465
a file per day: 385
```

The right answer is 385: 155, 150 and 80. Appending counted the last day twice. A file that belongs to one day can be overwritten any number of times with the same result. This is the same **idempotency** as in the handler of [events](domain_events.md), and the split into folders by day is called **partitioning**. If an event came late, only its day is run again.

## Step 3. Rows or columns

A report for a year reads millions of rows but usually two or three columns. CSV stores a row whole, so everything has to be read.

> 🤔 **Predict first:** a row holds a number, a dish, a comment and a price. Only the sum of prices is needed. What share of the bytes has to be read if every column lies separately?

```python
rows = [(f"N-{n}", "croissant", "call at the door", str(75 + n % 3)) for n in range(10_000)]

with open(home / "rows.csv", "w", newline="", encoding="utf-8") as file:
    csv.writer(file).writerows(rows)
for name, column in zip(("ref", "dish", "comment", "price"), zip(*rows)):      # a file per column
    (home / f"{name}.col").write_text("\n".join(column), encoding="utf-8")

by_rows = (home / "rows.csv").stat().st_size
by_columns = (home / "price.col").stat().st_size
print(sum(int(price) for price in (home / "price.col").read_text().split()))
print(f"by rows: {by_rows} bytes, by column: {by_columns} bytes, times less: {by_rows // by_columns}")
```

```text
759999
by rows: 378890 bytes, by column: 29999 bytes, times less: 12
```

This is the idea of [Apache Parquet](https://parquet.apache.org/docs/overview/): "an open source, column-oriented data file format designed for efficient data storage and retrieval". In it the columns lie separately, compressed, with types and summaries for every chunk. You do not have to write such a file yourself.

### DuckDB: SQL straight to files

DuckDB is a database for analytics that, like SQLite, lives inside the Python process: there is no server. The output comes from a run on DuckDB 2.0.1.

```py
import csv
import pathlib
import random
import re
import tempfile

import duckdb

random.seed(7)
lake = pathlib.Path(tempfile.mkdtemp())
with open(lake / "sold.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["order_ref", "day", "dish", "quantity", "unit_price", "comment"])
    for n in range(300_000):
        writer.writerow([f"N-{n}", f"2026-12-{n % 20 + 1:02}", random.choice(["latte", "croissant", "cocoa"]),
                         random.randint(1, 3), 75, f"call the door phone {random.randint(1, 9999)}"])

db = duckdb.connect()
db.execute(f"COPY (FROM '{lake}/sold.csv') TO '{lake}/sold' (FORMAT parquet, PARTITION_BY (day))")

csv_size = (lake / "sold.csv").stat().st_size
parquet_size = sum(path.stat().st_size for path in lake.glob("sold/*/*.parquet"))
print(f"CSV {csv_size / 1e6:.0f} MB, Parquet {parquet_size / 1e6:.0f} MB")

REPORT = f"""SELECT dish, sum(quantity * unit_price) FROM '{lake}/sold/*/*.parquet'
             WHERE day = '2026-12-05' GROUP BY dish ORDER BY dish"""
print(db.execute(REPORT).fetchall())

plan = db.execute("EXPLAIN ANALYZE " + REPORT).fetchall()[0][1]
print(re.search(r"Scanning Files: \d+/\d+", plan)[0])
```

```text
CSV 17 MB, Parquet 3 MB
[('cocoa', 753600), ('croissant', 742350), ('latte', 748575)]
Scanning Files: 1/20
```

The files are almost six times smaller, and for a one-day report one file out of twenty was opened: DuckDB understood the folder names `day=…` ([documentation](https://duckdb.org/docs/current/data/partitioning/hive_partitioning.html)). Three hundred thousand rows, no server, and the till noticed nothing.

Most small companies can stop here. It is worth going further when the next failure appears.

## Step 4. A folder of files is not yet a table

The prices for two days were recalculated, and two files have to be replaced. Between the first and the second replacement someone opened the report.

```python
import json
import os

table = home / "table"
table.mkdir()


def write(name, amount):
    (table / name).write_text(str(amount))


write("day1.csv", 100)
write("day2.csv", 100)
write("day1.csv", 200)                          # the first file is already new
print("a report in the middle:", sum(int(path.read_text()) for path in table.glob("*.csv")))
write("day2.csv", 200)                          # the second is replaced too late
```

```text
a report in the middle: 300
```

It was 200, it will be 400, and the report showed 300: a number that never existed. A database has a transaction against this, and a folder of files has none.

> 🤔 **Predict first:** two files cannot be replaced in one action, but one can. How can you use that?

```python
def commit(version, files):
    """Write new data to new files, then move the pointer in one action."""
    for name, amount in files.items():
        write(name, amount)
    (table / f"v{version}.json").write_text(json.dumps(sorted(files)))
    (table / "tmp").write_text(f"v{version}.json")
    os.replace(table / "tmp", table / "current")        # the only moment when the table changes


def read(snapshot=None):
    snapshot = snapshot or (table / "current").read_text()
    return sum(int((table / name).read_text()) for name in json.loads((table / snapshot).read_text()))


commit(1, {"day1-a.csv": 100, "day2-a.csv": 100})
write("day1-b.csv", 200)                                # the new version is being written…
print("a report in the middle:", read())
commit(2, {"day1-b.csv": 200, "day2-b.csv": 200})
print("after:", read(), "| the old version:", read("v1.json"))
```

```text
a report in the middle: 200
after: 400 | the old version: 200
```

This is already a simplified **table format**: a list of the files that make up the table, plus a pointer that is moved in one action. [Apache Iceberg](https://iceberg.apache.org/spec/) works this way: "All changes to table state create a new metadata file and replace the old metadata with an atomic swap". And the old version stayed for free: this is called time travel.

Real formats can do more: two writers at once, changes of columns, deletion of rows. The best known are Iceberg and [Delta Lake](https://delta.io/). [DuckLake](https://ducklake.select/) keeps the list of files in an ordinary SQL database, so SQLite is enough to try it.

```py
import pathlib
import tempfile

import duckdb

home = pathlib.Path(tempfile.mkdtemp())
db = duckdb.connect()
db.execute("INSTALL ducklake; LOAD ducklake; INSTALL sqlite; LOAD sqlite")
db.execute(f"ATTACH 'ducklake:sqlite:{home}/catalog.db' AS lake (DATA_PATH '{home}/files/')")

db.execute("CREATE TABLE lake.sold (dish VARCHAR, revenue INTEGER)")
db.execute("INSERT INTO lake.sold VALUES ('latte', 450), ('croissant', 80)")
before = db.execute("SELECT max(snapshot_id) FROM lake.snapshots()").fetchall()[0][0]
db.execute("UPDATE lake.sold SET revenue = 375 WHERE dish = 'latte'")

print("now: ", db.execute("SELECT sum(revenue) FROM lake.sold").fetchall())
print("then:", db.execute(f"SELECT sum(revenue) FROM lake.sold AT (VERSION => {before})").fetchall())
```

```text
now:  [(455,)]
then: [(530,)]
```

!!! warning "Old versions remember everything"
    What you changed or deleted stays in the old snapshots until they are cleaned up. So it is better not to put personal data in the lake at all: a customer number is enough instead of Olena's phone.

## Lake, warehouse, lakehouse: what the words mean

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    App[("working database")] -->|"events from the outbox"| Raw["raw files by day"]
    Raw -->|"clean, check"| Table["Parquet tables"]
    Table --> Mart["ready totals"]
    Mart --> Report["Iryna's report"]

    class App step
    class Raw warning
    class Table decision
    class Mart,Report success
```

| Word | What it is | Weak spot |
|---|---|---|
| **Data warehouse** | a separate database for analytics with checked tables | data has to be prepared before loading |
| **Data lake** | files in cheap storage; by Fowler, it "stores raw data, in whatever form the data source provides" ([DataLake](https://martinfowler.com/bliki/DataLake.html)) | without care it turns into a "data swamp" |
| **Lakehouse** | a lake with a table format and transactions over the files | more parts to understand |

The lakehouse architecture is described in a [2021 paper](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf); some of its authors are from Databricks, that is, from a side that sells such a platform. About the lake the authors write that it "punted the problem of data quality and governance downstream": the quality of the data was put off. This is the main thing to remember: a folder of files does not become useful by itself, someone has to know what is in it and whether it is true.

## How many steps do you need

| Step | Enough when | Time to go further when |
|---|---|---|
| 1. a query or a [read table](cqrs_and_events.md) in the working database | the report is fast and disturbs nobody | reports slow the application down |
| 2. Parquet by day and DuckDB | one job writes, one machine counts | several jobs write, data is corrected in retrospect |
| 3. a table format in cloud file storage | several teams read the same tables | rights by role are needed, many queries at once |
| 4. a managed analytics platform | there is someone to run it and a budget | — |

This is a rule of thumb, not a measurement. Jordan Tigani, a founder of MotherDuck, argues in [Big Data is Dead](https://motherduck.com/blog/big-data-is-dead/) that one machine is enough for most companies; remember that his company sells exactly this approach.

### What the cloud changes

- **The place for files.** The same Parquet files lie not in a folder but in object storage. The reading code hardly changes.
- **The bill.** Some services, for example [Amazon Athena](https://aws.amazon.com/athena/pricing/), charge for the volume of data read. Then the split by day and the columns reduce not only the time but also the bill.
- **The way out.** An open file format lets you change the engine without rewriting the data. Before choosing, ask how much it costs to take the data back.

## Check your understanding

<details markdown="1">
<summary>Why does the daily job overwrite the file of the day instead of appending rows?</summary>

One day the job will crash and be run again. Overwriting gives the same result for any number of runs, and appending doubles the revenue.

</details>

<details markdown="1">
<summary>The report reads yesterday's copy. Iryna sees that today's orders are missing. Is it a bug?</summary>

No, it is the price of a copy: it lags behind. For weekly revenue that is fine, for the kitchen screen it is not. The acceptable lag is worth naming before the copy is built, and the report should show the time of the update.

</details>

<details markdown="1">
<summary>Why export events from the outbox if you can copy the whole table <code>orders</code>?</summary>

A copy of `orders` has no history, and the report becomes tied to the internal schema: a renamed column breaks it. An event is a deliberate contract: its fields were chosen for others.

</details>

**Change one requirement.** An order was placed on 1 December at 23:58, and the event about it arrived on 2 December. Which day's file should it go into, and which job has to be run again?

**What comes next.** Where the data lives is decided; how to arrange it in layers, and which layer is the source of truth, is shown in ["Data Lake in Python: Bronze, Silver and Gold Layers"](data_layers.md). Now to what stands between the data and a person: first the [framework](choose_framework.md), then the [frontend](choose_frontend.md).

<!-- links -->

## Related pages and links

- **In this book:** [Which database to choose](choose_database.md) · [Events and the outbox](domain_events.md) · [CQRS: a read table](cqrs_and_events.md) · [Migrations](schema_evolution.md)
- **Other books:** [Data Science and visualization: DuckDB, Parquet, dashboards](https://nikoriak.dev/data-science-visualization/)
- **Documentation:** [DuckDB in Python](https://duckdb.org/docs/current/clients/python/overview.html) · [Parquet](https://parquet.apache.org/docs/) · [Iceberg](https://iceberg.apache.org/) · [Delta Lake](https://delta.io/) · [DuckLake](https://ducklake.select/docs/stable/) · [the outbox router in Debezium](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html)
- **Read more:** [DataLake (Fowler)](https://martinfowler.com/bliki/DataLake.html) · [Lakehouse (Armbrust et al., CIDR 2021)](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf)
