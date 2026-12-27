---
title: "Iterator Pattern in Python: Example with a Generator"
description: "The Iterator pattern in Python: walk your own collection with a for loop through the __iter__ method and a generator with yield. Example and UML."
---

# Iterator Pattern in Python: Example with a Generator

**In short.** An iterator lets you go through all the elements of a collection without knowing how it is built. In Python it is part of the language: add an `__iter__` method with `yield` to a class, and the object works in `for`, `list()` and `sum()`.

Free drivers were kept in an ordinary list. The dispatch office, the report and the bot all looped over it. Then the drivers were split by district, and the list became a dictionary.

```python
free = ["Taras", "Maria", "Oleksii"]
print([name for name in free])

free = {"Podil": ["Taras"], "Obolon": ["Maria", "Oleksii"]}
# the same loop in the report
print([name for name in free])
```

```text
['Taras', 'Maria', 'Oleksii']
['Podil', 'Obolon']
```

> 🤔 **Predict first:** there is no error, but the report prints districts instead of drivers. Why did three files have to know how exactly the drivers are stored?

They need one thing: "give me the next one". Only the collection itself should know how the drivers are stored.

## A collection that walks itself

```python
class DriverIterator:                          # the classic form
    def __init__(self, drivers):
        self.drivers, self.position = drivers, 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.position >= len(self.drivers):
            raise StopIteration
        driver = self.drivers[self.position]
        self.position += 1
        return driver


class DriverPool:
    def __init__(self):
        self.by_district = {"Podil": ["Taras"], "Obolon": ["Maria", "Oleksii"]}

    def __iter__(self):
        return DriverIterator([d for ds in self.by_district.values() for d in ds])


class LazyDriverPool(DriverPool):              # the Pythonic form: a generator
    def __iter__(self):
        for district, drivers in self.by_district.items():
            for driver in drivers:
                yield f"{driver} ({district})"


print(list(DriverPool()))
for driver in LazyDriverPool():
    print(driver)
```

> 🤔 **Predict first:** what happens if you loop over the same `DriverPool` twice?

```text
['Taras', 'Maria', 'Oleksii']
Taras (Podil)
Maria (Obolon)
Oleksii (Obolon)
```

<details markdown="1">
<summary>Check yourself</summary>

You get all the drivers both times: `__iter__` creates a new iterator each time. The `DriverIterator` itself would be empty the second time.

</details>

An object that gives out elements one by one and remembers where it stopped is called an **iterator**. In Python this pattern is built into the language: the `for` loop calls `__iter__` and `__next__` for you.

## Why give them out one by one

A generator does nothing in advance. If you need only the first driver, nobody will even look for the rest:

```python
def search(names):
    for name in names:
        print("asking the database about", name)
        yield name


first = next(search(["Taras", "Maria", "Oleksii"]))
print("going:", first)
```

```text
asking the database about Taras
going: Taras
```

## Iterator: roles and diagram

| Card | |
|---|---|
| **Intent** | Give access to the items of a collection one after another, without showing how it is built inside |
| **Task in "Smachno + Taxi"** | The queue of drivers is stored as a dictionary "district → list". The dispatch office just needs to "go through all the free drivers one by one" |
| **Participants** | `Aggregate` (the collection, `__iter__`); `Iterator` (`__next__`, remembers the position); the client (a `for` loop) |
| **When to use** | your own collection with a complex structure; lazy reading of large data (files, API pages) |
| **When not to use** | the built-in `list`, `dict` and `set` are already iterable |
| **Pythonic** | **built into the language**: `for`, `__iter__`/`__next__`, generators with `yield` |
| **Layer** | any |

```mermaid
classDiagram
    direction LR
    class Iterable {
        <<interface>>
        +__iter__() Iterator
    }
    class Iterator {
        <<interface>>
        +__next__()
        +__iter__() Iterator
    }
    class DriverPool {
        -dict by_district
        +__iter__() Iterator
    }
    class DriverIterator {
        -list queue
        -int position
        +__next__() str
    }
    Iterable <|.. DriverPool
    Iterator <|.. DriverIterator
    DriverPool ..> DriverIterator : creates
```

## Check your understanding

<details markdown="1">
<summary>Why does <code>DriverIterator.__iter__</code> return <code>self</code>?</summary>

So that `for` accepts the iterator itself and not only the collection.

</details>

<details markdown="1">
<summary>Where does the generator keep its position if there is no <code>position</code> field?</summary>

Inside itself: after `yield` it stops together with its loop variables and goes on from the same place.

</details>

<details markdown="1">
<summary>A new district is added in the middle of the loop. What does each version do?</summary>

`LazyDriverPool` fails with `RuntimeError`, because the dictionary changed during iteration. `DriverPool` finishes with the list it made at the start.

</details>

**Change one requirement.** The dispatch office wants to see the nearest district first. Where does the order change: in the loop or in `__iter__`?

**What comes next.** A collection walks itself. And when objects talk to each other, everyone with everyone: [mediator](mediator.md).

<!-- links -->

## Related pages and links

- **In this book:** [Composite Pattern in Python: a Tree Example with UML](../structural/composite.md) · [Visitor Pattern in Python: Example with singledispatch](visitor.md)
- **Python Fundamentals:** [Iterator — preview a shift log](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_iterator/) · [Iterables, iterators and generators](https://nikoriak.dev/python-fundamentals/en/03_functions/07_iterators_generators/)
- **Python documentation:** [`collections.abc`](https://docs.python.org/3/library/collections.abc.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/iterator)
