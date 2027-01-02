---
title: "Domain-Driven Design in Python: Entity, Value Object, Aggregate"
description: "Domain-Driven Design in Python in simple words: Entity, Value Object and Aggregate. Equality, immutability, aggregate borders and a runnable example."
---

# Domain-Driven Design in Python: Entity, Value Object, Aggregate

Friday’s sample report from Smachno lacks one order, and another one has a negative total. Anna looks for a mistake in the SQL and finds none: the database saved exactly what it was given. "The program did what it was told," says Maksym. "So who was supposed to say no?"

Anna had just added a condition to the query when she remembered the import.

“Reject negatives in the report and I hide the error. Reject them in a form and imports bypass it. Where does an order actually come into being?”

> Write one sentence that must hold for the bot, the site and an import.

“None of them should be able to create an order with a negative total. I’ll make that a condition of creating the order itself.”

**In short.** DDD (Domain-Driven Design) is an approach where code speaks the language of the business and the rules live in domain objects. An entity is recognized by its number, a value object by its content. An aggregate unites objects that change together and lets changes in only through the root.

**DDD** (Domain-Driven Design, Eric Evans, 2003) is an approach in which the code speaks the language of the business. Its three basic blocks:

| Block | Identity is defined by | Mutability | In Python | In "Smachno + Taxi" |
|---|---|---|---|---|
| **Entity**  | an **identifier**: two orders with the same dishes are different | changes during its life | a class with an `id`; `__eq__` by `id` | `Order`, `Driver` |
| **Value Object**  | **all attributes**: two amounts of "120 UAH" are the same | immutable; a "change" is a new object | `@dataclass(frozen=True)` | `Money`, `Address`, `Item` |
| **Aggregate**  | its root entity | changes only through the root | a root class that holds the inner objects | `Order` with items: an item can be added only through `order.add(...)` |

The examples on this page continue one another: run them from top to bottom.

## The naive attempt: a class as a bag of fields

```python
from dataclasses import dataclass, field


@dataclass
class Order:
    customer: str
    items: list = field(default_factory=list)       # (dish, price)
    status: str = "new"


a = Order("Olena", [("borsch", 120)])
b = Order("Olena", [("borsch", 120)])    # Olena ordered once more
unique = []
for order in (a, b):                            # remove duplicates
    if order not in unique:
        unique.append(order)
print(a == b, len(unique))

a.status = "paid"
a.items.append(("cake", -500))
print(a.status, sum(price for _, price in a.items))
```

```text
True 1
paid -380
```

Three mistakes, and Python objected to none of them:

1. Two different orders are "equal", so the code that removes duplicates kept one.
2. A price is negative.
3. A paid order was changed.

> 🤔 **Predict first:** some object should have stopped each of the three mistakes. Which one: the price, the order or the list?

## A value object: money that cannot be negative

A price is not just a number. It has a rule (not below zero) and a currency. A value object checks the rule once, when it is created, and never changes afterwards.

```python
@dataclass(frozen=True)
class Money:
    amount: int
    currency: str = "UAH"

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("an amount cannot be negative")

    def __add__(self, other):
        if other.currency != self.currency:
            raise ValueError(f"cannot add {self.currency} and {other.currency}")
        return Money(self.amount + other.amount, self.currency)


print(Money(120) + Money(35))
print(Money(120) == Money(120), len({Money(120), Money(120)}))

attempts = {
    "a negative price": lambda: Money(-500),
    "hryvnias + dollars": lambda: Money(120) + Money(3, "USD"),
    "change the amount": lambda: setattr(Money(120), "amount", 0),
}
for name, attempt in attempts.items():
    try:
        attempt()
    except Exception as error:
        print(f"{name}: {type(error).__name__}: {error}")
```

```text
Money(amount=155, currency='UAH')
True 1
a negative price: ValueError: an amount cannot be negative
hryvnias + dollars: ValueError: cannot add UAH and USD
change the amount: FrozenInstanceError: cannot assign to field 'amount'
```

Two amounts of 120 UAH are equal and take one place in a set: a value has no "personality". And an error now appears where the bad number came in, not in a report a week later.

## An entity: the same order even after it has changed

An order is the opposite. It changes (new, paid, delivered) and stays itself. Its identity is its number.

```mermaid
classDiagram
    direction LR
    class Order {
        <<aggregate root>>
        +str ref
        +int customer_id
        +str status
        -list~Item~ _items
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
        +str currency
        Money + Money = Money
    }
    Order "1" *-- "0..20" Item
    Item --> Money
```

```python
@dataclass(frozen=True)
class Item:                                     # Value Object
    dish: str
    price: Money


@dataclass(eq=False)
class Order:                                    # an Entity and the aggregate root
    ref: str
    customer_id: int
    status: str = "new"
    _items: list = field(default_factory=list)

    MAX_ITEMS = 20

    @property
    def items(self):
        return tuple(self._items)               # outside only a read-only copy

    def add(self, item):
        if self.status != "new":
            raise ValueError("a paid order cannot be changed")
        if len(self._items) >= self.MAX_ITEMS:
            raise ValueError("too many items")
        self._items.append(item)

    def pay(self):
        if not self._items:
            raise ValueError("an empty order cannot be paid")
        self.status = "paid"

    def total(self):
        return sum((item.price for item in self._items), Money(0))

    def __eq__(self, other):                    # identity by ref
        return isinstance(other, Order) and self.ref == other.ref

    def __hash__(self):
        return hash(self.ref)


morning = Order("A-1", customer_id=7)
evening = Order("A-1", customer_id=7, status="paid")    # the same order, read later
other = Order("A-2", customer_id=7)
print(morning == evening, morning == other, len({morning, evening, other}))
```

