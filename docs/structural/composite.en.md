---
title: "Composite pattern in Python"
description: "The Composite pattern in Python: a part-whole tree in which one object and a group share the same interface."
---

# Composite pattern in Python

| Card | |
|---|---|
| **Intent** | Work with a "part–whole" tree as if every node were a single object |
| **Task in "Smachno + Taxi"** | A restaurant menu ([Recursion](https://nikoriak.dev/python-fundamentals/en/03_functions/10_recursion/)): categories contain dishes and subcategories. We need the price and the number of dishes of any branch, and in the same way for a dish and for a category |
| **Participants** | `Component` (the shared interface: `price()`, `count()`); `Leaf` (a dish); `Composite` (a category: holds children, delegates to them and combines the results) |
| **When to use it** | the data is a tree: a menu, a file system, the structure of an organization, nested discounts, HTML |
| **When not to use it** | the structure is flat |
| **The Pythonic way** | a recursive function over nested `dict`/`list` objects (recursion) if there is little behavior; classes when the nodes have many operations |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Component {
        <<interface>>
        +operation()
    }
    class Leaf {
        +operation()
    }
    class Composite {
        -list children
        +operation()
        +add(component)
    }
    Component <|.. Leaf
    Component <|.. Composite
    Composite o-- "0..*" Component : children
```

**In "Smachno + Taxi"** the structure is the same. Here is also an **object diagram** of a particular menu (in a UML object diagram, the labels are underlined and look like "name : Class"):

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    M["menu : Category<br>Borscht & Co"]
    F["first : Category<br>First courses"]
    D["drinks : Category<br>Drinks"]
    B["borsch : Dish<br>Borscht, 120"]
    S["soup : Dish<br>Yushka, 90"]
    U["uzvar : Dish<br>Uzvar, 35"]
    H["hot : Category<br>Hot drinks"]
    T["tea : Dish<br>Tea, 40"]
    M --> F
    M --> D
    F --> B
    F --> S
    D --> U
    D --> H
    H --> T

    class M,F,D,H decision
    class B,S,U,T success
```

```python
class Dish:                                     # Leaf
    def __init__(self, name, price):
        self.name, self._price = name, price

    def price(self):
        return self._price

    def count(self):
        return 1


class Category:                                 # Composite
    def __init__(self, name, *children):
        self.name = name
        self.children = list(children)

    def price(self):
        return sum(child.price() for child in self.children)

    def count(self):
        return sum(child.count() for child in self.children)


hot = Category("Hot drinks", Dish("Tea", 40))
drinks = Category("Drinks", Dish("Uzvar", 35), hot)
first = Category("First courses", Dish("Borscht", 120), Dish("Yushka", 90))
menu = Category("Borscht & Co", first, drinks)

for node in (menu, drinks, Dish("Borscht", 120)):  # the same call for all of them
    print(f"{node.name}: dishes: {node.count()}, price: {node.price()} UAH")
```

> 🤔 **Predict first:** the category "Drinks" holds uzvar and another category with tea. What does `drinks.count()` return?

```text
Borscht & Co: dishes: 4, price: 285 UAH
Drinks: dishes: 2, price: 75 UAH
Borscht: dishes: 1, price: 120 UAH
```

<details markdown="1">
<summary>Check yourself</summary>

2\. A category does not count each child as one. It asks every child: uzvar answers 1, and the hot drinks answer 1 too.

</details>

The client loop does not check `isinstance`: both a dish and a category respond to `price()` and `count()`. The recursion is hidden inside `Category`.

## Check your understanding

<details markdown="1">
<summary>Why does a dish need a <code>count()</code> that always returns 1?</summary>

So that a category can ask everyone in the same way and never check the type with `isinstance`.

</details>

<details markdown="1">
<summary>How much does an empty category cost?</summary>

0: the `sum` of an empty sequence is zero. No separate check is needed.

</details>

<details markdown="1">
<summary>What happens if a category is added to itself by mistake?</summary>

`price()` calls itself without end, and Python stops it with `RecursionError`. A tree must not contain cycles.

</details>

<!-- links -->

## Related pages and links

- **In this book:** [Visitor pattern in Python and singledispatch](../behavioral/visitor.md) · [Interpreter pattern in Python](../behavioral/interpreter.md) · [Iterator pattern in Python](../behavioral/iterator.md)
- **Python Fundamentals:** [Recursion, merge sort and backtracking](https://nikoriak.dev/python-fundamentals/en/03_functions/10_recursion/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/composite)
