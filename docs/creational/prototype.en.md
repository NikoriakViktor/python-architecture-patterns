---
title: "Prototype Pattern in Python: copy vs deepcopy"
description: "The Prototype pattern in Python: a copy of a ready object, the difference between copy and deepcopy, dataclasses.replace, an example and UML."
---

# Prototype Pattern in Python: copy vs deepcopy

**In short.** A prototype creates a new object by copying a ready one. `copy.copy` copies only the top level, so a nested list stays shared, and `copy.deepcopy` copies everything inside. For a dataclass `dataclasses.replace` is handy: it changes one field.

Olena presses "Repeat order". Anna writes the shortest thing that comes to mind: today's order equals yesterday's, only the day is different.

```python
class SimpleOrder:
    def __init__(self, customer, items, day, note=""):
        self.customer, self.items = customer, items
        self.day, self.note = day, note


yesterday = SimpleOrder("Olena", ["borscht", "uzvar"], "Mon", note="allergic to nuts")
today = yesterday
today.day = "Tue"
print("yesterday's order was on", yesterday.day)
```

```text
yesterday's order was on Tue
```

The assignment did not create a second order, only a second name for the same one. The history is spoiled. The second attempt is to create a new one and carry the fields over by hand.

```python
today = SimpleOrder(yesterday.customer, yesterday.items, "Tue")
print("note:", repr(today.note))
```

```text
note: ''
```

> 🤔 **Predict first:** the field with the allergy got lost, because it was added later and the "Repeat" button was forgotten. Who knows the full list of the fields of an order: the button, or the order itself?

The order itself. So you should ask the order for a copy. This is called **Prototype**: a new object is born by copying a ready sample.

## The order copies itself

The main trap of a prototype is a **shallow copy**: the original and the copy share the nested list.

```python
import copy


class Order:
    def __init__(self, customer, items, day):
        self.customer = customer
        self.items = items                 # nested list
        self.day = day

    def clone(self):
        return copy.deepcopy(self)         # deep copy: its own lists


yesterday = Order("Olena", ["borscht", "uzvar"], "Mon")

shallow = copy.copy(yesterday)             # ❌ shallow
shallow.items.append("pampushky")
print("original after shallow:", yesterday.items)

today = yesterday.clone()                  # ✅ deep
today.day = "Tue"
today.items.append("varenyky")
print("original:", yesterday.items, yesterday.day)
print("copy:    ", today.items, today.day)
```

> 🤔 **Predict first:** we add garlic bread only to `shallow.items`. What do we see in `yesterday.items`?

```text
original after shallow: ['borscht', 'uzvar', 'pampushky']
original: ['borscht', 'uzvar', 'pampushky'] Mon
copy:     ['borscht', 'uzvar', 'pampushky', 'varenyky'] Tue
```

<details markdown="1">
<summary>Check yourself</summary>

It appears there too. `copy.copy` copied the order, but the two orders share one list of dishes.

</details>

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph SH ["copy.copy: shallow"]
        direction LR
        Y1["yesterday"] --> L1["list of dishes"]
        S1["shallow"] --> L1
    end
    subgraph DP ["copy.deepcopy: deep"]
        direction LR
        Y2["yesterday"] --> L2["list of dishes"]
        T2["today"] --> L3["its own list"]
    end
    SH ~~~ DP

    class Y1,S1 step
    class L1 error
    class Y2,T2,L2 step
    class L3 success
```

## Shorter: dataclasses.replace

If the order is immutable and the dishes are in a tuple, you do not need a deep copy at all. Nobody can spoil what is shared:

```python
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class FrozenOrder:
    customer: str
    items: tuple
    day: str
    note: str = ""


monday = FrozenOrder("Olena", ("borscht", "uzvar"), "Mon", note="allergic to nuts")
tuesday = replace(monday, day="Tue", items=monday.items + ("varenyky",))
print(tuesday.day, tuesday.items, "|", tuesday.note)
print(monday.day, monday.items)
```

```text
Tue ('borscht', 'uzvar', 'varenyky') | allergic to nuts
Mon ('borscht', 'uzvar')
```

## Prototype: roles and diagram

| Card | |
|---|---|
| **Intent** | Create new objects by **copying** a ready sample, not from scratch |
| **Task in "Smachno + Taxi"** | The "Repeat order" button: take yesterday's order, change the date and perhaps one dish. Building it again takes a long time, and if you copy it by hand, field by field, it is easy to forget the nested lists |
| **Participants** | `Prototype` (the `clone()` method); `ConcretePrototype` (the order); a client that clones the object and changes the copy |
| **When to use it** | the object is expensive to create (a database query, complex setup), and you need similar copies; a set of order "templates" |
| **When not to use it** | the object is simple: calling the constructor is easier |
| **The Pythonic way** | `copy.deepcopy(obj)` or `dataclasses.replace(obj, field=...)`; your own `__deepcopy__` if some part must not be copied |

**The canonical GoF structure**, with the roles named as in the books:

```mermaid
classDiagram
    direction LR
    class Client {
        +operation()
    }
    class Prototype {
        <<interface>>
        +clone() Prototype
    }
    Client --> Prototype : clone()
    Prototype <|.. ConcretePrototype1
    Prototype <|.. ConcretePrototype2
```

**In "Smachno + Taxi":**

```mermaid
classDiagram
    direction LR
    class Prototype {
        <<interface>>
        +clone() Prototype
    }
    class Order {
        +str customer
        +list items
        +str day
        +clone() Order
    }
    Prototype <|.. Order
    Order ..> Order : clone() creates a copy
```

## Check your understanding

<details markdown="1">
<summary>If we changed <code>shallow.day</code>, would the day of the original change?</summary>

No. Assignment gives the copy a new value of the field. Only things that are changed in place stay shared, such as a list with `append`.

</details>

<details markdown="1">
<summary>Does <code>dataclasses.replace</code> make a deep copy?</summary>

No. The fields you do not mention go into the new object as they are, so a nested list is shared. A tuple instead of a list removes the problem.

</details>

<details markdown="1">
<summary>An order holds a <code>threading.Lock</code>. What does <code>deepcopy</code> do?</summary>

It fails with `TypeError`: a lock cannot be copied. Then you write your own `__deepcopy__` or keep such resources out of the object.

</details>

**Change one requirement.** The order now has a payment number. Should the copy inherit it too? Where do you write this rule?

**What comes next.** A prototype makes a second object out of the first. And if there must be no second one at all: [singleton](singleton.md).

<!-- links -->

## Related pages and links

- **In this book:** [Builder Pattern in Python: Example, UML and dataclass](builder.md) · [Memento Pattern in Python: Undo with Snapshots](../behavioral/memento.md) · [Factory Method vs Abstract Factory vs Builder in Python](comparison.md)
- **Python Fundamentals:** [Who owns the receipts? Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/)
- **Python documentation:** [`copy`](https://docs.python.org/3/library/copy.html) · [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/prototype)
