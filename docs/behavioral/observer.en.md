---
title: "Observer Pattern in Python: Example with Events"
description: "The Observer pattern in Python: one event, many reactions. Subscribing, unsubscribing, errors in subscribers, UML and a list of functions."
---

# Observer Pattern in Python: Example with Events

## Monday. Who needs to know? { #crates }

[After Sunday](../sunday.md) Anna was first to arrive at Bread Basket. [Friday’s crates](../architecture/domain_events.md#friday) still stood in the passage. At ten they were collected. Solomiia counted the empties with the driver and took the note off the board.

“On Thursday we worked out how to record what happened,” Anna said. “I’ll have the agent add two things to the confirmation. Make a log entry and clear the board.”

“Could I see every return until lunch?” Marta Petrivna asked. “I’ll check our figures with the bakery. I won’t need them after that.”

“A third action, then. We’ll switch it off at noon.”

“Who will?” Solomiia asked.

Anna was typing ‘if it’s before noon’ when Marta Petrivna called from the doorway that the bakery would ring her back. She’d let them know when she was done.

Anna deleted the condition. They’d already had two handlers on Thursday. Here she was editing the same list in the code just to add a third for an hour.

“I could move the list to another function. Then I’d be rewriting that other function every time. How can you tell somebody something if you don’t know who they are?”

> Pause here. If Marta Petrivna finished an hour early, what would change in this room? Would the driver have to count the crates again?

Solomiia pointed to a sheet by the kettle.

“Are you having lunch with us?”

“Yes.”

“Put your name down, then. I rubbed yesterday’s names out.”

Anna added hers. Then she went back and wrote in the margin, “Who wants to hear about returns?”

“When Marta Petrivna finishes, she can cross her name off. Each time we’ll take whoever’s on the list at that moment. That’s what I missed on Thursday. I knew what to do with the news, but I’d decided once and for all who’d be listening.”

This is **Observer**. A publisher notifies registered listeners. Listeners can subscribe and unsubscribe. An event answers “What happened?” A subscription answers “Who wants to hear about it?”

### Where each responsibility ends

Anna spread the agent’s suggestions across the table. One card proposed making the count check a fourth subscriber.

“Imagine I unsubscribe it,” Solomiia said.

“Then we could confirm six crates when the driver took five. No. That check belongs where we decide whether the handover is **complete**.”

| What might change? | Where would you look? |
|---|---|
| What counts as a complete handover | Domain layer. In this exercise the counts must match |
| When to announce the result | Application layer. Confirm first, then notify |
| Where to display the result | Adapter. A screen can replace the board |
| Who is listening now | The subscriber list can change at runtime |

**Make a prediction.** There are two listeners. The board unsubscribes after batch A. How many entries will each have after B? Will C appear anywhere? The numbers are illustrative.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Collected:
    batch: str
    count: int


def confirm(batch, expected, counted):
    if counted != expected:
        raise ValueError("count mismatch")
    return Collected(batch, counted)


def announce(event, listeners):
    for listen in tuple(listeners):
        listen(event)


log, board = [], []
listeners = [log.append, board.append]
announce(confirm("A", 6, 6), listeners)
listeners.remove(board.append)
announce(confirm("B", 2, 2), listeners)
assert [e.batch for e in log] == ["A", "B"]
assert [e.batch for e in board] == ["A"]
try:
    announce(confirm("C", 6, 5), listeners)
except ValueError:
    pass
assert len(log) == 2
print(len(log), len(board))
```

```text
2 1
```

This is a standalone in-memory experiment. An exception from a listener stops the loop. A mandatory log that must survive a crash needs more than this list. Recall [the transaction and the outbox](../architecture/unit_of_work.md#olena).

**Try another field.** A river gauge feeds a chart and an archive. Should unsubscribing the chart disable the check on measurement units? Where would you switch from reading a file to reading an instrument? Explain it without pattern names first.

[After lunch. Can a total tell you which request to approve?](../architecture/cqrs_and_events.md#summary)

## From Anna’s old notebook. The board at Smachno

When an order went out, the customer was supposed to get a text. In Anna’s first version the status change sent it directly. Then they added the board. Before running the example, find the action that can stop another from running.

```python
def send_sms(order):
    raise ConnectionError("the SMS service does not answer")


def update_board(order):
    print("board:", order["status"])


def ship(order):
    order["status"] = "on the way"
    send_sms(order)
    # and three more lines below
    update_board(order)


order = {"id": 7, "status": "preparing"}
try:
    ship(order)
except ConnectionError as error:
    print("ConnectionError:", error)
print("status:", order["status"], "| the board is silent")
```

```text
ConnectionError: the SMS service does not answer
status: on the way | the board is silent
```

> 🤔 **Predict first:** the order knows about the SMS, the board and the analytics. Does it have to? What do you change so that a new reaction is added without opening `ship`?

The order should only announce: "my status has changed". Who hears it is not its business. Whoever wants to hear subscribes.

## Announce instead of calling everyone

**The classic OOP form**, with an interface and the **pull model** (a subscriber gets a reference to the publisher and reads what it needs):

```python
from abc import ABC, abstractmethod


class Observer(ABC):
    @abstractmethod
    def update(self, order): ...


class Subject:
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self):
        for observer in self._observers:
            observer.update(self)


