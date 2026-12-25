---
title: "Mediator pattern in Python"
description: "The Mediator pattern in Python: objects talk through one centre instead of all to all. UML, code and limits."
---

# Mediator pattern in Python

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

```text
customer → dispatch office: order
   dispatch office → restaurant: cook
restaurant → dispatch office: ready
   dispatch office → driver: pick up from the restaurant
driver → dispatch office: delivered
   dispatch office → customer: rate the ride
```

The participants do not know about each other, only about the dispatch office. A new participant (the support team) changes only `Dispatch`.

<!-- links -->

## Related pages and links

- **In this book:** [Observer pattern in Python: events and subscribers](observer.md) · [Facade pattern in Python](../structural/facade.md) · [CQRS, domain events and a message bus in Python](../architecture/cqrs_and_events.md)
- **Python Fundamentals:** [Service and aggregate — dispatch a paid order](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_service_aggregate/)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/mediator)