```text
True False 2
```

Olena's two orders with the same borsch are now different, because their numbers differ. And one order that was read twice stays one.

## An aggregate: changes only through the root

An **aggregate** is a consistency boundary: everything inside changes together, in one transaction, and the root checks the rules. From outside, an aggregate is loaded and saved **as a whole** through a [repository](repository.md).

> 🤔 **Predict first:** in the naive version the line `order.items.append(...)` spoiled a paid order. What will it do now?

```python
order = Order("A-3", customer_id=7)
attempts = {
    "pay for an empty order": lambda: order.pay(),
    "add around the root": lambda: order.items.append(Item("cake", Money(70))),
}
for name, attempt in attempts.items():
    try:
        attempt()
    except Exception as error:
        print(f"{name}: {type(error).__name__}: {error}")

order.add(Item("borsch", Money(120)))
order.add(Item("uzvar", Money(35)))
order.pay()
print(order.status, order.total())
try:
    order.add(Item("garlic buns", Money(40)))
except ValueError as error:
    print("ValueError:", error)
```

```text
pay for an empty order: ValueError: an empty order cannot be paid
add around the root: AttributeError: 'tuple' object has no attribute 'append'
paid Money(amount=155, currency='UAH')
ValueError: a paid order cannot be changed
```

The rule "an empty order cannot be paid" sees both the status and the items at once. Neither of the two objects could check it alone, so it lives in the root.

## Where the aggregate boundary goes

Notice that the order holds a `customer_id`, not a `Customer` object.

| Object | Inside `Order`? | Why |
|---|---|---|
| an item (`Item`) | yes | it does not exist without the order; the rule about the number concerns them together |
| the customer | no, only `customer_id` | lives longer than the order and changes separately |
| the courier | no, only an identifier | carries several orders at once |
| the price in the menu | no; the value is copied into the item | the menu will change tomorrow, and yesterday's order will not |

A practical rule: one transaction changes one aggregate. If a rule touches two (the order and the courier's cash), a use case joins them in a [Unit of Work](unit_of_work.md), or an [event](domain_events.md) does. The larger the aggregate, the more data it pulls from the database for every small change.

## In real projects

- **Django.** A model is already an entity: `Model.__eq__` compares [primary keys](https://docs.djangoproject.com/en/stable/ref/models/instances/#eq), not fields. The rules of an aggregate usually live in model methods and in [services](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/services_selectors/).
- **SQLAlchemy.** [`composite()`](https://docs.sqlalchemy.org/en/20/orm/composites.html) describes a value object made of several columns: `amount` and `currency` in the table, one `Money` in the code.
- **Pydantic.** A model with `frozen=True` is handy as a value object at the edge of the application, where the data still has to be validated.

## When you do not need it

- The application only stores and shows rows, and there are no rules. Then an ORM model is enough.
- A value object for every string. `Money` is justified because it has a rule and a currency. A `CustomerName` without any rule only adds code.

## Check your understanding

<details markdown="1">
<summary>Why is <code>Order</code> declared with <code>eq=False</code>?</summary>

Otherwise the dataclass would compare all fields, and an order would "stop being itself" after payment. Besides, an object with a generated `__eq__` cannot be put into a set.

</details>

<details markdown="1">
<summary>Is a delivery address an entity or a value object?</summary>

In an order it is a value: two identical addresses are interchangeable, and the address of a dispatched order is not "edited". In a customer's address book, where it can be renamed to "Home", it is an entity. The answer depends on the task.

</details>

<details markdown="1">
<summary>Why does <code>items</code> return a tuple and not the list itself?</summary>

A list can be changed around `add`, and the rules of the root would not run. A tuple lets you read and does not let you add.

</details>

**Change one requirement.** Iryna introduces a minimum order amount: 100 UAH. Which object checks this rule, and in which method?

**What comes next.** The aggregate guards the rules, but it lives only while the program runs. Who saves it without letting SQL inside: [the repository](repository.md).

<!-- links -->

## Related pages and links

- **In this book:** [Repository: the database behind a port](repository.md) · [Unit of Work: all or nothing](unit_of_work.md) · [Builder](../creational/builder.md)
- **Python Fundamentals:** [Value object: Money](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_value_object/) · [Service and aggregate](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_service_aggregate/)
- **Python documentation:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Read more:** [Architecture Patterns with Python: Domain Modeling](https://www.cosmicpython.com/book/chapter_01_domain_model.html) · [Aggregates and Consistency Boundaries](https://www.cosmicpython.com/book/chapter_07_aggregate.html)
