---
title: "Builder Pattern in Python: Example, UML and dataclass"
description: "The Builder pattern in Python: a complex object step by step, a check that it is complete, UML and cases when a dataclass is enough."
---

# Builder Pattern in Python: Example, UML and dataclass

**In short.** A builder assembles a complex object step by step and returns it only when it is complete. It is useful when there are many fields and the steps really are spread over time. For three to five fields in Python it is simpler to take a `@dataclass` with keyword arguments.

An order grows new fields: restaurant, dishes, address, promo code, comment, "contactless". Anna adds them to the constructor one by one.

```python
class SimpleOrder:
    def __init__(self, restaurant, items, address=None, promo=None, comment=None):
        self.restaurant, self.items = restaurant, items
        self.address, self.promo, self.comment = address, promo, comment


order = SimpleOrder("Pizza Podil", [("Margherita", 210)], "SMACHNO50", "5 Khoryva St")
print("the courier goes to:", order.address)
```

```text
the courier goes to: SMACHNO50
```

Two strings are swapped, and the courier is looking for a street called SMACHNO50. The first thought is to name the arguments. That really cures the confusion:

```python
order = SimpleOrder("Pizza Podil", items=[], promo="SMACHNO50")
print("dishes:", len(order.items), "| address:", order.address)
```

```text
dishes: 0 | address: None
```

> 🤔 **Predict first:** the argument names are right now, but an order with no dishes and no address still exists. A customer really does choose dishes gradually. When exactly can you check that the order is complete?

Not at the beginning, because there is nothing yet, and not after every step. Only when the customer says "place the order". So you need two things: a draft that can be filled in, and a finished order that no longer changes.

## The draft is one thing, the order is another

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    restaurant: str
    items: tuple
    address: str
    discount: int = 0

    def total(self):
        return sum(price for _, price in self.items) - self.discount


class OrderBuilder:
    PROMOS = {"SMACHNO50": 50}

    def __init__(self):
        self._restaurant = None
        self._items = []
        self._address = None
        self._promo = None

    def from_restaurant(self, name):
        self._restaurant = name
        return self                       # return self → calls can be chained

    def add(self, dish, price):
        self._items.append((dish, price))
        return self

    def deliver_to(self, address):
        self._address = address
        return self

    def with_promo(self, code):
        self._promo = code
        return self

    def build(self):
        missing = [name for name, value in [("restaurant", self._restaurant),
                   ("dishes", self._items), ("address", self._address)] if not value]
        if missing:
            raise ValueError("missing: " + ", ".join(missing))
        discount = self.PROMOS.get(self._promo, 0)
        return Order(self._restaurant, tuple(self._items), self._address, discount)


order = (OrderBuilder()
         .from_restaurant("Pizza Podil")
         .add("Margherita", 210)
         .add("Lemonade", 60)
         .deliver_to("5 Khoryva St")
         .with_promo("SMACHNO50")
         .build())
print(order.restaurant, order.total())

def repeat_yesterday(builder):            # Director: a ready recipe of steps
    return (builder.from_restaurant("Borscht & Co")
            .add("Borscht", 120).add("Uzvar", 35)
            .deliver_to("12 Sichovykh Striltsiv St")
            .build())


print(repeat_yesterday(OrderBuilder()).total())

try:
    OrderBuilder().add("Borscht", 120).build()
except ValueError as error:
    print("ValueError:", error)
```

> 🤔 **Predict first:** the last call adds only borscht and asks for `build()` at once. What does the program print?

```text
Pizza Podil 220
155
ValueError: missing: restaurant, address
```

<details markdown="1">
<summary>Check yourself</summary>

`ValueError` with a list of what is missing: the restaurant and the address. The program did not create an incomplete order.

</details>

An incomplete order cannot exist: before `build()` there is only the builder, and after it there is a complete, immutable `Order`. `repeat_yesterday` plays the role of the **Director**: it knows the *order* of the steps but not how the builder carries them out. The `build()` method here is `get_result()` from the canonical diagram.

An object that assembles another object step by step and hands it over only when it is ready is called a **builder**.

## When a dataclass is enough

If all the parts are known at once, you do not need a draft. The check can go into `__post_init__`, and the fields are named in the call:

```python
from dataclasses import dataclass


