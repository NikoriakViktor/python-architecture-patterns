---
title: "DDD in Python: entity, value object and aggregate"
description: "The building blocks of DDD in Python: Entity, Value Object and Aggregate. Equality, consistency boundaries and an order example."
---

# DDD in Python: entity, value object and aggregate

**DDD** (Domain-Driven Design, Eric Evans, 2003) is an approach in which the code speaks the language of the business. It has three basic blocks:

| Block | What defines identity | Mutability | In Python | In "Smachno + Taxi" |
|---|---|---|---|---|
| **Entity** | an **identifier**: two orders with the same dishes are different | changes during its life | a class with an `id`; `__eq__` by `id` | `Order`, `Driver` |
| **Value Object** | **all the attributes**: two amounts of "120 UAH" are the same | immutable; a "change" is a new object | `@dataclass(frozen=True)` | `Money`, `Address`, `Item` |
| **Aggregate** | the root entity | changes only through the root | a root class that holds the inner objects | `Order` with its items: you can add an item only through `order.add(...)` |

An **aggregate** is a consistency boundary: everything inside it changes together, in one transaction, and the root checks the rules (for example, "no more than 20 items", "a paid order does not change"). From the outside, an aggregate is loaded and saved **as a whole**, through a repository.

```mermaid
classDiagram
    direction LR
    class Order {
        <<aggregate root>>
        +str ref
        +str status
        -list~Item~ _items
        +list events
        +add(item)
        +pay()
        +total() Money
    }
    class Item {
        <<value object>>
        +str dish
        +Money price
    }
    class Money {
        <<value object>>
        +int amount
        +__add__(other) Money
    }
    Order "1" *-- "1..20" Item
    Item --> Money
```

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Money:                                    # Value Object
    amount: int

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("the amount cannot be negative")

    def __add__(self, other):
        return Money(self.amount + other.amount)


@dataclass(frozen=True)
class Item:                                     # Value Object
    dish: str
    price: Money


@dataclass(eq=False)
class Order:                                    # Entity + aggregate root
    ref: str
    status: str = "new"
    _items: list = field(default_factory=list)

    MAX_ITEMS = 20

    def add(self, item):
        if self.status != "new":
            raise ValueError("a paid order cannot be changed")
        if len(self._items) >= self.MAX_ITEMS:
            raise ValueError("too many items")
        self._items.append(item)

    def pay(self):
        self.status = "paid"

    def total(self):
        return sum((i.price for i in self._items), Money(0))

    def __eq__(self, other):                    # identity is the ref
        return isinstance(other, Order) and self.ref == other.ref

    def __hash__(self):
        return hash(self.ref)


print(Money(120) == Money(120), Order("A-1") == Order("A-1"), Order("A-1") == Order("A-2"))
order = Order("A-1")
order.add(Item("borscht", Money(120)))
order.add(Item("uzvar", Money(35)))
order.pay()
print(order.total())
try:
    order.add(Item("garlic rolls", Money(40)))
except ValueError as error:
    print("ValueError:", error)
```

```text
True True False
Money(amount=155)
ValueError: a paid order cannot be changed
```

<!-- links -->

## Related pages and links

- **In this book:** [Repository pattern in Python: the database behind a port](repository.md) · [Unit of Work in Python: all or nothing](unit_of_work.md) · [Service Layer in Python: one use case for every entrance](service_layer.md) · [Builder pattern in Python](../creational/builder.md)
- **Python Fundamentals:** [Value object — compare money by meaning](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_value_object/) · [Service and aggregate — dispatch a paid order](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_service_aggregate/)
- **Python documentation:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Read more:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
