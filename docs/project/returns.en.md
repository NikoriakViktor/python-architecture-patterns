---
title: "The wet box. Finite state machines, Enum and State in Python"
description: "Anna models a returned kit in SQLite. Separate inspection from restocking, block invalid transitions and decide whether the State pattern would help."
---

# The wet box

*Bread Basket · Continuing project · 5*

The blue C on the bottom of the [paper cup](delivery.md) had started to run. Anna set it beside the four still on the table.

“Five. We can take the next request.”

“Then give me one,” said Marta Petrivna.

Anna reached for the first pair. Both marked B-02. Solomiia had slid the other two to the edge of the table that morning for C-03. That left the wet one.

“This one?”

“Which one would you give me?”

They were replaying the first trip using the separate card marked “Accepted three”. This time one of the four kits had actually come back. They hadn’t got to the second trip yet.

**Try writing the report.** Marta Petrivna wants a count of everything in the building. Solomiia needs to know how many kits she can promise a new community. Which line would you send them both?

```python
shelf, reserved, returned = 4, 4, 1
print(shelf + returned, shelf + returned - reserved)
print(shelf, shelf - reserved)
```
```text
5 1
4 0
```

“In the first one I’m giving away a wet kit. In the second the driver wants to know what I did with the kit I just signed for.”

“Could we put zero for now?” Solomiia suggested.

“In which cell?”

Solomiia leaned over the screen. There was only one.

Anna turned the cup slowly by its rim. She had to sign both reports. She closed the spreadsheet.

“I don’t know how to write down that I have it when I can’t give it to you.”

## Another shelf

A roll of tape rasped in the corridor. The warehouse clerk was sticking a sheet of paper marked “Awaiting inspection” to a cupboard door. She asked Anna to hold one corner.

“How will I know when you’ve inspected it?”

“I’ll sign the sheet. Just don’t go looking for it too soon. Yesterday I signed at five and the lads didn’t get it onto the shelf till morning.”

Anna went back to the table and slipped the wet paper cup into a separate mug.

“Five in the building. Four in stock, all four promised. One waiting for inspection. Zero available.”

She labelled four slips of paper. Awaiting inspection. Cleared. Back in stock. Rejected.

“I can list all four in Python. Then nobody can put in a fifth.”

**Before you run it**, decide whether Python will stop this jump. Run the blocks on this page in order.

```python
from enum import Enum


class Refused(ValueError):
    pass


class Stage(Enum):
    PENDING = "pending"
    CLEARED = "cleared"
    RESTOCKED = "restocked"
    REJECTED = "rejected"


stage = Stage.PENDING
stage = Stage.RESTOCKED
print(stage.value)
```
```text
restocked
```

“It went through.” Anna looked at the mug. “The word’s right. Who inspected it, though?”

Solomiia swapped two slips.

“Can you do that from Rejected too?”

“With a plain assignment you can get there from anywhere. Pass me a pen.”

## What happened between entries

Anna drew an arrow from Awaiting inspection to Cleared. Above it she wrote “Approve”. A second arrow led to Rejected. Only one arrow led back into stock and it started at Cleared.

“Let people tell me what they did. I’ll work out where the kit goes from where it was and what they did to it. If there’s no arrow, the card stays put.”

```python
STEPS = {
    (Stage.PENDING, "approve"): Stage.CLEARED,
    (Stage.PENDING, "reject"): Stage.REJECTED,
    (Stage.CLEARED, "shelve"): Stage.RESTOCKED,
}


def advance(stage, event):
    try:
        return STEPS[stage, event]
    except KeyError:
        raise Refused("transition") from None


stage = Stage.PENDING
for event in ("shelve", "approve", "shelve"):
    try:
        stage = advance(stage, event)
    except Refused:
        print("blocked", stage.value)
    else:
        print(stage.value)
```
```text
blocked pending
cleared
restocked
```

Anna has built a **finite state machine**. It has an initial state `PENDING`, a finite set of states and rules for moving between them in response to events. `Enum` names the states. The `STEPS` table defines the permitted moves. If `advance` raises an exception, the assignment never happens.

“We covered [State](../behavioral/state.md),” Solomiia remembered. “Four classes?”

On each slip Anna wrote down what the corresponding class would do. Two slips stayed blank.

“For now I’m looking up three arrows. I want to see them together. If each state ends up with its own way of handling paperwork, answering queries and deciding whom to notify, I’ll see whether that behaviour is easier to follow in separate classes.”

## Will the numbers add up?

For the [SQLite example](https://github.com/NikoriakViktor/python-architecture-patterns/blob/main/examples/bread_basket/returns.py), run `open_stock(path, 8)` again on the previous episode’s database. This adds the `returns` table and preserves the current count. Start with T1 dispatched for four kits and no receipt recorded. If you already confirmed the entire load, replay the exercise on a fresh database.

1. `accept_return(path, "T1", "R", 3, actor="desk")` records the verified note and one kit physically returned. `received(path, "C-03")` gives three. Confirming the entire load now would contradict the record.
2. `apply_event(path, "T1", "approve", actor="inspector")` records the inspection decision. Zero kits are available.
3. `apply_event(path, "T1", "shelve", actor="store")` changes the state and adds one to `on_hand` in a single transaction. One kit is now available. Pressing the button again returns `False`. There’s no loop in the table because the function handles this retry before calling `advance`.

Here `on_hand` counts stock on the picking shelf. Once shelved, a cleared kit joins the shared stock. The coordinator handles the shortfall for C-03 separately. This model supports exactly one returned kit per ticket and leaves the assessment of its contents to the inspector.

**Your shift.** Replace `approve` with `reject`. A delayed `shelve` arrives the next morning. What will the clerk and the charity’s analyst see?

<details markdown="1">
<summary>Compare with Solomiia</summary>

The kit stays `REJECTED`. The transition is blocked. Four on the picking shelf, zero available, three received by the community. The program doesn’t track the physical location of rejected goods after the decision.

Run `python -m unittest discover -s examples/bread_basket -v` from the book root. In `test_rollback` the stock update fails. Check why the card stays `CLEARED`.

</details>

## The bookmark

Taras traced the damp ring left by his mug with a pencil. He added two ears.

“Is that a second owl?” Solomiia peered over his shoulder.

“Same one. She’s had some sleep.”

He slipped the bookmark into the book and reached for his coat.

“Taras, when I finish reading this, will you still come over?”

He sat down. Slid his mug next to hers.

“I’ve had the next book in my bag for two days. I was afraid you wouldn’t ask.”

Anna’s phone buzzed in her pocket. She tugged off a red mitten with her teeth.

*I thought I was always the one asking to hold your hand*, Maksym wrote.

*My turn on Thursday.*

Marta Petrivna caught up with her at the door, carrying two sheets of paper.

“This is what I saw at five. I just printed this one. Why is there one more now? Who put it back?”

Anna opened the record. “Back in stock.” Nothing else.

**Next.** How do you piece together yesterday evening if the database only remembers the present?

[Episode 6. Who changed it?](audit.md)
