---
title: "Command Pattern in Python: Undo and History Example"
description: "The Command pattern in Python: an action as an object, undo, history and a queue. An example, UML, the classic and the short version."
---

# Command Pattern in Python: Undo and History Example

## Tuesday. Which of the two drinks? { #two-drinks }

Anna looked again at the [three strips of paper](chain_of_responsibility.md#first-refusal). Moving them around was getting her nowhere. Iryna slid the practice receipt across the table.

“The dispatcher added uzvar to the wrong order. Can you put everything back the way it was?”

“Of course. The log says ‘added uzvar’. I’ll find uzvar on the receipt and remove it.”

“Read what was there before,” Solomiia said.

The first line was uzvar, a dried fruit drink. The second was borscht. The dispatcher had added another uzvar at the bottom.

> Write down the original order on paper. After adding the second drink, cross out the first uzvar you find. Would you call that a restored receipt?

Run the five Python blocks in order in one session.

```python
before = ["uzvar", "borscht"]
items = before.copy()
items.append("uzvar")
items.remove("uzvar")

print(items)
print(items == before)
```

```text
['borscht', 'uzvar']
False
```

“The total’s right,” Anna said.

“Imagine the first drink had already gone out to the table. That’s the one you just crossed out.”

Anna replaced `remove` with `pop()`. This time the last line disappeared.

“Done.”

Iryna added a line to the log. “Address changed to 12 Obolonska Street.”

“Now the dispatcher wants to undo the last action.”

“Then I’ll put back the old address. What was it?”

Iryna shrugged.

“Could have been 5 Khoryva Street. Could have been 8 Park Street. That’s the entire log.”

Anna wrote the two addresses side by side and drew arrows from both to Obolonska. She rested the pencil where the arrows met and tried to trace a line back.

“Even if I read every letter perfectly, there are still two ways back from here. My button has to pick one.”

She pushed the receipt away.

“By the time someone says ‘undo’, I’m too late. And when they say ‘change it’, I don’t yet know if they’ll ever ask me to undo it.”

> At what instant are both addresses still known? Who has access to them at that instant?

Maksym took their print out of the envelope. The crumb stayed in the corner.

“Remember changing the frame at the shop? Why did I photograph the back before I unhooked the wire?”

“So you’d know which hooks it was on.”

Anna took the pencil from him.

“And you didn’t photograph the whole shop. For the frame, two hooks were enough. For the address, one line will do. For the uzvar, I need the exact line I added to the receipt.”

She folded a slip of paper in half. On the outside she wrote “Change this order’s address to 12 Obolonska Street.” She left a blank space inside.

“I can hand this request over right now. Whoever carries it out can write down the address they find just before changing it. If I ask them to put it back, they’ll know how. The button never has to read an address.”

“And the uzvar?”

“Another slip. Another way to put things back. From the outside, though, I only need two words for either slip. Execute. Undo.”

Anna had turned a request into an object. The pattern is called **Command**. The `execute()` operation carries out the request. For reversible actions in this exercise we’ll add `undo()`.

## An action that can undo itself

Each line on the receipt is now a separate `Line` object. Two lines can have the same contents and different histories. Predict where you’ll see `True` and where you’ll see `False`.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    dish: str


class Order:
    def __init__(self):
        self.items = [Line("uzvar"), Line("borscht")]
        self.address = "Khoryva 5"


class AddDish:
    def __init__(self, order, dish):
        self.order = order
        self.line = Line(dish)

    def execute(self):
        self.order.items.append(self.line)

    def undo(self):
        items = self.order.items
        if not items or items[-1] is not self.line:
            raise RuntimeError("unexpected line")
        items.pop()


class ChangeAddress:
    def __init__(self, order, address):
        self.order = order
        self.address = address

    def execute(self):
        self.old = self.order.address
        self.order.address = self.address

    def undo(self):
        if self.order.address != self.address:
            raise RuntimeError("address changed")
        self.order.address = self.old


order = Order()
original = order.items[0]
add = AddDish(order, "uzvar")
print(len(order.items))
add.execute()
print(original == add.line, original is add.line)
add.undo()
print([line.dish for line in order.items])
print(order.items[0] is original)
```

```text
2
True False
['uzvar', 'borscht']
True
```

The `==` operator compared field values. The `is` operator checked whether the objects were one and the same. The command kept a reference to the line it added. It removes that line only if it’s still last. If somebody silently swaps in another uzvar, the check stops the undo.

### Two ends of the table

“Suppose the dispatcher goes on a break,” Solomiia said. “I leave a request to add uzvar. Then an address correction comes in. Which slip comes first?”

Anna lined them up on the left. She carried out the first request and moved the slip to the right. She put the second one on top of it.

“On the left I take the oldest one. On the right, if I want to go back one step…”

She picked up the top slip. The address.

Now she had a **queue** of future actions and a **stack** of completed ones. The oldest request leaves the queue first (FIFO). Undo takes the most recently completed action first (LIFO).

Watch the first two numbers on each line. They count requests waiting and actions available to undo. Which click removes the extra drink?

```python
from collections import deque


class History:
    def __init__(self):
        self.done = []

    def run(self, command):
        command.execute()
        self.done.append(command)

    def undo_last(self):
        if not self.done:
            return False
        self.done[-1].undo()
        self.done.pop()
        return True


history = History()
pending = deque([
    AddDish(order, "uzvar"),
    ChangeAddress(order, "Obolonska 12"),
])


def show():
    print(len(pending), len(history.done),
          [line.dish for line in order.items], order.address)


show()
while pending:
    history.run(pending[0])
    pending.popleft()
    show()

while history.undo_last():
    show()

assert order.items[0] is original
print(history.undo_last())
```

```text
2 0 ['uzvar', 'borscht'] Khoryva 5
1 1 ['uzvar', 'borscht', 'uzvar'] Khoryva 5
0 2 ['uzvar', 'borscht', 'uzvar'] Obolonska 12
0 1 ['uzvar', 'borscht', 'uzvar'] Khoryva 5
0 0 ['uzvar', 'borscht'] Khoryva 5
False
```

The first click restored the address. The second removed the added uzvar. Empty history returns `False`. If you want to remove just the drink and keep the new address, ordinary Undo won’t do that. You need a separate action to remove that specific line.

`History` adds a command to `done` after it succeeds. When undoing, it calls `undo()` before removing the entry. If the command reports a conflict, the entry remains available for inspection.

### Why leave the slip blank at first?

Anna prepared the change to Obolonska while the order still said Khoryva. While that request waited, the dispatcher changed the address to Park Street. Which address should the first Undo restore? And the second?

```python
edit = ChangeAddress(order, "Obolonska 12")
history.run(ChangeAddress(order, "Park 8"))
history.run(edit)
history.undo_last()
print(order.address)
history.undo_last()
print(order.address)
```

```text
Park 8
Khoryva 5
```

If `ChangeAddress` had saved the old address in `__init__`, the first Undo would have skipped Park Street. That’s why `self.old` is set in `execute()`.

This is a sequential, in-memory model of a draft order. Create a fresh command for each new request and route changes through one history. The `done` stack shrinks on Undo, so a permanent audit log needs separate records of execution and reversal. An in-memory reference won’t survive a restart. A stored receipt needs a stable line identifier for that purpose.

## When there is nothing to undo

Taras pulled the little “For you” slip out of his phone case.

“What if you’d changed your mind about giving me this?”

“I could have taken it back while it was in the bag,” Solomiia said. “Now I’d have to ask you for it.”

Anna tried another example. Two messages are waiting in a queue. The last one is withdrawn before sending. Here `partial` can hold a function and its arguments until called. The exercise only prints the messages.

```python
from functools import partial


def notify(name, text):
    print(f"{name}: {text}")


outbox = deque([
    partial(notify, "Olena", "Ready"),
    partial(notify, "Taras", "New order"),
])
outbox.pop()
send = outbox.popleft()
send()
```

```text
Olena: Ready
```

`pop()` withdrew the last pending request. Then `popleft()` took the first. Removing a queue entry cannot take back a message somebody has already read. You could send a correction as a separate action.

## Command: roles and diagram

| Role | In the example |
|---|---|
| Client | The code that prepares a request for a particular order |
| Command | `AddDish` or `ChangeAddress`, with parameters and information needed for reversal |
| Receiver | The `Order` whose state changes |
| Invoker | `History` runs commands and remembers successful actions |
| Queue | `pending` holds commands until execution |

**One action from creation to reversal**

```mermaid
sequenceDiagram
    participant P as pending
    participant H as History
    participant A as AddDish
    participant O as Order
    P->>H: run(pending[0])
    H->>A: execute()
    A->>O: items.append(line)
    H->>H: done.append(command)
    Note over P: popleft()
    Note over H: undo_last()
    H->>A: undo()
    A->>O: check identity, items.pop()
    H->>H: done.pop()
```

**Class structure**

```mermaid
classDiagram
    direction LR
    class Command {
        <<interface>>
        +execute()
        +undo()
    }
    class ConcreteCommand {
        -Receiver receiver
        -params
        +execute()
        +undo()
    }
    class Invoker {
        -list done
        +run(command)
        +undo_last()
    }
    Client ..> ConcreteCommand : creates
    Invoker o-- Command
    Command <|.. ConcreteCommand
    ConcreteCommand --> Receiver
```

## Check your understanding

1. **Text editor.** The word “water” appears twice in a sentence. You replaced the second occurrence with “river”. What must you save to restore the right one?
2. **Photo lab.** A print job is waiting in the queue. Later the printer produces the photograph. How does cancellation differ at those two moments?
3. **Flood map.** An operator moved a polygon vertex and then changed the layer colour. What will the first Undo restore? What does the second need?

<details markdown="1">
<summary>Compare your answers with Anna’s</summary>

In the editor, save the position or range of the edit and the previous text. In a sequential undo history, later edits have already been reversed. Searching for the first match won’t reliably find the right spot.

A pending job can be removed from the queue. After printing, the paper and ink have been used. A refund, if approved, would be a separate operation.

The previous colour comes back first. The other command needs the polygon and vertex identifiers and the previous coordinates. If another editor has changed the geometry, check the version before restoring it.

</details>

**Change one requirement.** Add Redo. Where should a command go after Undo? What should happen to the option to redo it when the dispatcher makes a fresh edit after Undo?

<details markdown="1">
<summary>A hint</summary>

For a linear history, use a second stack. Move a command there after a successful Undo. Return it to `done` after a successful Redo. A new independent edit clears the redo stack.

</details>

Maksym took the envelope and wrote “Return to Anna” on the back.

“When do you execute that?” she asked.

“Over breakfast tomorrow. If you’re free.”

Anna added “At ten” and handed him the envelope.

Meanwhile Iryna had brought two offers. “At night on orders over 500” and “At night for VIPs”.

“Could I write rules like these myself? Then you wouldn’t have to change the program every week.”

**Next.** How can a program understand a small language of rules? [Interpreter](interpreter.md#daytime-vip).

<!-- links -->

## Related pages and links

- **In this book:** [Memento Pattern in Python: Undo with Snapshots](memento.md) · [Strategy Pattern in Python: Example Instead of if/elif](strategy.md) · [Domain Events and the Transactional Outbox Pattern in Python](../architecture/domain_events.md)
- **Python Fundamentals:** [Callable object — a configurable surge fee](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_04_callable_object/)
- **Notes Chat App (Django):** [Django Tasks — Celery and Asynchronous Tasks](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_tasks_full/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/command)
