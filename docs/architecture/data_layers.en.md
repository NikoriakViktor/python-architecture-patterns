---
title: "Data Lake in Python: Bronze, Silver and Gold Layers"
description: "A data lake in Python: why it needs bronze, silver and gold layers, where the source of truth is, how workers rebuild the data and why it is safe."
---

# Data Lake in Python: Bronze, Silver and Gold Layers

Solomiia asked why the foundation kept its source files after cleaning them. Anna found her own mistake in an old notebook. Here’s what happened at Smachno. Every evening the till sends a sales file. Anna writes a script: remove the empty and strange rows, save a clean file. A month later Iryna asks: "And where are the refunds?" The refunds were negative amounts, and the script threw them away as "strange". "I'll fix the rule and recalculate," says Anna. "From what?" asks Maksym. The script overwrote the till's file every day.

Anna opened the directory. All it contained was yesterday’s output.

“The rule is right now. How can I prove there were no negatives if the script destroyed the evidence along with the errors?”

> What would you photograph before correcting a paper invoice?

“The original. I’ll keep each arrival separately, rebuild the clean rows and totals for one day, then reconcile refunds with the source.”

**In short.** Data in a lake is kept in **layers**: raw (as it came, never changed), clean (checked and uniform) and ready (the answer to a question). Every fact has one **source of truth**. Everything else is a copy that can be deleted and built again. Workers rebuild the data, and it is the layers that make a repeated run safe.

This continues the chapter ["Data for reports"](analytics_data.md): that one was about *what* to store data in, this one is about *how* to arrange it. The examples run on the standard library and continue one another: run them from top to bottom.

## The naive attempt: clean in place

```python
import json
import pathlib
import tempfile

lake = pathlib.Path(tempfile.mkdtemp())
FROM_TILL = """\
{"ref": "A-17", "dish": "latte", "amount": "155"}
{"ref": "B-04", "dish": "cocoa", "amount": "150"}
{"ref": "C-01", "dish": "cocoa", "amount": "-150"}
{"ref": "D-09", "dish": "croissant", "amount": "80 UAH"}
"""


def load(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def save(path, rows):                           # always overwrites the whole file
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    path.write_text(text, encoding="utf-8")


sales = lake / "sales.jsonl"
sales.write_text(FROM_TILL, encoding="utf-8")
save(sales, [row for row in load(sales) if row["amount"].isdigit()])       # "cleaned"

print("left:", [row["ref"] for row in load(sales)])
print("refunds:", [row["ref"] for row in load(sales) if row["amount"].startswith("-")])
```

```text
left: ['A-17', 'B-04']
refunds: []
```

Two rows are gone: the refund C-01 and the sale D-09, where someone had added "UAH". It was not the data that was wrong but the rule. The rule is easy to fix, but the data no longer exists.

> 🤔 **Predict first:** the cleaning rules will always keep changing. What has to stay unchanged so that every change of a rule can be applied to the past?

## Layer 1. Raw data: as it came

We store the till's file word for word, with all its mistakes. Every delivery is a new file. The mode `"x"` will not let an existing one be overwritten.

```python
def receive(day, number, text):
    path = lake / "raw" / f"day={day}" / f"{number:03}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8") as file:         # "x": create only
        file.write(text)


receive("2026-12-01", 1, FROM_TILL)
receive("2026-12-01", 2, '{"ref": "B-04", "dish": "cocoa", "amount": "160"}\n')     # the till corrected the amount
try:
    receive("2026-12-01", 1, "")
except FileExistsError:
    print("a raw file cannot be overwritten")
print([path.name for path in sorted((lake / "raw/day=2026-12-01").iterdir())])
```

```text
a raw file cannot be overwritten
['001.jsonl', '002.jsonl']
```

The till's correction did not wipe out the first file but was placed next to it. You can see both what was there and what it became.

## Layer 2. Clean data: checked, one row per fact

The rules live here: which amounts are allowed, what to do with duplicates. A row that fails the check does not disappear silently but goes to a separate file with the reason.

