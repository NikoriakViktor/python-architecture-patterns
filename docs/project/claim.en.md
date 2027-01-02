---
title: "I’ve already taken it. Two operators and one request in SQLite"
description: "Anna reproduces a race condition with two SQLite connections. Conditional updates, transactions and rollback in the Bread Basket Python project."
---

# I’ve already taken it

*Bread Basket · Continuing project · 2*

“[I’ve already taken it](intake.md),” Solomiia said.

Marta Petrivna opened her hand. A small blue corner of card B-02 lay in her palm.

“Good thing it’s paper. What if I’d been sitting in the next room?”

Anna took the corner and pressed it against the card with her thumbnail. C-03 was still on the table. They’d been replaying the morning’s calls all this time and nobody had even touched it.

“I’ll add a Claim button. As soon as you press it, it’ll turn grey on Marta Petrivna’s screen.”

“And until it does?”

## Two honest answers

Anna reopened the first version of the program. Closing the window had cost her all her entries. She pictured herself explaining in the morning what had happened to the promises made on the previous shift.

“All right. One file on this computer. Two windows. Just before saving, each of you will ask the database once more whether the card is free.”

**Try it with Anna.** Run the blocks in order on Python 3.12. We’ll use a temporary SQLite database for the rehearsal. For ongoing use, keep the file at a persistent path. The schema stores the fields from [episode one](intake.md) and the person who claimed the call. A null `owner` means the request is available.

```python
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
    ref TEXT PRIMARY KEY NOT NULL,
    minute INTEGER NOT NULL,
    kits INTEGER NOT NULL CHECK (kits > 0),
    urgent INTEGER NOT NULL,
    owner TEXT
);
CREATE TABLE IF NOT EXISTS claim_log (
    ref TEXT PRIMARY KEY NOT NULL REFERENCES requests(ref),
    operator TEXT NOT NULL
);
"""


def initialise(path):
    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA)



from pathlib import Path
from tempfile import TemporaryDirectory

folder = TemporaryDirectory()
path = Path(folder.name) / "desk.db"
initialise(path)
with closing(sqlite3.connect(path)) as db, db:
    db.executemany("INSERT INTO requests(ref, minute, kits, urgent) VALUES (?, ?, ?, ?)",
                   [("B-02", 15, 2, 1), ("C-03", 15, 7, 1)])
```

Solomiia suggested playing it in slow motion. Both read first. Then, one at a time, they write the decisions they’ve already made. `S` is Solomiia and `M` is Marta Petrivna. Each is allowed to call if the program says yes.

**Before you run it**, write down the two answers the program gives and the single letter Anna will see in the database that evening.

```python
def owner(db):
    return db.execute("SELECT owner FROM requests WHERE ref = 'B-02'").fetchone()[0]


with closing(sqlite3.connect(path)) as left, closing(sqlite3.connect(path)) as right:
    first = owner(left) is None
    second = owner(right) is None
    for db, allowed, name in [(left, first, "S"), (right, second, "M")]:
        if allowed:
            with db:
                db.execute("UPDATE requests SET owner = ? WHERE ref = 'B-02'", (name,))
            print(name, "OK")
    print("owner", owner(left))
```

```text
S OK
M OK
owner M
```

“It says I made the call,” Marta Petrivna said.

“We don’t even know that.” Anna looked at the two replies. “It tells us who wrote a letter last.”

She moved the check right up against the write. Solomiia put a fingertip between the two lines.

“Could I get in here?”

Anna almost said nobody could be that quick. Then she remembered the two windows. She hadn’t even needed a stopwatch to make it happen.

“I asked the database twice. Both times it told the truth. And I gave two people permission to do something only one should do. When am I supposed to ask if even the last moment is too soon?”

> Pause here. What must be true at the very moment of the write? Is it enough that it was true when you read it?

## The blue corner

Solomiia put a roll of stickers on the desk. A free card still had its blue corner. Whoever took the card peeled the corner off and stuck it beside their name.

“I’d ask you to give me the corner. Why would I ask you first whether it’s there?”

Anna underlined `WHERE ref = 'B-02'` in the write.

“I told the database to put my name beside B-02. I meant to say, put my name beside B-02 **if the space is still blank**. Then tell me how many rows changed.”

```sql
UPDATE requests
SET owner = ?
WHERE ref = ? AND owner IS NULL;
```

“One row means I have the corner. Zero means I don’t call. Someone might have beaten me to it. Or I might have the wrong reference.”

