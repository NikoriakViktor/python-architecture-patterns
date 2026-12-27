---
title: "Command Pattern in Python: Undo and History Example"
description: "The Command pattern in Python: an action as an object, undo, history and a queue. An example, UML, the classic and the short version."
---

# Command Pattern in Python: Undo and History Example

**In short.** A command turns an action into an object, so it can be stored, queued, logged and undone. For undo a command has two methods: do it and take it back. If you do not need undo, in Python a function or `functools.partial` is enough.

The dispatcher added uzvar to the wrong order and asks for an "Undo" button. Anna writes down in a log what happened, as ordinary text.

```python
items = ["borscht"]
log = []


def add_dish(dish):
    items.append(dish)
    log.append(f"added {dish}")


def undo_text():
    last = log.pop()
    if last.startswith("added "):
        items.remove(last.removeprefix("added "))
    else:
        print("cannot undo:", last)


add_dish("uzvar")
# a new action, added yesterday
log.append("address → 12 Obolonska St")
undo_text()
print(items)
```

```text
cannot undo: address → 12 Obolonska St
['borscht', 'uzvar']
```

> 🤔 **Predict first:** the log says what the address became. What is missing there to bring the previous one back? And who knows best how to undo this particular action?

The old address is missing. And the one who changed it knows it. So the log should hold not a text about the action but **the action itself**, together with its data and the ability to undo itself.

## An action that can undo itself

```python
class Order:                                       # Receiver
    def __init__(self):
        self.items, self.address = ["borscht"], "5 Khoryva St"


class AddDish:
    def __init__(self, order, dish):
        self.order, self.dish = order, dish

    def execute(self):
        self.order.items.append(self.dish)

    def undo(self):
        self.order.items.remove(self.dish)

    def __str__(self):
        return f"add {self.dish}"


class ChangeAddress:
    def __init__(self, order, address):
        self.order, self.address, self.old = order, address, None

    def execute(self):
        self.old, self.order.address = self.order.address, self.address

    def undo(self):
        self.order.address = self.old

    def __str__(self):
        return f"address → {self.address}"


class History:                                     # Invoker
    def __init__(self):
        self.done = []

    def run(self, command):
        command.execute()
        self.done.append(command)
        print("log:", command)

    def undo_last(self):
        command = self.done.pop()
        command.undo()
        print("undone:", command)


order, history = Order(), History()
history.run(AddDish(order, "uzvar"))
history.run(ChangeAddress(order, "12 Obolonska St"))
print(order.items, order.address)
history.undo_last()
history.undo_last()
print(order.items, order.address)
```

> 🤔 **Predict first:** the dispatcher presses "Undo" twice. What does the order look like?

```text
log: add uzvar
log: address → 12 Obolonska St
['borscht', 'uzvar'] 12 Obolonska St
undone: address → 12 Obolonska St
undone: add uzvar
['borscht'] 5 Khoryva St
```

<details markdown="1">
<summary>Check yourself</summary>

As it was at the start. First the address comes back, then the added drink disappears: the reverse order.

</details>

An action turned into an object is called a **command**. `History` does not know what exactly it undoes: it asks the command, and the command does everything itself.

## When there is nothing to undo

**Pythonic**: a command without undo is just an object you can call. A task queue stores "postponed actions":

```python
from functools import partial


def notify(customer, text):
    print(f"{customer}: {text}")


queue = [partial(notify, "Olena", "the courier has left"),
         lambda: notify("Taras", "new order")]
for command in queue:                     # the runner does not know what is inside
    command()
```

```text
Olena: the courier has left
Taras: new order
```

## Command: roles and diagram

| Card | |
|---|---|
| **Intent** | Turn an action into an object: you can store it, put it in a queue, write it to a log, undo it |
| **Task in "Smachno + Taxi"** | A dispatcher changes an order (adds a dish, changes the address) and wants an "Undo the last action" button; every action must get into the log |
| **Participants** | `Command` (`execute()`, `undo()`); `ConcreteCommand` (knows the receiver and the parameters); `Receiver` (the order: the object that really changes); `Invoker` (the history: runs commands and remembers them) |
| **When to use** | undo/redo; task queues (a Celery task is a command); a log of operations; macros; buttons and menu items with the same action |
| **When not to use** | the action is simply called right away and is not stored anywhere |
| **Pythonic** | `functools.partial` or a closure is already a command without `undo`; for undo, use a class or a pair of functions |
| **Layer** | use cases (a command = "what the user wants"), queues in the adapters |

**The canonical GoF structure:**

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
        -list history
        +run(command)
        +undo_last()
    }
    Client ..> ConcreteCommand : creates
    Invoker o-- Command
    Command <|.. ConcreteCommand
    ConcreteCommand --> Receiver
```

**In "Smachno + Taxi":**

```mermaid
sequenceDiagram
    actor D as Dispatcher
    participant H as History
    participant C as AddDish
    participant O as Order
    D->>H: run(AddDish(order, "uzvar"))
    H->>C: execute()
    C->>O: items.append("uzvar")
    H->>H: history.append(command)
    D->>H: undo_last()
    H->>C: undo()
    C->>O: items.remove("uzvar")
```

## Check your understanding

<details markdown="1">
<summary>Why is the old address saved in <code>execute</code> and not in <code>__init__</code>?</summary>

The address may change between creating the command and running it. You need the one that was there right before the action.

</details>

<details markdown="1">
<summary>The order already has borscht and you add one more. Does <code>undo</code> always restore everything?</summary>

Not always. `remove` deletes the first one, so the order of the dishes may change. It is safer to remember the position.

</details>

<details markdown="1">
<summary>What happens if you press "Undo" with an empty history?</summary>

`IndexError` from `pop`. Check whether there is anything to undo, or disable the button.

</details>

**Change one requirement.** The dispatcher also asks for "Redo". What do you do with an undone command instead of forgetting it?

**What comes next.** A command performs one action. And if users write the rules themselves: [interpreter](interpreter.md).

<!-- links -->

## Related pages and links

- **In this book:** [Memento Pattern in Python: Undo with Snapshots](memento.md) · [Strategy Pattern in Python: Example Instead of if/elif](strategy.md) · [Domain Events and the Transactional Outbox Pattern in Python](../architecture/domain_events.md)
- **Python Fundamentals:** [Callable object — a configurable surge fee](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_04_callable_object/)
- **Notes Chat App (Django):** [Django Tasks — Celery and Asynchronous Tasks](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_tasks_full/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/command)