```python
def build_clean(day):
    good, rejected = {}, []
    for path in sorted((lake / "raw" / f"day={day}").iterdir()):
        for row in load(path):
            try:
                good[row["ref"]] = row | {"amount": int(row["amount"])}     # the later row wins
            except ValueError:
                rejected.append(row | {"file": path.name, "reason": "the amount is not a whole number"})
    save(lake / "clean" / f"{day}.jsonl", good.values())
    save(lake / "rejected" / f"{day}.jsonl", rejected)


build_clean("2026-12-01")
for row in load(lake / "clean/2026-12-01.jsonl"):
    print(row["ref"], row["amount"])
print("rejected:", load(lake / "rejected/2026-12-01.jsonl"))
```

```text
A-17 155
B-04 160
C-01 -150
rejected: [{'ref': 'D-09', 'dish': 'croissant', 'amount': '80 UAH', 'file': '001.jsonl', 'reason': 'the amount is not a whole number'}]
```

The refund is in place, the amount of B-04 is corrected, and someone will learn about D-09 today, not a month later.

## Layer 3. Ready data: the answer to a question

```python
def build_mart(day):
    rows = load(lake / "clean" / f"{day}.jsonl")
    save(lake / "mart" / f"{day}.jsonl", [{"day": day, "revenue": sum(row["amount"] for row in rows)}])


def revenue(day):
    return load(lake / "mart" / f"{day}.jsonl")[0]["revenue"]


build_mart("2026-12-01")
print("revenue:", revenue("2026-12-01"))
```

```text
revenue: 165
```

Iryna's report reads only this layer. It is small, fast and does not know that the till once wrote "UAH".

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Till["till"] --> Raw["raw<br>never changed"]
    Raw -->|"worker: check"| Clean["clean<br>a row per fact"]
    Raw -->|"failed the check"| Rejected["rejected<br>with a reason"]
    Clean -->|"worker: count"| Mart["ready<br>the answer"]
    Mart --> Report["report"]

    class Till step
    class Raw warning
    class Clean decision
    class Mart,Report success
    class Rejected error
```

On cloud platforms these layers are often called **bronze, silver, gold**, and the technique itself is called the medallion architecture. The [Databricks documentation](https://docs.databricks.com/aws/en/lakehouse/medallion) describes the bronze layer like this: "Serves as the single source of truth, preserving the data's fidelity". It also says that this is a recommendation, not a requirement. The names do not matter; what matters is that nobody "improves" the raw data. In [GeoHydroAI](https://geohydroai.org/), the platform of this book's author, hydrological data is laid out the same way: the originals, the combined tables and a published snapshot that the service reads.

## The source of truth: who has the right to say how much

The accountant sees 165 in the report and knows that the cocoa B-04 was also refunded in cash. The quickest way is to correct the number in the ready file.

> 🤔 **Predict first:** what will happen to this edit at night, when the worker recalculates the day?

```python
save(lake / "mart/2026-12-01.jsonl", [{"day": "2026-12-01", "revenue": 5}])
print("after the manual edit:", revenue("2026-12-01"))

build_clean("2026-12-01")
build_mart("2026-12-01")
print("after the nightly run:", revenue("2026-12-01"))

receive("2026-12-01", 3, '{"ref": "B-04-return", "dish": "cocoa", "amount": "-160"}\n')
build_clean("2026-12-01")
build_mart("2026-12-01")
print("the fact added to the raw data:", revenue("2026-12-01"))
```

```text
after the manual edit: 5
after the nightly run: 165
the fact added to the raw data: 5
```

The edit in the ready layer lived until the night. The same fact, added at the start of the chain, stayed for good, and now you can see where the 5 came from.

The rule: **every fact has one owner, and it is changed only there**. All the other places hold copies.

| Fact | Owner | Copies |
|---|---|---|
| the order is paid | the till's working database | the lake, the report, the message |
| what exactly the till sent on 1 December | the raw layer of the lake | the clean and ready layers |
| the rule "refunds count" | the code in the repository | — |
| revenue for a day | nobody: it is calculated | the ready layer, the cache, the dashboard |

So the answer to "where is the truth?" depends on the question. Whether an order is paid right now is for the working database to say. The lake lags behind and does not answer this. But for reports the truth in the lake is the raw layer, because everything else is derived from it.

It is easy to check whether a layer really is a copy: delete it and build it again.

```python
import shutil

