---
title: "Who changed it? Audit logs, domain events and Event Sourcing in Python"
description: "Two reports disagree on the stock count. Anna keeps an audit log in SQLite, replays a return’s history and finds the limits of what the records can prove."
---

# Who changed it?

*Bread Basket · Continuing project · 6*

“I ended up taking your [two sheets](returns.md) home last night.” Anna pulled them out of her bag. “Here. Don’t laugh.”

On the back of the first sheet Solomiia read “17:00 — four”. On the second, “17:23 — five”. And underneath, in smaller letters, “Ask Solomiia”.

“Why me?”

“Because I remember you were the last one at the computer.”

“I was printing the second report for Marta Petrivna.”

Anna turned the sheet over. There it was at the top. “Printed.” She crossed out the name.

“All right, I’ll add a field for whoever last changed the record. Tomorrow I won’t have to bother anyone.”

## Two stories with the same ending

Solomiia picked up the return card for T1. She asked Anna to write down two versions of the rehearsal. In both, W-2 put the kit back on the shelf. In the first, I-7 recorded the inspection decision. In the second it was I-9.

**Before running the code**, imagine covering the lists `a` and `b` once the calculation is done. Can you tell from the result who cleared the kit? Run the blocks on this page in order.

```python
def last_card(steps):
    card = {}
    for actor, state in steps:
        card = {"state": state, "updated_by": actor}
    return card


a = [("I-7", "cleared"), ("W-2", "restocked")]
b = [("I-9", "cleared"), ("W-2", "restocked")]
print(last_card(a))
print(last_card(a) == last_card(b))
```
```text
{'state': 'restocked', 'updated_by': 'W-2'}
True
```

“Fine. I’ll add an inspector field.”

“When did they inspect it?”

“I’ll add the time.”

“Marta Petrivna is asking about yesterday. What will you put in that box?”

Anna clicked in the empty field. She picked up the sheets again. Twenty-three minutes between reports. Signatures on both printouts. Nothing about the change itself.

“Even if I guess right, how will you tell tomorrow which bits I guessed and which bits we actually know?”

Solomiia said nothing.

Anna went to see Marta Petrivna.

“I can confirm a difference of one kit yesterday. Those sheets don’t tell us who changed the record or even whether it was T1. I shouldn’t have mentioned Solomiia.”

“I’m glad you came in. I was about to ask her for a written explanation.”

Anna lingered in the doorway.

## The line nobody erased

On Marta Petrivna’s desk lay the key register. Yesterday’s entry for taking a key out was still there. A few lines below it someone had signed the key back in.

“Could I borrow this for a minute?”

Back at her desk, Anna turned to a blank page.

“Solomiia, I’m sorry. I’d already made up my mind it was you.”

“I could tell. Let me take the keyboard this time. Tell me what to write.”

They started a **new** rehearsal for T1. Each successful change got its own line. For the exercise they used a single ticket and numbered the entries. In the database they would also record the ticket number and the time of entry in UTC.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    seq: int
    actor: str
    fact: str
    before: str | None
    after: str
    delta: int


log = [
    Entry(1, "D-1", "ReturnAccepted", None, "pending", 0),
    Entry(2, "I-7", "InspectionPassed", "pending", "cleared", 0),
    Entry(3, "W-2", "KitRestocked", "cleared", "restocked", 1),
]
for row in log:
    if row.delta:
        print(row.seq, row.actor, row.fact, row.before, row.after, row.delta)
