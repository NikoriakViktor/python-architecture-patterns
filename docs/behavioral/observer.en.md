---
title: "Observer Pattern in Python: Example with Events"
description: "The Observer pattern in Python: one event, many reactions. Subscribing, unsubscribing, errors in subscribers, UML and a list of functions."
---

# Observer Pattern in Python: Example with Events

## Thursday. Why does it still say three? { #badge }

Iryna tapped the three on the basket icon with her fingernail.

“Maybe it’s counting two spoons and one bowl?”

“The spoons are on our slip of paper,” Anna laughed. “That’s two bowls of borshch and an uzvar. What we had [before we restored the basket](memento.md#opening). Watch.”

She closed the menu and opened it again. The three turned into a one.

“There. The screen counts the portions when it opens. I’ll add a line to the ‘Back to opening’ button to redraw the badge.”

“And I’ll tap Undo three times.”

Anna added the line there too. Iryna opened a little preview window alongside the menu. The main screen showed one bowl. The preview still said three portions.

“All right. The basket itself can update both windows.”

Iryna closed the little one.

“Which other window?”

Anna stared at the empty space. She imagined checking which windows were still open in every `add` and `restore`. Then she remembered that Olena sometimes listened to the contents of her basket through headphones.

“What if each of them checks the count once a second?” she suggested.

“How often would each one ask while we spend ten minutes deciding about the uzvar?”

“Six hundred times. And it could still be a second behind.”

Anna drew two arrows on the paper and crossed both out.

“The screen knows **what** to show, but **when** should it ask again? The basket knows exactly **when** the count changes, but how could it know **who** is watching? How do I introduce them when one of the windows doesn’t even exist yet?”

> Pause here. Who finds out first that the preview has opened? Who finds out first that three portions have become one?

Maksym slid a sheet of paper towards her.

“Who put your name down for lunch at Bread Basket that Monday?”

Without thinking, Anna wrote her name.

“I did. And when Marta Petrivna finished checking with the bakery she… Pass me that other sheet.”

Under her name she wrote “badge”, then “preview”. She closed the little window. She crossed out just the second entry.

“When a window opens, it leaves the basket a way to reach it. Here’s a function, give it the new number. When the window closes, it takes its function off the list. The basket knows how to go down a list. Each listener decides whether to draw a one or say ‘one portion’ out loud.”

“And where will you keep the list?” Maksym pointed at Olena’s snapshot.

“With everything else…”

Anna pushed the slip away.

“Wait. When I saved the basket, the badge on this screen didn’t even exist. If I put the old list back, who’s going to hear about that one bowl?”

She drew a circle around the dishes and the promo code. The names stayed outside.

“**Restore the earlier contents. Tell whoever’s listening now.** That’s where we need **Observer** again.”

### What exactly changed?

Anna counted two bowls and one drink. Two distinct items, three portions. So she needed the sum of the quantities. Switching from HOME to LUNCH leaves the count alone. The total price would need its own event or a broader notification covering the items and discount.

Run the next two blocks in order. This is a standalone version of the basket from Memento. For testing, `badge` keeps every number the icon displayed. On the actual screen you’d see the latest one.

> On opening, the screen reads `count()` once. The same function then subscribes twice and the basket receives the same snapshot twice. How many ones will appear in the list?

```python
import logging
from dataclasses import dataclass


@dataclass(frozen=True)
class _Snapshot:
    owner: object
    lines: tuple[tuple[str, int], ...]
    promo: str


class Cart:
    def subscribe(self, listen):
        if listen not in self._listeners:
            self._listeners.append(listen)

    def unsubscribe(self, listen):
        if listen in self._listeners:
            self._listeners.remove(listen)

    def count(self):
        return sum(self._items.values())

    def _notify(self, previous):
        current = self.count()
        if current != previous:
            for listen in tuple(self._listeners):
                try:
                    listen(current)
                except Exception:
                    logging.exception("count listener failed")

    def __init__(self):
        self._listeners = []
        self._owner = object()
        self._items = {}
        self._promo = ""

    def add(self, dish: str):
        previous = self.count()
        self._items[dish] = self._items.get(dish, 0) + 1
        self._notify(previous)

    def apply(self, code: str):
        self._promo = code

    def summary(self):
        return list(self._items.items()), self._promo

    def save(self):
        return _Snapshot(self._owner, tuple(self._items.items()), self._promo)

    def restore(self, snapshot):
        if snapshot.owner is not self._owner:
            raise ValueError("wrong cart")
        previous = self.count()
        self._items = dict(snapshot.lines)
        self._promo = snapshot.promo
        self._notify(previous)


cart = Cart()
cart.add("borshch")
cart.apply("HOME")
opening = cart.save()
cart.add("borshch")
cart.add("uzvar")
cart.apply("LUNCH")

badge = [cart.count()]
cart.subscribe(badge.append)
cart.subscribe(badge.append)
print(badge)

cart.restore(opening)
cart.restore(opening)
print(badge, cart.summary())
```

```text
[3]
[3, 1] ([('borshch', 1)], 'HOME')
```

“Why read the count straight away?” Iryna asked.

“A subscription promises me the **next change**. If Olena opens the menu and never taps anything, how long should she have to wait for the first number?”

Everything here runs sequentially on one thread. Without parentheses, `badge.append` is a callable we can use later. One precise dependency remains. Each listener must accept one integer. The basket imports no window classes and keeps listeners out of `_Snapshot`.

### Who hears “two portions”?

Iryna wanted only the next change read aloud. Anna added tea as a test. Then she closed the preview, changed the code and restored the original basket.

> The voice callback unsubscribes while it’s running. Will the preview, next on the list, still receive the two? Will anyone hear about a failed attempt to restore another basket’s snapshot?

```python
voice, preview = [], []


def read_once(count):
    voice.append(count)
    cart.unsubscribe(read_once)


cart.subscribe(read_once)
cart.subscribe(preview.append)
cart.add("tea")
cart.unsubscribe(preview.append)
cart.apply("LUNCH")
cart.restore(opening)

try:
    cart.restore(Cart().save())
except ValueError:
    print("wrong cart")

print(badge, voice, preview)
```

```text
wrong cart
[3, 1, 2, 1] [2] [2]
```

“I just said we must keep the list out of the snapshot,” Anna said. “And here I am making a `tuple(self._listeners)`. Only this time I want to remember it just until the end of one round of calls.”

The audience is fixed at the start of the round. Changes to the list take effect on the next event. Without the copy, removing `read_once` could shift the next listener into a position the loop has already passed.

If the voice callback fails, `logging.exception` records the error and the other listeners still get their turn. The calls are synchronous. A slow listener will delay the rest. Here listeners only present the result. If they can edit the basket during notification, nested events will need an explicit ordering policy.

“Do we need a dispatcher?” Maksym asked.

“[Dispatch](mediator.md#departure) decided whether we could promise Olena a departure time yet. Here the quantity has already changed. Close every window and one bowl is still one bowl.”

Anna flipped back to Monday in her notebook. Now she knew why she’d remembered that particular sheet of paper by the kettle.

## From Anna’s diary. That Monday at Bread Basket { #crates }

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
        for observer in tuple(self._observers):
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
        for handler in tuple(self._handlers[event]):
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
| **Push** | all the event data as arguments: `emit("shipped", customer=..., driver=...)` | the subscriber does not know the publisher | an extra keyword can break handlers with fixed signatures |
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
    Note over O: status = "on the way"
    O->>O: notify()
    O->>A: update(order)
    A->>O: order.status
    O->>S: update(order)
    S->>O: order.status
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

## Thursday. Who can change their mind?

**Try another setting.** You’re waiting for a train. The display and your phone both show platform 4. You switch off alerts on your phone. The train moves to platform 7. What will the display show? What should the app show when you reopen it?

<details markdown="1">
<summary>Anna checks her answer</summary>

The display stays subscribed and shows 7. When reopened, the app reads the current platform, 7, and subscribes to future changes. Until the dispatcher authorises the change, there’s nothing to announce. That check still matters when every screen is off.

</details>

**Try it in code.** Before the badge subscribes, register a function that raises `RuntimeError`. Restore the basket from three portions to one. Check that the log records the failure and the badge receives 1. Unsubscribe the function and repeat. Why would the `Subject` example behave differently without extra error handling?

Anna closed her notebook. Solomiia had sent a photo of two cups with a familiar owl between them.

“Did you finish reading?”

“No. He started laughing first, in exactly the same place.”

Maksym reached into his jacket pocket for the bookmark.

“I’m still waiting for an answer to one question, by the way.”

Anna put down her phone.

“Tomorrow at ten. Same bench. And this time you read.”

Iryna took two sample receipts for the same amount out of her workshop folder.

“Both customers changed their minds. The kitchen hasn’t started the first order. They’re already cooking the second. How much do we refund each customer?”

“Hang on.” Anna put the receipts side by side. “Earlier I was asking who would hear about a cancellation. Now I need to decide what terms we can offer in the first place.”

**What comes next.** [How does an order’s status change its behaviour? State](state.md#receipts).

<!-- links -->

## Related pages and links

- **In this book:** [Mediator Pattern in Python: Example and UML](mediator.md) · [Domain Events and the Transactional Outbox Pattern in Python](../architecture/domain_events.md)
- **Python Fundamentals:** [Callback — who decides what counts?](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_callback/)
- **Python documentation:** [`weakref`](https://docs.python.org/3/library/weakref.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/observer)
