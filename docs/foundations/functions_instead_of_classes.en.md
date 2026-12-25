---
title: "Functions instead of classes in Python patterns"
description: "When a class with one method is too much: functions, Callable, partial and closures as design patterns in Python."
---

# Functions instead of classes in Python patterns

In Java, a **functional interface** is an interface with one abstract method: `Runnable.run()`, `Comparator.compare()`, `Command.execute()`. To pass behavior there, you write a class that implements it.

In Python, functions are first-class objects: you can store them in variables, pass them, return them and create them on the fly. So "an interface with one method" is simply **something you can call**. You can describe such a contract in three ways:

```python
from typing import Callable, Protocol

PriceRule = Callable[[int], int]                # 1. Callable: "a function int → int"


class Discount(Protocol):                       # 2. a Protocol with __call__
    def __call__(self, amount: int) -> int: ...


class Percent:                                  # 3. a functor: an object with __call__
    def __init__(self, percent):
        self.percent = percent                  # has state, like an ordinary object

    def __call__(self, amount):
        return amount * self.percent // 100


def checkout(amount: int, discount: Discount) -> int:
    return amount - discount(amount)


def student(amount):                            # an ordinary function
    return 30


print(checkout(500, student))                   # a function
print(checkout(500, Percent(10)))               # a functor object
print(checkout(500, lambda amount: 0))          # an anonymous function
print(callable(student), callable(Percent(10)), callable(500))
```

```text
470
450
500
True True False
```

`checkout` does not care *what* it was given: a function, a `lambda` or an object with `__call__`. All that matters is that it can be called with one argument. This is the same duck typing, and `Protocol` or `Callable` only writes the contract down for mypy and the IDE.

Two tools "sew" data into a function: closures and `functools.partial`:

```python
from functools import partial


def notify(channel, text):
    return f"[{channel}] {text}"


def make_notifier(channel):              # a closure: channel is "remembered"
    def send(text):
        return notify(channel, text)
    return send


sms = make_notifier("sms")
telegram = partial(notify, "telegram")  # the same in one line
print(sms("the driver has arrived"))
print(telegram("your order is ready"))
```

```text
[sms] the driver has arrived
[telegram] your order is ready
```

This is why some patterns shrink to functions in Python:

| Pattern | Classic form (Java, C++) | Functional equivalent in Python | Where in this chapter |
|---|---|---|---|
| **Strategy** | an interface + a class for each strategy | a function as an argument: `Callable`, `key=` in `sorted` | 6.9 |
| **Command** | the interface `Command.execute()` | a closure, `functools.partial`, `lambda` | 6.2 |
| **Decorator** | a wrapper class with the same interface | a higher-order function and the `@` syntax | 5.4 |
| **Observer** | the interface `Observer.update()` | a list of callback functions (callbacks) | 6.7 |
| **Factory Method** | an abstract `Creator` and subclasses | a class or a function passed as a factory | 4.1 |
| **Template Method** | an abstract class with steps | a skeleton function that takes the steps as functions | 6.10 |
| **Dependency Injection** | a dependency container | a dependency function as a parameter, `partial` at startup | 4.5, 7 |

You need classes when a "strategy" has **state** and **several related methods** (for example, `pay()` and `refund()` of one provider), or when it is important that the contract is checked at creation (ABC). For one action without state, use a function.

<!-- links -->

## Related pages and links

- **In this book:** [Strategy pattern in Python](../behavioral/strategy.md) · [Command pattern in Python: undo and history](../behavioral/command.md) · [OOP principles behind design patterns](oop_principles.md)
- **Python Fundamentals:** [Functions as first-class objects](https://nikoriak.dev/python-fundamentals/en/03_functions/04_function_objects/) · [Callback — who decides what counts?](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_callback/) · [Pure functions and immutable orders](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_05_pure_functions/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [functional programming](https://docs.python.org/3/howto/functional.html)
