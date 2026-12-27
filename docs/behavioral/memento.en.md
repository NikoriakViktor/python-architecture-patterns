---
title: "Memento Pattern in Python: Undo with Snapshots"
description: "The Memento pattern in Python: save the state of an object and return to it. A frozen dataclass as a snapshot, UML, Memento or Command."
---

# Memento Pattern in Python: Undo with Snapshots

**In short.** A memento saves the state of an object so that you can return to it later. The object itself takes the snapshot and restores itself from it, and the history only stores snapshots. In Python an immutable `@dataclass(frozen=True)` or a tuple makes a handy snapshot.

Olena fills her basket, changes her mind and presses "Back". Before every change Anna remembers the list of dishes.

```python
basket = ["borscht"]
history_list = []

# remember the state
history_list.append(basket)
basket.append("uzvar")
history_list.append(basket)
basket.append("pampushky")

# "Back"
basket = history_list.pop()
print(basket)
```

```text
['borscht', 'uzvar', 'pampushky']
```

> 🤔 **Predict first:** the button worked, but the basket is the same. How many different lists are there in the history?

<details markdown="1">
<summary>Check yourself</summary>

One. A reference to the same list was put there twice, and the list went on changing.

</details>

The history needs an unchangeable copy. There is one more inconvenience: the history code now knows that a basket is a list. When the basket gets a promo code, the history has to change too. It is better if the basket makes its own snapshot.

## The basket takes a picture of itself

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Snapshot:                              # Memento: immutable
    items: tuple


class Cart:                                  # Originator
    def __init__(self):
        self._items = []

    def add(self, dish):
        self._items.append(dish)

    def save(self):
        return Snapshot(tuple(self._items))

    def restore(self, snapshot):
        self._items = list(snapshot.items)

    def __str__(self):
        return str(self._items)


class CartHistory:                           # Caretaker: does not know what a snapshot holds
    def __init__(self, cart):
        self.cart, self.stack = cart, []

    def backup(self):
        self.stack.append(self.cart.save())

    def undo(self):
        if self.stack:
            self.cart.restore(self.stack.pop())


cart = Cart()
history = CartHistory(cart)
for dish in ("borscht", "uzvar", "pampushky"):
    history.backup()
    cart.add(dish)
print(cart)
history.undo()
history.undo()
print(cart)
```

> 🤔 **Predict first:** a snapshot was saved before each of the three dishes, and then "back" was pressed twice. What is in the cart?

```text
['borscht', 'uzvar', 'pampushky']
['borscht']
```

<details markdown="1">
<summary>Check yourself</summary>

Only the first dish. The last snapshot was made before the third dish, and the one before it was made before the second.

</details>

The history keeps such a **memento** without looking inside.

## Remember the action or the whole state

**Command or Memento for undo?** Command remembers the *action* and knows how to reverse it. This saves memory, but every command must know its own `undo`. Memento remembers the *whole state*. This is simple and reliable, but it takes more memory.

## Memento: roles and diagram

| Card | |
|---|---|
| **Intent** | Save the state of an object so that you can restore it later, without exposing its internal fields |
| **Task in "Smachno + Taxi"** | A customer fills a cart and then "goes back": the cart must return to how it looked before. The history code should not know how the cart is built |
| **Participants** | `Originator` (the cart: creates a snapshot and restores itself from it); `Memento` (an immutable snapshot of the state); `Caretaker` (the history: keeps the snapshots but does not look inside) |
| **When to use** | undo without commands; drafts; rollback after an error (a transaction in memory); save points |
| **When not to use** | the state is huge: store the changes (Command), not full copies |
| **Pythonic** | a snapshot is a `@dataclass(frozen=True)` or a tuple; `copy.deepcopy` for a complex state |
| **Layer** | entities |

```mermaid
classDiagram
    direction LR
    class Cart {
        -list _items
        +add(dish)
        +save() Snapshot
        +restore(snapshot)
    }
    class Snapshot {
        <<frozen>>
        +tuple items
    }
    class CartHistory {
        -list~Snapshot~ stack
        +backup()
        +undo()
    }
    Cart ..> Snapshot : creates
    CartHistory o-- Snapshot : stores, does not read
    CartHistory --> Cart
```

```mermaid
stateDiagram-v2
    direction LR
    s0: [] empty
    s1: [borscht]
    s2: [borscht, uzvar]
    s0 --> s1 : backup, add borscht
    s1 --> s2 : backup, add uzvar
    s2 --> s1 : undo
    s1 --> s0 : undo
```

## Check your understanding

<details markdown="1">
<summary>Why does the snapshot keep a tuple although the class is <code>frozen</code>?</summary>

`frozen` forbids replacing the field, but not changing a list inside it. With the same list the next `add` would spoil the old snapshot.

</details>

<details markdown="1">
<summary>What happens if you press "back" two more times?</summary>

After the third time the cart is empty. The fourth changes nothing: there are no snapshots left, and `if self.stack` checks it.

</details>

<details markdown="1">
<summary>What is missing for a "redo" button?</summary>

A second stack: before going back, you put the current state there.

</details>

**Change one requirement.** The basket now has a promo code. Which classes change: `Cart`, `Snapshot` or `CartHistory`?

**What comes next.** A memento stores a state. And who finds out that the state has changed: [observer](observer.md).

<!-- links -->

## Related pages and links

- **In this book:** [Command Pattern in Python: Undo and History Example](command.md) · [Prototype Pattern in Python: copy vs deepcopy](../creational/prototype.md)
- **Python Fundamentals:** [Value object — compare money by meaning](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_value_object/)
- **Python documentation:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) · [`copy`](https://docs.python.org/3/library/copy.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/memento)