before = revenue("2026-12-01")
shutil.rmtree(lake / "clean")
shutil.rmtree(lake / "mart")
build_clean("2026-12-01")
build_mart("2026-12-01")
print("the same number:", revenue("2026-12-01") == before)
```

```text
the same number: True
```

If something disappears after this experiment, the layer was holding facts of its own, and they have to be moved to their owner.

When there are many files, a **catalogue** is kept next to them: where a file came from, when it was received and its checksum. Then you can see that nobody has changed a raw file, and every number in the report can be traced back to the original.

## Who moves the data: workers

`build_clean` and `build_mart` should not run inside a web request. A worker runs them: at night on a schedule, or when a file has arrived. One task is one layer and one day.

```py
from celery import Celery, chain

app = Celery("lake", broker="redis://redis:6379/0")


@app.task
def clean_day(day):
    build_clean(day)


@app.task
def mart_day(day):
    build_mart(day)


def refresh(day):
    chain(clean_day.si(day), mart_day.si(day)).delay()      # the ready layer only after the clean one
```

Why cut it exactly this way?

- **It is safe to repeat.** Every task overwrites its own files as a whole. The worker crashed in the middle, the task was run a second time, and the result is the same. Why repeats cannot be avoided is shown in the chapter [on worker failures](worker_failures.md).
- **You can recalculate a part.** The rule changed for one day, so one day is rebuilt.
- **You can count in parallel.** The days are independent, so thirty days can be handed out to several workers.

One danger remains: two workers build *the same* day at once, and a reader sees a half-written file. For the reader, writing to a temporary file and `os.replace` will help, as in the chapter ["Data for reports"](analytics_data.md). When there really are several writers, this is already a job for a table format.

## What changes in the cloud

The folder `lake` becomes object storage, for example S3 or Google Cloud Storage. The layers stay as prefixes in the address: `raw/day=2026-12-01/001.jsonl`. Workers take the files from there, so they do not need a shared disk and more of them can be added.

- Overwriting the raw layer is forbidden by permissions, not by agreement: a worker may read `raw/` and write only to `clean/`, `rejected/` and `mart/`.
- Raw files are kept the longest: the clean and ready layers can be restored, and the raw ones cannot.
- Personal data in the raw layer stays for a long time too. It is better not to put a customer's phone there at all, or to decide in advance how to delete it from every layer.

## When layers are unnecessary

If a report takes data from one working database and cleans nothing, a [read table](cqrs_and_events.md) is enough. Three layers are justified when data comes from outside, the rules change, or several reports read the same clean set. The minimum that is always worth having is a raw file that nobody overwrites.

## Check your understanding

<details markdown="1">
<summary>Why are rejected rows stored and not simply skipped?</summary>

A skipped row is a wrong report that nobody knows about. The file of rejected rows shows how much data did not get through and why. When the rule is fixed, they will be built from the raw layer.

</details>

<details markdown="1">
<summary>The dashboard counts revenue itself from the clean layer, and the report takes the ready one. The numbers differ. Who is right?</summary>

Perhaps nobody: the dashboard has a rule of its own, for example without refunds. There should be one rule, and it should live in the code that builds the ready layer, while the dashboard reads what is already calculated.

</details>

<details markdown="1">
<summary>Can the raw layer be considered a backup of the working database?</summary>

No. It holds only what the till sent for the reports, and with a delay. You cannot restore a working database from it, so backups of the database are made separately.

</details>

**Change one requirement.** Olena asks to delete all the data about her. In which layers should you look for it, and what will happen after the next rebuild if the raw layer is forgotten?

**What comes next.** The application, the workers and the data are laid out. Now let us decide [where to run it all](where_to_run.md).

<!-- links -->

## Related pages and links

- **In this book:** [Data for reports: Parquet, DuckDB](analytics_data.md) · [Events and the outbox](domain_events.md) · [Normalization: one fact, one place](schema_design.md) · [A monolith and workers](monolith_workers.md)
- **Other books:** [Data Science and visualization](https://nikoriak.dev/data-science-visualization/)
- **Documentation:** [Medallion architecture (Databricks)](https://docs.databricks.com/aws/en/lakehouse/medallion) · [the same scheme in Azure](https://learn.microsoft.com/en-us/azure/databricks/lakehouse/medallion) · [chains of tasks in Celery](https://docs.celeryq.dev/en/stable/userguide/canvas.html)
- **Read more:** [DataLake (Fowler)](https://martinfowler.com/bliki/DataLake.html)
