---
title: "Facade pattern in Python"
description: "The Facade pattern in Python: one simple entrance to a complex subsystem. UML, an example and the line between a facade and a god object."
---

# Facade pattern in Python

| Card | |
|---|---|
| **Intent** | Give one simple entrance to a complex subsystem |
| **Task in "Smachno + Taxi"** | Placing an order involves the restaurant's stock, the payment, the kitchen, the search for a driver and the notifications. The "Order" button, the bot and the API must all do it in the same way and know nothing about the five subsystems |
| **Participants** | `Facade` (knows whom to call and in what order); the subsystem classes (they work without the facade too); the client (knows only the facade) |
| **When to use it** | several clients repeat the same sequence of calls; you need to hide the complexity of a library |
| **When not to use it** | the facade is turning into a "god object" that does everything and knows everything: split it into several |
| **The Pythonic way** | a module or a function of the service layer: `place_order(...)` (section [“Architecture patterns in Python”](../architecture/index.md), Service Layer) |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Client
    class Facade {
        +operation()
    }
    Client --> Facade
    Facade --> SubsystemA
    Facade --> SubsystemB
    Facade --> SubsystemC
```

**In "Smachno + Taxi":**

```mermaid
sequenceDiagram
    actor C as Client
    participant F as OrderFacade
    participant S as Stock
    participant P as Payments
    participant K as Kitchen
    participant D as Drivers
    C->>F: place_order("Olena", ["borscht"], 120)
    activate F
    F->>S: reserve(["borscht"])
    F->>P: charge("Olena", 120)
    F->>K: cook(["borscht"])
    F->>D: assign()
    D-->>F: "Taras"
    F-->>C: "order accepted, your driver is Taras"
    deactivate F
```

```python
class Stock:
    def reserve(self, dishes):
        print("stock: reserved", ", ".join(dishes))


class Payments:
    def charge(self, customer, amount):
        print(f"payment: {customer} −{amount} UAH")


class Kitchen:
    def cook(self, dishes):
        print("kitchen: cooking", len(dishes), "dishes")


class Drivers:
    def assign(self):
        return "Taras"


class OrderFacade:
    def __init__(self):
        self.stock, self.payments = Stock(), Payments()
        self.kitchen, self.drivers = Kitchen(), Drivers()

    def place_order(self, customer, dishes, amount):   # one entrance
        self.stock.reserve(dishes)
        self.payments.charge(customer, amount)
        self.kitchen.cook(dishes)
        driver = self.drivers.assign()
        return f"order accepted, your driver is {driver}"


print(OrderFacade().place_order("Olena", ["borscht", "uzvar"], 155))
```

> 🤔 **Predict first:** the bank declines the payment and `charge` raises an exception. What has already happened by then?

```text
stock: reserved borscht, uzvar
payment: Olena −155 UAH
kitchen: cooking 2 dishes
order accepted, your driver is Taras
```

<details markdown="1">
<summary>Check yourself</summary>

The dishes are reserved in stock, and the kitchen has not started cooking. The reservation stays unless the facade releases it.

</details>

## Check your understanding

<details markdown="1">
<summary>After the payment you also have to send an SMS. How many places change if people order through the site, a bot and an API?</summary>

One: `place_order`. All three clients call the facade.

</details>

<details markdown="1">
<summary>Is it forbidden to call <code>Kitchen</code> directly?</summary>

No. A facade gives a convenient entrance, but it does not lock the subsystem.

</details>

<details markdown="1">
<summary>How do you notice that a facade has become a god object?</summary>

People change it for different reasons: payments today, reports tomorrow, then the driver schedule. Split it by use case.

</details>

<!-- links -->

## Related pages and links

- **In this book:** [Adapter pattern in Python](adapter.md) · [Service Layer in Python: one use case for every entrance](../architecture/service_layer.md) · [Adapter vs Decorator vs Proxy vs Facade](comparison.md)
- **Python Fundamentals:** [Facade — one request to the dispatcher](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_facade/)
- **Notes Chat App (Django):** [Django Services — the business logic layer](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_services_full/)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/facade)
