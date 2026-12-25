---
title: "Memento pattern in Python"
description: "The Memento pattern in Python: save the state of an object and go back to it, with a frozen dataclass as a snapshot."
---

# Memento pattern in Python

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

```text
['borscht', 'uzvar', 'pampushky']
['borscht']
```

**Command or Memento for undo?** Command remembers the *action* and knows how to reverse it. This saves memory, but every command must know its own `undo`. Memento remembers the *whole state*. This is simple and reliable, but it takes more memory.

<!-- links -->

## Related pages and links

- **In this book:** [Command pattern in Python: undo and history](command.md) · [Prototype pattern in Python: copy and deepcopy](../creational/prototype.md)
- **Python Fundamentals:** [Value object — compare money by meaning](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_value_object/)
- **Python documentation:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) · [`copy`](https://docs.python.org/3/library/copy.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/memento)