# named arguments only
@dataclass(frozen=True, kw_only=True)
class QuickOrder:
    restaurant: str
    items: tuple
    address: str

    def __post_init__(self):
        if not self.items:
            raise ValueError("missing: dishes")


try:
    QuickOrder(restaurant="Pizza Podil", items=(), address="5 Khoryva St")
except ValueError as error:
    print("ValueError:", error)
```

```text
ValueError: missing: dishes
```

## Builder: roles and diagram

| Card | |
|---|---|
| **Intent** | Build a complex object **step by step** and get it only at the end, when it is complete and valid |
| **Task in "Smachno + Taxi"** | An order: the restaurant, the dishes (one or many), the address, and an optional promo code, comment and "contactless" flag. A constructor with 9 parameters is unreadable, and an order without an address must never appear at all |
| **Participants** | `Builder` (step methods that return `self`, and `build()`); `Product` (the finished immutable order); `Director` (optional: a ready recipe of steps, for example "repeat yesterday's order") |
| **When to use it** | many optional parts; integrity rules that can be checked only at the end; several representations from one process (an order → JSON, → a receipt) |
| **When not to use it** | 3–5 fields without complex rules: a `@dataclass` with default values and keyword arguments is already readable |
| **The Pythonic way** | `@dataclass(frozen=True)` + `__post_init__` for the checks; a Builder when the steps really happen one by one |

**The canonical GoF structure**, with the roles named as in the books:

```mermaid
classDiagram
    direction LR
    class Director {
        -Builder builder
        +construct()
    }
    class Builder {
        <<interface>>
        +reset()
        +build_part_a()
        +build_part_b()
    }
    class ConcreteBuilder {
        +build_part_a()
        +build_part_b()
        +get_result() Product
    }
    Director o-- Builder : directs the steps
    Builder <|.. ConcreteBuilder
    ConcreteBuilder ..> Product : constructs
    Client ..> Director
    Client ..> ConcreteBuilder : get_result()
```

**In "Smachno + Taxi":**

```mermaid
classDiagram
    direction LR
    class OrderBuilder {
        -str _restaurant
        -list _items
        -str _address
        -str _promo
        +from_restaurant(name) OrderBuilder
        +add(dish, price) OrderBuilder
        +deliver_to(address) OrderBuilder
        +with_promo(code) OrderBuilder
        +build() Order
    }
    class Order {
        <<dataclass frozen>>
        +str restaurant
        +tuple items
        +str address
        +int discount
        +total() int
    }
    OrderBuilder ..> Order : build()
```

```mermaid
sequenceDiagram
    participant C as Client
    participant B as OrderBuilder
    participant O as Order
    C->>B: from_restaurant("Pizza Podil")
    B-->>C: self
    C->>B: add("Margherita", 210)
    B-->>C: self
    C->>B: deliver_to("5 Khoryva St")
    B-->>C: self
    C->>B: build()
    activate B
    B->>B: check integrity
    B->>O: Order(...)
    O-->>B: order
    B-->>C: finished order
    deactivate B
```

## Check your understanding

<details markdown="1">
<summary>Why does every step return <code>self</code>?</summary>

So that you can call the next step at once: `.add(...).add(...).build()`. Without `return self` the second call would go to `None`.

</details>

<details markdown="1">
<summary>Why does <code>build()</code> turn <code>_items</code> into a tuple?</summary>

Otherwise the finished order would share a list with the builder, and the next `add` would change an order that is already placed.

</details>

<details markdown="1">
<summary>The customer mistypes the promo code. What does this code do?</summary>

It silently gives no discount: `PROMOS.get(self._promo, 0)` returns 0. It is kinder to report the mistake in `build()`.

</details>

**Change one requirement.** The minimum order is now 150 UAH. Into which method do you put the check, so that the customer does not see an error after the very first dish?

**What comes next.** Every Tuesday Olena orders the same thing. Why assemble the order again if last week's one already exists: [prototype](prototype.md).

<!-- links -->

## Related pages and links

- **In this book:** [Abstract Factory Pattern in Python: Example and UML](abstract_factory.md) · [Prototype Pattern in Python: copy vs deepcopy](prototype.md) · [Factory Method vs Abstract Factory vs Builder in Python](comparison.md)
- **Python Fundamentals:** [Properties and special methods](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/)
- **Python documentation:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/builder)
