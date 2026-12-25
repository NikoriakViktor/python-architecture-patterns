---
title: "Strategy pattern in Python"
description: "The Strategy pattern in Python: interchangeable algorithms instead of if/elif, as a class or as a function argument."
---

# Strategy pattern in Python

| Card | |
|---|---|
| **Intent** | A family of interchangeable algorithms behind one interface; the algorithm is chosen and replaced while the program runs |
| **Task in "Smachno + Taxi"** | The same task as in section [“What is a design pattern?”](../foundations/what_is_a_pattern.md): the delivery price by distance, a fixed one for partners, one with a night surcharge. A new tariff should not touch the order code |
| **Participants** | `Context` (the order: holds a strategy and delegates the calculation to it); `Strategy` (the interface `cost(km)`); `ConcreteStrategy` (a tariff) |
| **When to use** | several versions of one algorithm, chosen by a setting or by data; an `if/elif` that chooses a formula |
| **When not to use** | there is only one version: do not invent an interface in advance |
| **Pythonic** | **a function as an argument**: `key=` in `sorted`, `min`, `max` is a Strategy |
| **Layer** | entities (rules) |

**State or Strategy?** The structure is the same: the context delegates to an object. But **the client chooses the strategy**, and a strategy does not know about the others, while **a state changes itself** (`order.state = Cooking()`) and knows where to go next.

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Context {
        -Strategy strategy
        +set_strategy(strategy)
        +do_work()
    }
    class Strategy {
        <<interface>>
        +execute(data)
    }
    Client ..> Context
    Client ..> ConcreteStrategyA : chooses
    Context o-- Strategy
    Strategy <|.. ConcreteStrategyA
    Strategy <|.. ConcreteStrategyB
```

**In "Smachno + Taxi"**, classes and functions side by side:

```python
from typing import Protocol, Callable


class Tariff(Protocol):
    def cost(self, km: float) -> int: ...


class PerKm:
    def cost(self, km):
        return round(km * 12)


class Partner:
    def cost(self, km):
        return 40


class Night:
    def __init__(self, base: Tariff):         # a strategy can wrap another one
        self.base = base

    def cost(self, km):
        return round(self.base.cost(km) * 1.5)


class Delivery:
    def __init__(self, km, tariff: Tariff):
        self.km, self.tariff = km, tariff

    def price(self):
        return self.tariff.cost(self.km)


for tariff in (PerKm(), Partner(), Night(PerKm())):
    print(type(tariff).__name__, Delivery(7.5, tariff).price())

# Pythonic: a strategy = a function
Rule = Callable[[float], int]
weekend: Rule = lambda km: round(km * 10)
print("weekend", weekend(7.5))

drivers = [("Taras", 4.9, 3.1), ("Maria", 4.7, 1.2), ("Oleksii", 5.0, 6.0)]
print(min(drivers, key=lambda d: d[2])[0])      # the "nearest" strategy
print(max(drivers, key=lambda d: d[1])[0])      # the "best rating" strategy
```

> 🤔 **Predict first:** 7.5 km cost 90 UAH with `PerKm`. What does `Night(PerKm())` show, and what would `Night(Partner())` give?

```text
PerKm 90
Partner 40
Night 135
weekend 75
Maria
Oleksii
```

<details markdown="1">
<summary>Check yourself</summary>

135 and 60. `Night` does not know the formula inside. It only multiplies someone else's result by 1.5.

</details>

## Check your understanding

<details markdown="1">
<summary>Who should decide that the night tariff applies now?</summary>

The code that creates `Delivery`: a use case or a factory. If `Delivery` looks at the clock itself, the `if/elif` comes back.

</details>

<details markdown="1">
<summary>Can you pass the function <code>weekend</code> to <code>Delivery</code>?</summary>

Not to this version: it calls `self.tariff.cost(...)`, and a function gives `AttributeError`. For functions, `price` would have to call `self.tariff(self.km)`.

</details>

<details markdown="1">
<summary>Where have you already used a strategy without naming it?</summary>

In `sorted(..., key=...)`: the sorting is the same, and you pass the rule of comparison.

</details>

<!-- links -->

## Related pages and links

- **In this book:** [State pattern in Python: a finite state machine](state.md) · [Template Method pattern in Python](template_method.md) · [Functions instead of classes in Python patterns](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Strategy — choose a discount at checkout](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_strategy/)
- **Python documentation:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [functional programming](https://docs.python.org/3/howto/functional.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/strategy)
