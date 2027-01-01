---
title: "Strategy Pattern in Python: Example Instead of if/elif"
description: "The Strategy pattern in Python: interchangeable algorithms instead of if/elif, a class or a function as an argument, UML and Strategy vs State."
---

# Strategy Pattern in Python: Example Instead of if/elif

**In short.** A strategy moves each way to calculate something into its own function or class with the same call. The needed way is passed from outside, so a new one is added without edits in the old code. In Python a strategy is often a function, like `key=` in `sorted`.

A month after [the first rate change](../foundations/what_is_a_pattern.md), Marta Petrivna brought Anna the amendment the charity had agreed with the carrier.

“Those five kilometres in the rain at night. What did you get?” Anna asked.

“Thirty extra for rain, whatever the hour. The night rate applies to the drive. So seventy-two plus thirty.”

“Good thing I asked. I had a hundred and eight.”

Now Marta Petrivna wanted the night surcharge to work **on top of any** base tariff. To test the design Anna picked two base tariffs and set the rain payment aside. She deliberately changed the sample figures to a fixed 40 for partners and a 50% night surcharge. Would the code still work if those figures changed again? Here is how the old branching approach would look.

```python
def cost(kind, km):
    if kind == "per_km":
        return round(km * 12)
    elif kind == "partner":
        return 40
    elif kind == "per_km_night":
        return round(km * 12 * 1.5)
    elif kind == "partner_night":
        return 60
    raise ValueError(kind)


print(cost("per_km_night", 7.5), cost("partner_night", 7.5))
tariffs, surcharges = 4, 3
print("branches for all the combinations:", tariffs * surcharges)
```

```text
135 60
branches for all the combinations: 12
```

> 🤔 **Predict first:** why did somebody have to work out "partner at night" on paper and write it down as 60? What should the night tariff receive to work it out by itself?

Another tariff. If every tariff is a thing with the same method `cost`, you can give it to an order, replace it and even wrap it in another one.

## A tariff you can pass around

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

Interchangeable ways to do the same thing are called **strategies**. The order does not ask which tariff it is. It asks it to calculate.

## Strategy or State

**State or Strategy?** The structure is the same: the context delegates to an object. But **the client chooses the strategy**, and a strategy does not know about the others, while **a state changes itself** (`order.state = Cooking()`) and knows where to go next.

## Strategy: roles and diagram

| Card | |
|---|---|
| **Intent** | A family of interchangeable algorithms behind one interface; the algorithm is chosen and replaced while the program runs |
| **Task in "Smachno + Taxi"** | The same task as in section [“What Is a Design Pattern? The 23 GoF Patterns Explained”](../foundations/what_is_a_pattern.md): the delivery price by distance, a fixed one for partners, one with a night surcharge. A new tariff should not touch the order code |
| **Participants** | `Context` (the order: holds a strategy and delegates the calculation to it); `Strategy` (the interface `cost(km)`); `ConcreteStrategy` (a tariff) |
| **When to use** | several versions of one algorithm, chosen by a setting or by data; an `if/elif` that chooses a formula |
| **When not to use** | there is only one version: do not invent an interface in advance |
| **Pythonic** | **a function as an argument**: `key=` in `sorted`, `min`, `max` is a Strategy |
| **Layer** | entities (rules) |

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

**Change one requirement.** The tariff must also depend on the weather, which an outside service knows. Do you pass the weather to `cost`, to the constructor, or ask the service inside?

**What comes next.** A strategy replaces the whole way of doing something. And if the order of the steps is shared and only the details differ: [template method](template_method.md).

<!-- links -->

## Related pages and links

- **In this book:** [State Pattern in Python: State Machine Example](state.md) · [Template Method Pattern in Python: Example and UML](template_method.md) · [Functions Instead of Classes in Python: Callable and partial](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Strategy — choose a discount at checkout](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_strategy/)
- **Python documentation:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [functional programming](https://docs.python.org/3/howto/functional.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/strategy)