```
```text
3 W-2 KitRestocked cleared restocked 1
```

“There’s the person who recorded the restock. Now I can show you who authorised it. Even if both happened in the same second.”

Anna ran her finger from the third line to the second.

“Where’s my first click?” Solomiia asked. “When I tried to shelve it before inspection?”

“What would you write there? ‘Restocked’?”

“No. All I did was ask.”

The **command** `shelve` expresses an intention. It can be refused. The **domain event** `KitRestocked` says the kit has been added to stock. An **audit log** connects that fact to an account, a time, a ticket and the effects of the change. Tracking unsuccessful attempts would require a separate record of the refusal. This exercise records successful changes only.

## Cover up the card

“Hide the last three columns,” Anna said. “I want to try something.”

**Work it out in your head.** What was the state just after the second event? What if someone only started keeping records at the second event?

```python
def replay(facts):
    transitions = {
        (None, "ReturnAccepted"): "pending",
        ("pending", "InspectionPassed"): "cleared",
        ("pending", "InspectionFailed"): "rejected",
        ("cleared", "KitRestocked"): "restocked",
    }
    state = None
    for fact in facts:
        if (state, fact) not in transitions:
            raise ValueError("unexpected event")
        state = transitions[state, fact]
    return state


facts = [row.fact for row in log]
print(replay(facts[:2]))
print(replay(facts))
try:
    replay(facts[1:])
except ValueError as error:
    print(error)
```
```text
cleared
restocked
unexpected event
```

“I got the card back from the event names alone!” Anna grinned. “Could we do without storing the card altogether?”

“How many kits are in stock right now, then?”

Anna wrote `+1`. The space to the left of the plus sign stayed blank.

“No opening balance. And if the second van left in the meantime, that’s missing too. I’ve reconstructed one return. I got ahead of myself with the warehouse.”

With **Event Sourcing**, the stored stream of events is the source of truth for the object you choose to model. You can compute its state from its full history. You can also keep a ready-made view for fast reads. The key question is whether you could rebuild that view.

For the charity, Anna keeps the current state in `returns` and the count in `stock`. The log helps explain changes to a return. Replaying events here tests one idea. If part of the history is missing, the function can catch an impossible transition, but it can’t detect a missing final event on its own.

## When the notebook runs out of pages

“What if the program adds the kit and crashes before writing the log?”

“Then tomorrow I’ll be standing in that doorway again.”

In the [SQLite implementation](https://github.com/NikoriakViktor/python-architecture-patterns/blob/main/examples/bread_basket/returns.py), Anna calls `_record` inside the transaction that changes the card and the stock count. If the log insert fails, both changes roll back. A repeated shelving request returns `False` and preserves the original actor.

1. For an older practice database run `open_stock(path, 8)` again. The new `return_audit` table starts empty. We won’t invent entries for past actions.
2. Repeat the [wet box exercise](returns.md) with a fresh T1. The `actor` argument identifies the staff account. `"R"` in `accept_return` identifies the community recipient. In an application, take the actor from an authenticated session. The example accepts practice IDs and doesn’t verify identity.
3. Call `history(path, "T1")` from the `returns` module. Read in `seq` order. The `recorded_utc` time tells you when the database was updated. It can’t tell you who physically carried the box.

**Your shift.** Two people click “Shelve”. The first log insert fails. The second person completes the operation. The first retries. Whose name stays in the log?

<details markdown="1">
<summary>Compare with Solomiia’s notes</summary>

The second person’s. Stock goes up by one. There’s one `KitRestocked` entry. From the book root run `python -m unittest discover -s examples/bread_basket -v`. Check rollback in `test_audit_failure_rolls_back_stock_and_card` and concurrent requests in `test_two_actors_one_fact`.

</details>

## For two

Taras brought the next book. On the first page was a little owl and underneath, in pencil, “For Solomiia”.

“You said it was a library book!”

“The one you finished was. I bought this one.”

Solomiia took his pencil and added “and Taras”. Then she slid one of the two mugs over to his side of the table.

That evening Anna pulled on her red mittens. The receipt was still in the right one. She called Maksym.

“Listen, about Thursday. I’ve planned a whole route. Where would you like to go?”

“The cinema.”

“I thought you wanted to walk.”

“There’s a bench across the street. I’d like to sit with you for a while.”

Before bed, Anna got a message from Solomiia.

*The restock went through. I was supposed to tell the coordinator. I closed the program and now I can’t remember whether I clicked Send.*

**Next.** How can we keep the promise to send a message even if the program closes the instant the stock changes?