class Order(Subject):
    def __init__(self, customer):
        super().__init__()
        self.customer, self._status = customer, "new"

    @property
    def status(self):
        return self._status

    def set_status(self, status):
        self._status = status                # first update the state…
        self.notify()                        # …then notify


class AppScreen(Observer):
    def update(self, order):
        print(f"[app] {order.customer}: {order.status}")


class SmsAlert(Observer):
    def update(self, order):
        if order.status == "on the way":     # reacts only to its own case
            print(f"[sms] {order.customer}, the courier is on the way!")


order = Order("Olena")
screen, sms = AppScreen(), SmsAlert()
order.attach(screen)
order.attach(sms)
order.set_status("cooking")
order.set_status("on the way")
order.detach(sms)
order.set_status("delivered")
```

> 🤔 **Predict first:** the status changes to "cooking". What does `SmsAlert` print?

```text
[app] Olena: cooking
[app] Olena: on the way
[sms] Olena, the courier is on the way!
[app] Olena: delivered
```

<details markdown="1">
<summary>Check yourself</summary>

Nothing. It was notified too, but it decides itself which status to react to.

</details>

A publisher and its subscribers together are called the **Observer** pattern. A failure of one subscriber can still cut off the others, and the questions below come back to this.

## Shorter: functions instead of classes

**The Pythonic form**: subscribers are plain functions, events have names, and the data is passed as arguments (the **push model**):

```python
from collections import defaultdict
from typing import Callable

Handler = Callable[..., None]


class Events:
    def __init__(self):
        self._handlers: dict[str, list[Handler]] = defaultdict(list)

    def on(self, event, handler=None):
        if handler is None:                      # lets you write @events.on("...")
            return lambda func: self.on(event, func)
        self._handlers[event].append(handler)
        return handler

    def off(self, event, handler):
        self._handlers[event].remove(handler)

    def emit(self, event, **data):
        for handler in self._handlers[event]:
            handler(**data)


events = Events()


@events.on("order_shipped")
def to_app(customer, driver):
    print(f"[app] {customer}: {driver} is bringing the order")


@events.on("order_shipped")
def to_analytics(customer, driver):
    print(f"[analytics] +1 ride for driver {driver}")


events.emit("order_shipped", customer="Olena", driver="Taras")
events.off("order_shipped", to_analytics)
events.emit("order_shipped", customer="Marko", driver="Maria")
```

```text
[app] Olena: Taras is bringing the order
[analytics] +1 ride for driver Taras
[app] Marko: Maria is bringing the order
```

## Three important details

**1. Push or pull.**

| Model | What the publisher passes | Plus | Minus |
|---|---|---|---|
| **Push** | all the event data as arguments: `emit("shipped", customer=..., driver=...)` | the subscriber does not know the publisher | a new field → the signature of every subscriber changes |
| **Pull** | only a reference to itself: `update(self)` | the subscriber takes only what it needs | the subscriber depends on the publisher's interface |

**2. Forgotten subscribers.** The publisher keeps its subscribers in a list, so the garbage collector will not delete them, even when the rest of the program has forgotten about them. This is a memory leak. The `weakref` module holds **weak references**, which do not prevent deletion:

```python
import gc
import weakref


