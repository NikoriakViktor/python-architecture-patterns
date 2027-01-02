---
title: "Design Patterns in the Python Standard Library"
description: "Where design patterns already live in the Python standard library: sorted, lru_cache, singledispatch, logging, partial. A table and examples."
---

# Design Patterns in the Python Standard Library

Anna wrote a class for sorting by price. Solomiia passed a key to sorted and got the same list. “Where did my entire class go?”

> Switch from price to distance. Which single piece had to change?

“The key function. I already knew how to supply a calculation. I’ll check what min and max already give me.”

**In short.** Many patterns are ready in Python: `sorted(key=...)` is Strategy, the `for` loop is Iterator, `lru_cache` is Proxy, `singledispatch` is Visitor, `partial` is Command. Before you write your own class, check whether the standard library already has what you need.

You already use patterns every day:

| Where | Pattern |
|---|---|
| `sorted(key=...)`, `min/max(key=...)` | Strategy |
| `for`, `iter()`, `next()`, generators | Iterator |
| `@functools.wraps`, `@property`, `@staticmethod` | Decorator |
| `functools.cache`, `lru_cache`, `cached_property` | Proxy (caching), Flyweight |
| `functools.partial` | Command |
| `functools.singledispatch` | Visitor |
| `copy.copy`, `copy.deepcopy` | Prototype |
| importing a module, `logging.getLogger("name")` | Singleton (one logger per name) |
| the `logging.Handler` objects of a logger | Observer + Chain (records are passed to the parent loggers) |
| `with open(...)`, `contextlib.contextmanager` | Template Method ("prepare → act → clean up"), Unit of Work |
| `dict.fromkeys`, `datetime.fromtimestamp`, `int.from_bytes` | Factory Method (alternative constructors) |
| `io.TextIOWrapper` over a byte stream | Decorator / Adapter |
| `unittest.TestCase` (`setUp` → `test_*` → `tearDown`) | Template Method |
| `ast.NodeVisitor` | Visitor, Interpreter |
| `collections.abc.Mapping` (implement 3 methods and get the rest) | Template Method |
| Django signals (`post_save`) | Observer |
| Django middleware, FastAPI middleware | Chain of Responsibility |
| Django class-based views (`dispatch` → `get`/`post`) | Template Method |
| FastAPI `Depends`, `dependency_overrides` | Dependency Injection, composition root |
| SQLAlchemy `Session` | Unit of Work + Identity Map |

## See for yourself: four patterns in four lines

```python
import copy
import functools
import logging

menu = [("latte", 75), ("tea", 40), ("croissant", 80)]
print("Strategy: ", sorted(menu, key=lambda dish: dish[1])[0])          # the comparison was passed in from outside
print("Singleton:", logging.getLogger("cafe") is logging.getLogger("cafe"))
print("Prototype:", copy.copy(menu) == menu, copy.copy(menu) is menu)
print("Command:  ", functools.partial(print, "latte", 75).args)         # the call is stored but not yet made
```

```text
Strategy:  ('tea', 40)
Singleton: True
Prototype: True False
Command:   ('latte', 75)
```

## `lru_cache` is a Proxy

> 🤔 **Predict first:** the function is called three times, twice with the same argument. How many times will its body run?

```python
calls = []


@functools.lru_cache
def distance(address):
    calls.append(address)                       # this could be a request to a map service
    return len(address)


for address in ("Main 1", "Main 1", "Park 22"):
    distance(address)
print(calls, distance.cache_info().hits)
```

```text
['Main 1', 'Park 22'] 1
```

Twice. It is written with `@`, but in meaning it is a proxy: it decides whether to let the call through to the real function. The [comparison of wrappers](../structural/comparison.md) explains how Proxy differs from Decorator.

## `singledispatch` is a Visitor without classes

```python
class Dish:
    price = 75


class Discount:
    percent = 10


@functools.singledispatch
def describe(item):
    raise TypeError(type(item).__name__)


@describe.register
def _(item: Dish):
    return f"+{item.price}"


@describe.register
def _(item: Discount):
    return f"-{item.percent}%"


print([describe(item) for item in (Dish(), Discount())])
```

```text
['+75', '-10%']
```

A new operation was added, and the classes `Dish` and `Discount` know nothing about it. That is exactly what [Visitor](../behavioral/visitor.md) aims for.

## What follows from this

Before writing a class `SomethingStrategy` or `SomethingFactory`, check whether the language already has it. You need your own class when the pattern gets state, several methods, or a name that matters in the domain.

## Check your understanding

<details markdown="1">
<summary>Why is `sorted(key=...)` a Strategy although there is no strategy class?</summary>

A pattern describes roles, not classes. The sorting algorithm is fixed, and the changing part is passed in from outside. In Python a function plays this role.

</details>

<details markdown="1">
<summary>Why will a cache not help a function that reads the current status of an order?</summary>

`lru_cache` will return the old result because the argument is the same. The proxy is appropriate when the answer depends only on the arguments.

</details>

**Try another case.** Requests have timestamps and urgency scores. Use one function with two keys to find the oldest and most urgent requests. How will you break ties?

**Next at Bread Basket.** [Who did we promise to call back?](../project/intake.md) Anna and Solomiia try both rules on the same shift.

<!-- links -->

## Related pages and links

- **In this book:** [Which Design Pattern to Use: a Table from Problem to Pattern](how_to_choose.md) · [Functions Instead of Classes in Python: Callable and partial](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Modules and the Python standard library](https://nikoriak.dev/python-fundamentals/en/04_program/01_modules_stdlib/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [`collections.abc`](https://docs.python.org/3/library/collections.abc.html)
