---
title: "Chain of Responsibility Pattern in Python: Example and UML"
description: "The Chain of Responsibility pattern in Python: independent checks one after another, stopping the chain, UML and a list of functions."
---

# Chain of Responsibility Pattern in Python: Example and UML

**In short.** A chain of responsibility passes a request from handler to handler. Each one either answers or passes it on, so checks can be added and reordered without touching the others. In Python it is often just a list of functions and a loop that stops at the first error.

Before accepting an order, "Smachno" checks whether the restaurant is open and whether the address is close enough. Anna nested the checks one inside another. Then Iryna asked to add the payment.

```python
def accept_nested(order):
    if 10 <= order["hour"] < 22:
        if order["km"] <= 15:
            if order["paid"]:
                return "accepted"
            return "the payment failed"
        return "the address is outside the zone"


print(accept_nested({"hour": 13, "km": 4, "paid": False}))
print(accept_nested({"hour": 23, "km": 4, "paid": True}))
```

```text
the payment failed
None
```

> 🤔 **Predict first:** at night the customer got `None` instead of an answer. What do you have to do to move the payment check to the first place? How many lines change?

Almost all of them: in nested `if`s the order is written with indentation. Yet the checks have nothing to do with each other. Each could be a separate link: it either stops the order or passes it on.

## Each check apart, the order apart

```python
class Check:
    def __init__(self):
        self.next = None

    def then(self, handler):                  # build the chain: a.then(b).then(c)
        self.next = handler
        return handler

    def handle(self, order):
        problem = self.check(order)
        if problem:
            return f"rejected: {problem}"
        return self.next.handle(order) if self.next else "accepted"


class RestaurantOpen(Check):
    def check(self, order):
        return None if 10 <= order["hour"] < 22 else "the restaurant is closed"


class InZone(Check):
    def check(self, order):
        return None if order["km"] <= 15 else "the address is outside the zone"


class Paid(Check):
    def check(self, order):
        return None if order["paid"] else "the payment did not go through"


chain = RestaurantOpen()
chain.then(InZone()).then(Paid())

print(chain.handle({"hour": 13, "km": 4, "paid": True}))
print(chain.handle({"hour": 23, "km": 4, "paid": True}))
print(chain.handle({"hour": 13, "km": 30, "paid": False}))
```

> 🤔 **Predict first:** the third order has two problems: the address is outside the zone and the payment failed. How many reasons does the customer see?

```text
accepted
rejected: the restaurant is closed
rejected: the address is outside the zone
```

<details markdown="1">
<summary>Check yourself</summary>

One. `InZone` returns a refusal, and the request never reaches `Paid`.

</details>

This is a **chain of responsibility**. The order of the checks is now visible in the one line where the links are joined.

## Shorter: a list of functions

> 🤔 **Predict first:** every link stores only a reference to the next one. What in Python already knows how to keep things in order?

**Pythonic**: a list of functions:

```python
CHECKS = [
    lambda o: None if 10 <= o["hour"] < 22 else "the restaurant is closed",
    lambda o: None if o["km"] <= 15 else "the address is outside the zone",
]


def accept(order):
    for check in CHECKS:
        if problem := check(order):
            return f"rejected: {problem}"
    return "accepted"


print(accept({"hour": 13, "km": 30}))
```

```text
rejected: the address is outside the zone
```

## Chain of Responsibility: roles and diagram

| Card | |
|---|---|
| **Intent** | Pass a request along a chain of handlers; each one decides for itself whether to process it, reject it or pass it on |
| **Task in "Smachno + Taxi"** | Before an order is accepted: is the restaurant open? is the address in the delivery zone? did the payment go through? Checks get added and change places |
| **Participants** | `Handler` (the interface `handle(request)` + a reference to the next one); `ConcreteHandler` (one check); the client (knows only the first handler) |
| **When to use** | several independent processing steps whose order and set change: validation, middleware in Django/FastAPI, logging filters |
| **When not to use** | there are two steps and they do not change: plain `if` statements are enough |
| **Pythonic** | a list of functions and a loop; the first one that returns an error stops the chain |
| **Layer** | adapters (middleware) and use cases (validation) |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Handler {
        <<abstract>>
        -Handler next
        +set_next(handler) Handler
        +handle(request)
    }
    Client --> Handler
    Handler --> Handler : next
    Handler <|-- ConcreteHandlerA
    Handler <|-- ConcreteHandlerB
```

**In "Smachno + Taxi":**

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    R["order"] --> H1{"restaurant<br>open?"}
    H1 -- yes --> H2{"address<br>in the zone?"}
    H2 -- yes --> H3{"payment<br>went through?"}
    H3 -- yes --> OK["accepted"]
    H1 -- no --> X["rejected"]
    H2 -- no --> X
    H3 -- no --> X

    class R step
    class H1,H2,H3 decision
    class OK success
    class X error
```

## Check your understanding

<details markdown="1">
<summary>How do you show all the reasons at once?</summary>

Do not stop at the first one: go through the whole list of checks and collect the answers that are not `None`.

</details>

<details markdown="1">
<summary>Why does <code>then</code> return <code>handler</code> and not <code>self</code>?</summary>

So that the next `then` attaches to the last link. With `self` the third check would overwrite the second.

</details>

<details markdown="1">
<summary>What is wrong with <code>chain = RestaurantOpen().then(InZone())</code>?</summary>

`then` returns `InZone`, so `chain` holds the second link, and the check of the opening hours is lost. Keep the first handler separately.

</details>

**Change one requirement.** Regular customers may pay after the delivery. A new link, or a change in `Paid`?

**What comes next.** Here a request travels from link to link. And if the action itself must be stored and later undone: [command](command.md).

<!-- links -->

## Related pages and links

- **In this book:** [Decorator Pattern in Python: Example and @decorator](../structural/decorator.md) · [Command Pattern in Python: Undo and History Example](command.md)
- **Python Fundamentals:** [Pipeline — why step order matters](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_04_pipeline/)
- **News Hub (FastAPI):** [Middleware: Layers around the App](https://nikoriak.dev/news_hub/en/06_middleware_cache_jobs/middleware/)
- **Python documentation:** [functional programming](https://docs.python.org/3/howto/functional.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/chain-of-responsibility)