class Screen:
    def update(self, status):
        print("screen:", status)


strong, weak = [], weakref.WeakSet()
screen1, screen2 = Screen(), Screen()
strong.append(screen1)
weak.add(screen2)

del screen1, screen2                       # the screens were closed
gc.collect()
print("a plain list holds:", len(strong))
print("WeakSet holds:", len(weak))
```

```text
a plain list holds: 1
WeakSet holds: 0
```

**3. Consistent state.** Call `notify()` **after** the state is fully updated (as in `set_status` above). If you notify in the middle of a change, a subscriber will read a half-updated object.

## Observer: roles and diagram

| Card | |
|---|---|
| **Intent** | A "one to many" link: when one object (the publisher) changes, all its subscribers are notified automatically |
| **Task in "Smachno + Taxi"** | The status of an order changed to "on the way". We need to show it to the customer in the app, send an SMS, update the restaurant's board and record it in analytics. The order should not know about any of them |
| **Participants** | `Subject` / publisher (the list of subscribers, `attach`, `detach`, `notify`); `Observer` / subscriber (`update`); concrete publishers and subscribers |
| **When to use** | one event, many independent reactions, and the list of reactions changes; a UI that updates when the model changes; domain events |
| **When not to use** | there is one permanent reaction: just call it; chains of notifications where it is hard to see who changed what |
| **Pythonic** | a list of callback functions; Django signals (`post_save`); Message Bus (section [“Architecture Patterns in Python: Repository, DDD, CQRS and More”](../architecture/index.md)) |
| **Layer** | entities produce events, adapters subscribe |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Subject {
        -list~Observer~ observers
        +attach(observer)
        +detach(observer)
        +notify()
    }
    class Observer {
        <<interface>>
        +update(subject)
    }
    class ConcreteSubject {
        -state
        +get_state()
    }
    Subject <|-- ConcreteSubject
    Subject o-- "0..*" Observer
    Observer <|.. ConcreteObserverA
    Observer <|.. ConcreteObserverB
    ConcreteObserverA ..> ConcreteSubject : reads the state
```

**In "Smachno + Taxi":**

```mermaid
sequenceDiagram
    participant O as Order
    participant A as AppScreen
    participant S as SmsAlert
    participant B as Analytics
    Note over O: status = "on the way"
    O->>O: notify()
    loop every subscriber
        O->>A: update(order)
        A->>O: order.status
        O->>S: update(order)
        O->>B: update(order)
    end
```

## Check your understanding

<details markdown="1">
<summary>The first subscriber raises an exception. Do the others find out?</summary>

No: the loop in `notify` stops. If the reactions are independent, catch the error of each subscriber separately and log it.

</details>

<details markdown="1">
<summary>What if you subscribe the same function twice?</summary>

`Subject.attach` ignores the second subscription. `Events.on` has no such check, so the function runs twice.

</details>

<details markdown="1">
<summary>A subscriber unsubscribes during the notification. What is the trap?</summary>

The list gets shorter in the middle of the loop, and the next subscriber is skipped. Loop over a copy: `for observer in list(self._observers)`.

</details>

**Change one requirement.** Iryna asks to send the SMS only after the order has been written to the database. Who should announce the event, and when? The full answer: [domain events](../architecture/domain_events.md).

**What comes next.** Subscribers react to a status. And if the behaviour of the order itself depends on the status: [state](state.md).

<!-- links -->

## Related pages and links

- **In this book:** [Mediator Pattern in Python: Example and UML](mediator.md) · [Domain Events and the Transactional Outbox Pattern in Python](../architecture/domain_events.md)
- **Python Fundamentals:** [Callback — who decides what counts?](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_callback/)
- **Python documentation:** [`weakref`](https://docs.python.org/3/library/weakref.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/observer)
