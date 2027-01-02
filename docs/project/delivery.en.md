---
title: "Who signed for the four kits? Idempotency in Python and SQLite"
description: "Anna separates dispatch from receipt. Handle a repeated confirmation in SQLite without losing a second trip for the same request."
---

# Who signed for the four kits?

*Bread Basket · Continuing project · 4*

“Free?” Anna read the [warehouse card](stock.md) again. “Would you give those two to somebody else?”

“I’ve already told the community we’d bring the rest tomorrow.”

“Then slide them over to the edge of the table. I keep forgetting they’re here.”

There were eight paper cups on the table. Two marked B-02. Solomiia had written C-03 on the rest. Four travelled to the next table in a shoebox.

**Count before you run the code.** How many kits are still in the warehouse? How many of those are waiting for the second van for C-03? How many can you promise a new community?

```python
on_hand = 8
held = {"B-02": 2, "C-03": 6}
on_hand -= 4
held["C-03"] -= 4
print(on_hand, held["C-03"], on_hand - sum(held.values()))
```

```text
4 2 0
```

“Four in the warehouse, four delivered,” Anna dictated.

Marta Petrivna lifted the box off the next table and settled it on her lap.

“I’ve got a flat tyre. Where are those four in your report?”

Anna crossed out “delivered” and wrote “in transit”.

## Two messages

In the rehearsal the driver would bring back a signed delivery note. An authorised representative of the community signed for the kits. The driver sent a photo. When he heard nothing back from the charity, he sent it again.

“I’ll add four to the total received,” Anna said. “Oh. That makes eight. All right, ignore the second message if the request and quantity match.”

“What if we took two at a time?” Solomiia arranged the four cups in pairs.

```python
messages = [("C-03", 2), ("C-03", 2)]
print(sum(qty for ref, qty in messages))
print(sum(qty for ref, qty in set(messages)))
```

```text
4
2
```

“One envelope holds two copies from a single trip. The other has two trips of two kits each. Which envelope did you just count?”

Anna read both lines again. Tried swapping them. Deleted the condition. Wrote it again.

“I can get either answer. I can’t tell which one to use. Give me a minute.”

Solomiia went to wash the mugs. When she came back, the cursor was still blinking after `if`.

“Can I see what was in the envelopes before we copied it all out?”

Marta Petrivna slid the originals across the table. One sheet had a folded corner. Anna smoothed it down with her thumbnail.

“There. This one has delivery note 41 twice. Over here it’s 41 and 42. I threw away the one thing that told them apart.”

“Should we number each photo?”

“Then I’m back to two photos. Give the box a number while it’s still here. Let the number travel with it.”

## What a signature changes

Anna went back to the original card. Ticket T1 for four kits, then T2 for two the following day. Both belonged to C-03. The quantity was already on the ticket. All she needed from the message was the ticket number and the verified recipient’s ID.

“I won’t add four at all. I’ll mark which ticket has a signature. For the report I’ll sum the quantities on the signed tickets.”

This property is called **idempotency**. Repeating the same operation leaves the records in the same state as the first successful attempt. The reply can be different.

For this short exercise both loads have left the warehouse. The in-memory database lasts until the connection closes. Assume the signature has been verified and the recipient accepted the entire load. **Predict the three totals** for T1, T1, T2.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("""CREATE TABLE shipments(
    ticket TEXT PRIMARY KEY NOT NULL,
    ref TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    received_by TEXT
)""")
with db:
    db.executemany("INSERT INTO shipments VALUES (?, ?, ?, NULL)",
                   [("T1", "C-03", 4), ("T2", "C-03", 2)])


def confirm(ticket, recipient):
    with db:
        changed = db.execute(
            "UPDATE shipments SET received_by = ? WHERE ticket = ? AND received_by IS NULL",
            (recipient, ticket),
        ).rowcount
        if changed:
            return "recorded"
        row = db.execute("SELECT received_by FROM shipments WHERE ticket = ?",
                         (ticket,)).fetchone()
        if row is None:
            return "unknown"
        return "repeat" if row[0] == recipient else "conflict"


def received(ref):
    return db.execute(
        "SELECT coalesce(sum(quantity), 0) FROM shipments "
        "WHERE ref = ? AND received_by IS NOT NULL", (ref,)
    ).fetchone()[0]


for ticket in ["T1", "T1", "T2"]:
    print(confirm(ticket, "R"), received("C-03"))
print(confirm("T1", "S"), confirm("T9", "R"))
db.close()
```

```text
recorded 4
repeat 4
recorded 6
conflict unknown
```

The conditional `UPDATE` from [episode two](claim.md) keeps the first signature intact. When zero rows change, Anna checks why. An unknown ticket needs tracing. A different signature needs checking against the original. A repeat can safely be acknowledged.

In the [full example](https://github.com/NikoriakViktor/python-architecture-patterns/blob/main/examples/bread_basket/delivery.py), run `open_stock` on the previous episode’s database to add the shipments table. At loading time `dispatch` reduces stock and the reservation by the same amount and records the ticket in one transaction. Reuse the same number on a retry. The `receive` function opens a separate connection to the same file. Verifying the recipient’s authority is outside this example. For now each request gets one approved allocation, which can travel in several loads.

Run `python -m unittest discover -s examples/bread_basket -v` from the book root. Find `test_competing_trips`. Why do two different tickets for four kits each still need protection when six are reserved?

## Your shift

The driver brought four. Beside the signature in the photo someone has written “Accepted three.” Would you call `receive`? Where is the fourth kit?

<details markdown="1">
<summary>Compare your answer with Anna’s note</summary>

Confirming the whole load would overstate the total by one. I’ll leave the ticket unconfirmed and flag the discrepancy for the coordinator. Nothing goes back into stock until the warehouse takes it back. Our program can’t even report the three accepted kits separately yet. We’ll need to record the actual quantity received.

</details>

## In the margins

Solomiia opened the book between two mugs. Taras had drawn a branch under the owl. It stretched across the facing page, right under the first line.

“How am I supposed to read this now?”

“Out loud, if you don’t mind.”

She started at the beginning of the chapter. Taras had heard it yesterday. This time she knew why he didn’t interrupt.

Anna took the receipt out of her red mitten and wrote the name of the cinema below “Me too”. A minute later Maksym replied.

*Could we just go for a walk on Thursday? I don’t know how far I’ll manage yet.*

*Sure. I know where the benches are.*

She put her phone down. Then picked it up again.

*And I’d like you to hold my hand again.*

While she waited, Marta Petrivna handed her the last cup. On the bottom, in blue ink, was C-03.

“It came back. The box is wet.”

**Next.** Can we promise this kit to another community straight away?

[Episode 5. The wet box](returns.md)
