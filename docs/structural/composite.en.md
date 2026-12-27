---
title: "Composite Pattern in Python: a Tree Example with UML"
description: "The Composite pattern in Python: a menu as a tree where one object and a group have the same interface. An example, UML and recursion."
---

# Composite Pattern in Python: a Tree Example with UML

**In short.** A composite gives a single object and a group of objects the same method. So a tree of any depth, such as a menu with subsections, is calculated with one call, without checking “is it an item or a group”. If there is one action, a recursive function is enough.

Iryna asks how much the whole menu costs. The menu has sections, and the sections have dishes. Anna writes one line, and it works. Then "Drinks" gets a subsection, "Hot drinks".

```python
simple_menu = {"First courses": {"Borscht": 120, "Fish soup": 90}, "Drinks": {"Uzvar": 35}}


def total(menu):
    return sum(sum(section.values()) for section in menu.values())


print(total(simple_menu))
simple_menu["Drinks"]["Hot drinks"] = {"Tea": 40}
try:
    print(total(simple_menu))
except TypeError as error:
    print("TypeError:", error)
```

```text
245
TypeError: unsupported operand type(s) for +: 'int' and 'dict'
```

> 🤔 **Predict first:** the function knew exactly two levels. You can add a third loop, and then a fourth. What has to change so that the depth does not matter at all?

Ask not "which level is this?" but "how much do you cost?". A dish answers with its price. A section asks everybody inside the same question and adds up the answers.

## A dish and a section answer the same question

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

When the part and the whole have the same interface, it is a **composite**.

## Shorter: recursion without classes

If all you need from the tree is one sum, a function is enough. It also asks every node the same question:

```python
def tree_total(node):
    # the price of a dish
    if isinstance(node, int):
        return node
    return sum(tree_total(child) for child in node.values())


print(tree_total(simple_menu))
```

```text
285
```

## Composite: roles and diagram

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

**Change one requirement.** "Hot drinks" get a 10 percent discount. Which single method changes, and will the parent sections notice?

**What comes next.** A composite holds many children. If there is one child and many wrappers, it is a [decorator](decorator.md).

<!-- links -->

## Related pages and links

- **In this book:** [Visitor Pattern in Python: Example with singledispatch](../behavioral/visitor.md) · [Interpreter Pattern in Python: a Small Rule Language](../behavioral/interpreter.md) · [Iterator Pattern in Python: Example with a Generator](../behavioral/iterator.md)
- **Python Fundamentals:** [Recursion, merge sort and backtracking](https://nikoriak.dev/python-fundamentals/en/03_functions/10_recursion/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/composite)
