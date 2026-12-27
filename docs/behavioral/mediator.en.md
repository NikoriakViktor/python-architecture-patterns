---
title: "Mediator Pattern in Python: Example and UML"
description: "The Mediator pattern in Python: objects talk through one center, not each with each. An example, a UML diagram and the limits of the pattern."
---

# Mediator Pattern in Python: Example and UML

**In short.** A mediator gathers the communication between objects in one place. The restaurant, the driver and the customer do not know about each other, they turn to the dispatch office, and only it knows the order of actions. If the mediator keeps growing, move to events.

The restaurant cooks, the driver delivers, the customer waits. At first they were simply introduced to each other: each one holds a reference to the one to call.

```python
class SimpleDriver:
    def pick_up(self):
        print("driver: on my way")


class SimpleRestaurant:
    def __init__(self, driver, customer=None):
        self.driver, self.customer = driver, customer

    def ready(self):
        self.driver.pick_up()
        # added later
        self.customer.tell("the dish is ready")


try:
    SimpleRestaurant(SimpleDriver()).ready()
except AttributeError as error:
    print("AttributeError:", error)

for people in (3, 4, 6):
    print("parties:", people, "| links:", people * (people - 1))
```

```text
driver: on my way
AttributeError: 'NoneType' object has no attribute 'tell'
parties: 3 | links: 6
parties: 4 | links: 12
parties: 6 | links: 30
```

> 🤔 **Predict first:** the driver has already left, and the restaurant crashed because it did not know the customer. Does the restaurant really have to know whom to tell and what?

It is enough for it to say: "ready". Who reacts is decided by someone in the middle. That is how a real taxi service works: drivers do not call each other, they call the dispatcher.

## Everybody talks through the dispatch office

```python
class Dispatch:                                   # Mediator
    def __init__(self):
        self.parties = {}

    def register(self, party):
        self.parties[party.role] = party
        party.dispatch = self

    def notify(self, sender, event):              # all the logic of the links is here
        if event == "order":
            self.parties["restaurant"].receive("cook")
        elif event == "ready":
            self.parties["driver"].receive("pick up from the restaurant")
        elif event == "delivered":
            self.parties["customer"].receive("rate the ride")


class Party:                                      # Colleague
    def __init__(self, role):
        self.role, self.dispatch = role, None

    def send(self, event):
        print(f"{self.role} → dispatch office: {event}")
        self.dispatch.notify(self, event)

    def receive(self, event):
        print(f"   dispatch office → {self.role}: {event}")


dispatch = Dispatch()
customer, restaurant, driver = Party("customer"), Party("restaurant"), Party("driver")
for party in (customer, restaurant, driver):
    dispatch.register(party)

customer.send("order")
restaurant.send("ready")
driver.send("delivered")
```

> 🤔 **Predict first:** the restaurant says the order is ready. How does it know which driver to call?

```text
customer → dispatch office: order
   dispatch office → restaurant: cook
restaurant → dispatch office: ready
   dispatch office → driver: pick up from the restaurant
driver → dispatch office: delivered
   dispatch office → customer: rate the ride
```

<details markdown="1">
<summary>Check yourself</summary>

It does not. It tells the dispatch office, and `Dispatch.notify` decides who gets the message.

</details>

The participants do not know about each other, only about the dispatch office. A new participant (the support team) changes only `Dispatch`.

The dispatch office in this role is called a **mediator**.

## Mediator: roles and diagram

| Card | |
|---|---|
| **Intent** | Instead of calling each other directly ("everyone with everyone"), objects communicate through one coordinator |
| **Task in "Smachno + Taxi"** | The customer, the restaurant, the driver and the support team must react to each other's actions. If everyone knows everyone, 4 participants give 12 links, and a new participant breaks all of them |
| **Participants** | `Mediator` (the dispatch office: knows everyone and decides what to pass to whom); `Colleague` (a participant: knows only the mediator) |
| **When to use** | many objects with tangled calls to each other: a form whose fields depend on one another; a chat room; a dispatch office |
| **When not to use** | the mediator grows into a "god object": split it or move to events (Observer, Message Bus) |
| **Pythonic** | the same; often the mediator is a use case or a message bus |
| **Layer** | use cases |

A **communication** diagram (UML communication diagram) shows how the number of links goes down:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph BEFORE ["without a mediator"]
        K1["Customer"] <--> R1["Restaurant"]
        K1 <--> D1["Driver"]
        R1 <--> D1
        K1 <--> S1["Support"]
        R1 <--> S1
        D1 <--> S1
    end
    subgraph AFTER ["with a mediator"]
        M["Dispatch office"]
        K2["Customer"] <--> M
        R2["Restaurant"] <--> M
        D2["Driver"] <--> M
        S2["Support"] <--> M
    end
    BEFORE ~~~ AFTER

    class K1,R1,D1,S1 error
    class M warning
    class K2,R2,D2,S2 success
```

```mermaid
classDiagram
    direction LR
    class Dispatch {
        +register(participant)
        +notify(sender, event)
    }
    class Participant {
        +str name
        -Dispatch dispatch
        +receive(event)
    }
    Dispatch o-- "1..*" Participant
    Participant --> Dispatch
    Participant <|-- Restaurant
    Participant <|-- Driver
    Participant <|-- Customer
```

## Check your understanding

<details markdown="1">
<summary>How many directed links do 6 participants have if everyone knows everyone? And with a mediator?</summary>

6 × 5 = 30. With a mediator each one knows only the dispatch office: 6 references.

</details>

<details markdown="1">
<summary>The driver was never registered, and the restaurant sends "ready". What happens?</summary>

`KeyError` inside `notify`: `parties` has no such role. At least there is only one place to look for the mistake.

</details>

<details markdown="1">
<summary>When is it better to switch to events?</summary>

When `notify` grows a long `if/elif` and the reactions do not depend on each other. Then everyone subscribes to the event they need.

</details>

**Change one requirement.** If a dish takes longer than half an hour, somebody has to phone the customer. Whose rule is it: the restaurant's, the driver's or the dispatch office's?

**What comes next.** A mediator runs the conversation. And if you need to put everything back as it was: [memento](memento.md).

<!-- links -->

## Related pages and links

- **In this book:** [Observer Pattern in Python: Example with Events](observer.md) · [Facade Pattern in Python: Example and UML](../structural/facade.md) · [Domain Events and the Transactional Outbox Pattern in Python](../architecture/domain_events.md)
- **Python Fundamentals:** [Service and aggregate — dispatch a paid order](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_service_aggregate/)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/mediator)
