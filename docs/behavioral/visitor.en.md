---
title: "Visitor Pattern in Python: Example with singledispatch"
description: "The Visitor pattern in Python: new operations without changing classes, double dispatch, singledispatch, match, an example and UML."
---

# Visitor Pattern in Python: Example with singledispatch

**In short.** A visitor moves a new operation out of the classes into a separate object, so a tax, a label or a report is added without touching the classes themselves. In Python `functools.singledispatch` or `match` is shorter. If new kinds of objects appear often, this pattern is inconvenient.

A dish and a drink know their price. The accountants ask for the tax, and Anna adds a method. The kitchen asks for the time, the analysts for calories, the restaurant for a label. The menu classes grow every week.

```python
class PlainDish:
    def __init__(self, price):
        self.price = price

    def tax(self): return round(self.price * 0.2)
    def cook_minutes(self): return 15
    def calories(self): return 300


class PlainDrink:
    def __init__(self, price):
        self.price = price

    def tax(self): return round(self.price * 0.2)
    def cook_minutes(self): return 2


order = [PlainDish(120), PlainDrink(35)]
print("tax:", sum(item.tax() for item in order))
try:
    print("calories:", sum(item.calories() for item in order))
except AttributeError as error:
    print("AttributeError:", error)
```

```text
tax: 31
AttributeError: 'PlainDrink' object has no attribute 'calories'
```

> 🤔 **Predict first:** there are only two kinds of items, and they do not change. The operations do. What happens if one class gathers everything about the tax, and not everything about the dish?

Then the tax rates lie next to each other, calories get a new class, and a dish stays just a dish. You only have to teach the dish to say: "I am a dish, count me accordingly".

## The operation apart, the menu apart

```python
from dataclasses import dataclass
from functools import singledispatch


@dataclass
class Dish:
    name: str
    price: int

    def accept(self, visitor):
        return visitor.visit_dish(self)


@dataclass
class Drink:
    name: str
    price: int
    alcohol: bool = False

    def accept(self, visitor):
        return visitor.visit_drink(self)


class TaxVisitor:                              # operation 1: a separate class
    def visit_dish(self, dish):
        return round(dish.price * 0.2)

    def visit_drink(self, drink):
        return round(drink.price * (0.5 if drink.alcohol else 0.2))


class CookTimeVisitor:                         # operation 2: no changes in Dish/Drink
    def visit_dish(self, dish):
        return 15

    def visit_drink(self, drink):
        return 2


items = [Dish("borscht", 120), Drink("uzvar", 35), Drink("beer", 80, alcohol=True)]
print("tax:", sum(i.accept(TaxVisitor()) for i in items))
print("kitchen, min:", max(i.accept(CookTimeVisitor()) for i in items))


@singledispatch                                # Pythonic: an operation as a function
def label(item):
    raise TypeError(type(item).__name__)


@label.register
def _(item: Dish):
    return f"🍲 {item.name}"


@label.register
def _(item: Drink):
    return f"{'🍺' if item.alcohol else '🥤'} {item.name}"


print([label(i) for i in items])
```

> 🤔 **Predict first:** the prices are 120, 35 and 80 UAH, and the last item is beer. The tax is 20%, and 50% on alcohol. What is the total?

```text
tax: 71
kitchen, min: 15
['🍲 borscht', '🥤 uzvar', '🍺 beer']
```

<details markdown="1">
<summary>Check yourself</summary>

71: 24 + 7 + 40. The visitor chooses the rate. Dishes and drinks know nothing about the tax.

</details>

A class with one operation for all the kinds is called a **visitor**. In Python `singledispatch` does the same, and then you do not need the method `accept`.

## Visitor: roles and diagram

| Card | |
|---|---|
| **Intent** | Add new **operations** over a structure of objects without changing the classes of these objects |
| **Task in "Smachno + Taxi"** | Order lines come in three kinds: a dish, a drink, a delivery. Accounting needs the tax, the kitchen needs the cooking time, analytics needs the calories. Every new operation is a new method in all three classes |
| **Participants** | `Visitor` (a method for each kind of element: `visit_dish`, `visit_drink`…); `ConcreteVisitor` (one operation); `Element` (`accept(visitor)` → calls "its own" method of the visitor: **double dispatch**) |
| **When to use** | the hierarchy of elements is stable, but there are many operations over it and new ones get added: compilers (walking an AST), export to different formats, reports |
| **When not to use** | new kinds of elements appear often: each one will make you change all the visitors (this is the other side of Visitor) |
| **Pythonic** | `functools.singledispatch` or `match`/`case` on the type, without `accept` in the classes |
| **Layer** | entities, adapters (export) |

```mermaid
classDiagram
    direction LR
    class Visitor {
        <<interface>>
        +visit_dish(dish)
        +visit_drink(drink)
    }
    class Element {
        <<interface>>
        +accept(visitor)
    }
    Visitor <|.. TaxVisitor
    Visitor <|.. CookTimeVisitor
    Element <|.. Dish
    Element <|.. Drink
    Dish ..> Visitor : visitor.visit_dish(self)
    Drink ..> Visitor : visitor.visit_drink(self)
```

```mermaid
sequenceDiagram
    participant C as Client
    participant D as Dish
    participant V as TaxVisitor
    C->>D: accept(tax)
    D->>V: visit_dish(self)
    V-->>D: 24
    D-->>C: 24
```

## Check your understanding

<details markdown="1">
<summary>The analysts need calories. Which classes change?</summary>

None of the existing ones. A `CaloriesVisitor` with two methods appears.

</details>

<details markdown="1">
<summary>A new kind of item appears on the menu: a set. What now?</summary>

Every visitor needs `visit_set`. That is why the pattern fits where the kinds are few and stable and the operations are many.

</details>

<details markdown="1">
<summary>What does <code>label</code> do for a type that was not registered?</summary>

It calls the base function, which raises `TypeError` with the name of the type. The error is loud, not silent.

</details>

**Change one requirement.** New items appear in the menu every month, and there is only one operation, the price. Do you still need a visitor?

**What comes next.** Eleven patterns, and many of them look alike. How to tell them apart: [comparison](comparison.md).

<!-- links -->

## Related pages and links

- **In this book:** [Composite Pattern in Python: a Tree Example with UML](../structural/composite.md) · [Interpreter Pattern in Python: a Small Rule Language](interpreter.md)
- **Python Fundamentals:** [Inheritance and polymorphism in delivery quotes](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [the match statement](https://docs.python.org/3/reference/compound_stmts.html#the-match-statement)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/visitor)