Anna had reproduced a **race condition**. A fact the decision depended on changed between the check and the action. The conditional update combines them into one **atomic operation**. The primary key `ref` limits the change to a single row. The order in which the database processes the writes determines who succeeds.

## What if the sticker falls off?

“How do I check tomorrow who took the cards?” Marta Petrivna opened the log.

Anna drew two boxes. The first already contained an S. She left the second blank and shut her notebook.

“The computer just went off. The card’s gone from the queue and it’s missing from the log. Either I save both entries or I put the corner back.”

That’s a **transaction**. With the connection settings here, Python opens it on `UPDATE`. Leaving `with db` normally commits both changes together. An exception escaping the block rolls them back. The separate `closing` context closes the connection. The function returns `True` only after a successful commit.

```python
def claim(path, ref, operator):
    if not isinstance(operator, str) or not operator.strip():
        raise ValueError("operator")
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        changed = db.execute(
            "UPDATE requests SET owner = ? WHERE ref = ? AND owner IS NULL",
            (operator, ref),
        ).rowcount
        if changed == 0:
            return False
        db.execute("INSERT INTO claim_log(ref, operator) VALUES (?, ?)", (ref, operator))
    return True
```

## Replay the experiment

First clear the result of the broken experiment **in the practice file only**. Solomiia goes first this time. Swap the two attempts and predict what will remain after reopening the file.

```python
with closing(sqlite3.connect(path)) as db, db:
    db.execute("UPDATE requests SET owner = NULL WHERE ref = 'B-02'")

print(claim(path, "B-02", "S"))
print(claim(path, "B-02", "M"))
with closing(sqlite3.connect(path)) as db:
    print(owner(db), db.execute("SELECT ref, operator FROM claim_log").fetchall())
```

```text
True
False
S [('B-02', 'S')]
```

**Now break the log.** The database will deliberately reject the entry for C-03. Predict whether the request will keep its owner. The trigger below is a test device that raises an error before insertion.

```python
with closing(sqlite3.connect(path)) as db:
    db.execute("""CREATE TRIGGER stop BEFORE INSERT ON claim_log
                  BEGIN SELECT RAISE(ABORT, 'log offline'); END""")
try:
    claim(path, "C-03", "M")
except sqlite3.IntegrityError as error:
    print(error)
with closing(sqlite3.connect(path)) as db:
    print(db.execute("SELECT owner FROM requests WHERE ref = 'C-03'").fetchone()[0])
    db.execute("DROP TRIGGER stop")
print(claim(path, "C-03", "M"))
folder.cleanup()
```

```text
log offline
None
True
```

“Now I know what to put on screen,” Anna said. “If nothing changed, I’ll refresh the queue. If the database didn’t answer, I don’t know who has the request. I’ll check the log first.”

**Limits.** The connection waits up to five seconds for a lock. A database error doesn’t mean someone claimed the request. The call starts after commit. If the program stops in between, someone must check whether contact was made. This version allows one claim per request. Reassignment is still an open question.

“What about our two selection rules?”

“Keep them. They tell us **what to try to claim**. The answer comes from `claim`.”

In the [project code](https://github.com/NikoriakViktor/python-architecture-patterns/tree/main/examples/bread_basket), `waiting` reads available requests for the familiar `next_call`. From the repository root run `python -m unittest discover -s examples/bread_basket -v`. In `test_simultaneous_stale_views` both threads wait for each other after reading. We check that exactly one succeeds and the log agrees, whoever wins.

## On the way home

Taras was waiting for Solomiia in the doorway. She handed him the book. She’d finally drawn the owl.

“Found a mistake,” he said. “The owl has three feet.”

“That’s my hand. I’m holding on to your sleeve.”

Taras offered her his arm.

By the time Maksym came out of the office, Anna had walked past the shop window twice. He held both red mittens in one hand. He offered her the other.

“What if I’ve changed my mind?”

“Then my right hand is going to be terribly cold.”

She took his hand.

In the morning Anna found a note from the warehouse on her desk. “Eight kits in stock. B-02 wants two. C-03 wants seven. How many can we promise each?”

Anna wrote “nine” and reached for the eraser. She stopped.

“They did ask for nine. Why am I rubbing that out?”

**Next.** Where should we record the quantity promised if the original request has to stay in the log? Who at the charity decides whether a partial delivery is acceptable?

[Episode 3. Nine out of eight](stock.md)
