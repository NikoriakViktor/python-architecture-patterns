---
title: "Mediator Pattern in Python: Example and UML"
description: "The Mediator pattern in Python: objects talk through one center, not each with each. An example, a UML diagram and the limits of the pattern."
---

# Mediator Pattern in Python: Example and UML

## Wednesday. Who promised Olena 12:20? { #departure }

Iryna put the phone down beside the [driver report](iterator.md#bookmarks).

“I can find an available driver now. Who tells Olena when her lunch will leave the restaurant?”

“The driver,” Anna said. “Give the kitchen the driver’s number and give the driver Olena’s. If anything changes, they’ll work it out.”

“Here.” Iryna handed her three blank cards. “You’re the kitchen today.”

Solomiia took Olena’s card. Maksym got the driver’s. They agreed that every time on a card meant **departure from the restaurant**. Nobody yet knew how long the trip would take.

Anna wrote “12:20” and handed it to Maksym. He passed the time on to Solomiia.

“End of shift.” Iryna took the driver’s card from him. “I’m driving now.”

Anna was already holding out another note to Maksym.

“Why me?” he asked.

In the first model a phone stores incoming messages in a list called `inbox`. Before running the code, point to the phone that will receive the note. Run all four Python blocks in order in one session.

```python
class Phone:
    def __init__(self):
        self.inbox = []

    def receive(self, message):
        self.inbox.append(message)


class Restaurant:
    def __init__(self, driver):
        self.driver = driver

    def change(self, time):
        self.driver.receive(time)


first = Phone()
replacement = Phone()
driver = first
kitchen = Restaurant(driver)
driver = replacement
kitchen.change("12:35")
print(first.inbox, driver.inbox)
```

```text
['12:35'] []
```

“But I changed the driver.”

“Where?” Iryna asked.

Anna touched the line `driver = replacement`. Then she found `self.driver`. The variable at the dispatch desk pointed to the new phone. The restaurant still held the old reference.

“Fine. We’ll start a group chat. Everyone will see everything.”

This time they laid the notes in the middle of the table.

| Time sent | From | Message |
|---|---|---|
| 12:02 | Kitchen | We can hand it over at 12:20 |
| 12:03 | Kitchen | Running late. Make that 12:35 |
| 12:04 | Driver | Confirmed |

“When does my lunch leave?” Solomiia asked.

“12:35. That’s the last time in the chat.”

“I was replying to the first note,” Iryna said. “I’ve only just seen the second.”

Anna moved “Confirmed” beneath the first line. Now it was clear. Until Iryna shuffled the cards again.

“Then everyone will have to write down the latest time, who’s driving now and which message they answered.”

Anna tried to fit all that onto the kitchen’s card. She copied it onto the driver’s. She stopped at the third.

“Why should Olena keep track of our shift changes? She just wants to know when her lunch is leaving. But if we don’t tell her which note is out of date, how will she know which one to trust?”

Every message was on the table. Anna couldn’t stand behind a single promise.

> If you were playing Olena, what one message would you want to receive? Which two facts would you need before you could send it?

Maksym pulled a fourth card out from under the envelope.

“Who do I get to be now? You’ve taken my driver away.”

“Just sit there with a pencil for a moment. When I give you a time, put a number beside it and pass it to Iryna. Iryna, give him back the number of the proposal you’re confirming.”

“What do I pass on to Solomiia?” Maksym asked.

“Wait. You’ve got the latest number right in front of you. You can check that it matches. And that the person replying is the one driving now. Only then tell us both the time.”

Anna looked down at her card. All the kitchen had left to do was “Propose a time”. The driver had to answer a specific proposal. Solomiia finally put down her pencil.

“I think we just hired Maksym,” she said.

“For one order,” Anna added.

The object Anna put in charge of coordinating the other participants is called a **Mediator**. Each participant knows how to contact it. The rules for deciding whom to inform, when and under what conditions now live in one place.

## Everybody talks through the dispatch office

One `Dispatch` object handles one practice order. It creates three `Party` instances. Each inherits its own inbox and the `receive` method from `Phone`. The `send` method passes the sender itself, an event name and a value to dispatch.

Trace three fields. `version` numbers the proposals. `pending` holds the latest proposal awaiting a reply. `confirmed` holds the last agreement. A new proposal alone doesn’t change that agreement.

> The driver confirms the first proposal, then the second, then the second again. How many times will Olena see a time? What will the kitchen receive?

```python
class Party(Phone):
    def __init__(self, dispatch):
        super().__init__()
        self.dispatch = dispatch

    def send(self, event, value):
        return self.dispatch.notify(self, event, value)


class Dispatch:
    def __init__(self):
        self.kitchen = Party(self)
        self.driver = Party(self)
        self.customer = Party(self)
        self.version = 0
        self.pending = None
        self.confirmed = None

    def notify(self, sender, event, value):
        if sender is self.kitchen and event == "propose":
            self.version += 1
            self.pending = (self.version, value)
            self.driver.receive(self.pending)
            return self.version

        if sender is self.driver and event == "confirm":
            if self.pending is None or value != self.version:
                return False
            self.confirmed = self.pending
            self.pending = None
            self.kitchen.receive(self.confirmed)
            self.customer.receive(self.confirmed)
            return True

        raise ValueError("unexpected sender or event")


trip = Dispatch()
kitchen, driver, customer = trip.kitchen, trip.driver, trip.customer
v1 = kitchen.send("propose", "12:20")
v2 = kitchen.send("propose", "12:35")
print(driver.inbox)
print(driver.send("confirm", v1), customer.inbox)
print(driver.send("confirm", v2), customer.inbox)
print(driver.send("confirm", v2), kitchen.inbox)
```

```text
[(1, '12:20'), (2, '12:35')]
False []
True [(2, '12:35')]
False [(2, '12:35')]
```

The driver has two proposals. By the time the driver returns number 1, dispatch is waiting for 2. Returning `False` leaves proposal 2 open. When it’s confirmed, the kitchen and Olena receive the same pair. There’s nothing left to confirm on the next attempt because `pending` is empty.

“Now let’s take your driver away,” Iryna said.

### Replacing the driver without changing the kitchen

Change drivers while a proposal is still open. The new driver should receive it without the restaurant having to ask twice. The previous driver remembers the right number. Is that enough to confirm departure?

```python
class ReliefDispatch(Dispatch):
    def replace_driver(self):
        self.driver = Party(self)
        if self.pending is not None:
            self.driver.receive(self.pending)
        return self.driver


trip = ReliefDispatch()
restaurant = trip.kitchen
old = trip.driver
ticket = restaurant.send("propose", "12:40")
new = trip.replace_driver()

print(new.inbox)
try:
    old.send("confirm", ticket)
except ValueError:
    print("rejected")
print(trip.customer.inbox)
print(new.send("confirm", ticket))
print(trip.customer.inbox)
```

```text
[(1, '12:40')]
rejected
[]
True
[(1, '12:40')]
```

The old driver still has a reference to dispatch but is no longer its current driver. The check `sender is self.driver` compares object identity. The proposal number and the sender’s identity answer different questions. An unexpected role raises `ValueError` in this exercise. A stale confirmation from the current driver returns `False`.

Compare blocks one and three. The restaurant used to keep the driver’s phone number. Now it just calls `restaurant.send("propose", "12:40")`. We added reassignment to dispatch and left `Party` untouched.

### Two deliveries, both with proposal 1

Solomiia tried confirming her own order using the customer’s card. She also wanted to know whether a second dispatch desk issuing proposal 1 could change the earlier delivery.

```python
other = Dispatch()
assert other.driver.send("confirm", 1) is False
v = other.kitchen.send("propose", "13:00")

try:
    other.customer.send("confirm", v)
except ValueError:
    print("rejected")
else:
    raise AssertionError("wrong sender")

assert other.pending == (1, "13:00")
assert other.customer.inbox == []
assert other.driver.send("confirm", v)
print(other.customer.inbox)
print(trip.customer.inbox)
```

```text
rejected
[(1, '13:00')]
[(1, '12:40')]
```

Numbers are local to an order. In a distributed system messages also need an order ID and a verified sender. Here `is` works with objects in one process. Lists simulate message delivery. No real calls are made.

## Mediator: roles and diagram

| What changes | Who needs to know |
|---|---|
| The kitchen estimates when food will be ready | Kitchen |
| The driver decides whether the time works | Driver |
| Someone must match sender and proposal and notify both sides | Dispatch |
| Olena wants the time in larger type | Olena’s app |

Dependencies remain. Each participant depends on the agreement with dispatch, and dispatch knows the roles. Six participants who all hold references to one another have 6 × 5 = 30 directed references. With a two-way link to a central coordinator, there are 6 going in and 6 coming back. With three participants both designs have six. Even then, replacing a driver no longer requires the restaurant to update a phone number.

```mermaid
sequenceDiagram
    participant K as Kitchen
    participant M as Dispatch
    participant D as Driver
    participant C as Olena
    K->>M: propose 12:20
    M->>D: 1, 12:20
    K->>M: propose 12:35
    M->>D: 2, 12:35
    D->>M: confirm 1
    M-->>D: False
    D->>M: confirm 2
    M->>K: 2, 12:35
    M->>C: 2, 12:35
    M-->>D: True
```

```mermaid
classDiagram
    class Dispatch {
        +version
        +pending
        +confirmed
        +notify(sender, event, value)
    }
    class ReliefDispatch {
        +replace_driver()
    }
    class Party {
        +send(event, value)
    }
    class Phone {
        +inbox
        +receive(message)
    }
    Phone <|-- Party
    Dispatch <|-- ReliefDispatch
    Dispatch --> "3" Party : current roles
    Party --> Dispatch : dispatch
```

### Mediator, Facade or Observer?

“[Facade](../structural/facade.md#two-coffees) had one entry point too,” Anna recalled. “There I wanted the till to place an order in one call. Here the kitchen and driver take turns starting conversations. What happened on the previous turn determines what we do with the next one.”

If statistics and a display board update independently after confirmation, [Observer](observer.md) fits those reactions. The mediator still decides whether departure has been confirmed.

## Check your understanding

1. **Theatre.** The director changes an actor’s entrance. Lighting and sound need to respond when the actor appears. Who collects readiness confirmations and gives the cue? Should that person also set the brightness of the spotlight?
2. **Online class.** A student raises her hand and immediately leaves the room. Who removes her from the queue and gives the next student a turn? Do participants need references to each other’s microphones?
3. **Flood map.** A hydrologist selects another hour. The map and chart are waiting for 13:00, but the last raster to arrive is for 12:00. Who decides whether to show it?

<details markdown="1">
<summary>Compare your division of responsibilities with Anna’s</summary>

A stage manager can coordinate the cues. Lighting settings stay with the lighting technician.

The room coordinator knows the queue and who’s present. It removes the student who left and gives the next person a turn. Each participant controls their own microphone.

The view coordinator checks the time and current request number. It can keep the older raster separately, but mustn’t show it under a 13:00 label. If the same coordinator starts computing flood depth and drawing the legend, split those tasks out.

</details>

**Change one requirement.** When the confirmed time moves by more than 30 minutes, support should get one message. Where would you save the previous time before updating `confirmed`? Test the first confirmation, shifts of exactly 30 and 31 minutes, and a repeated reply. Convert times to minutes from the start of the same day before comparing them.

On Thursday at ten Anna found Maksym on the bench. His book lay open at page 83.

“Did Solomiia lend you that?” Anna recognised the owl.

“Taras did. He asked me to tell her he hasn’t read the last line.”

“He could tell her himself.”

“That’s what I thought.”

Anna took out her phone. Solomiia had already written. “He called me. Said he’d wait for me to read it aloud.”

Maksym moved over to make room.

“Do we need anyone to help us agree on something today?”

Anna sat down and took hold of half the book.

“Hold your end. I’ll read.”

Afterwards Anna went back to Bread Basket. Iryna was coming over with examples for a workshop. On the way she forwarded a question from Olena. “I changed my basket three times. Can I put it back the way it was when I first opened the menu?”

**Next.** What should the basket itself save so it can restore its earlier state? [Memento](memento.md#opening).

<!-- links -->

## Related pages and links

- **In this book:** [Observer Pattern in Python: Example with Events](observer.md) · [Facade Pattern in Python: Example and UML](../structural/facade.md) · [Domain Events and the Transactional Outbox Pattern in Python](../architecture/domain_events.md)
- **Python Fundamentals:** [Service and aggregate — dispatch a paid order](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_service_aggregate/)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/mediator)
