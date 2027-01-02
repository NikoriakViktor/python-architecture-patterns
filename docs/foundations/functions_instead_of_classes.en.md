---
title: "Functions Instead of Classes in Python: Callable and partial"
description: "When a class with one method is needless: functions as arguments, Callable, partial and closures instead of classes in Python design patterns."
---

# Functions Instead of Classes in Python: Callable and partial

Anna shows Solomiia her first attempt at writing the three Smachno discounts "as in the book about patterns": an interface and a class for each.

```python
from abc import ABC, abstractmethod


class Discount(ABC):
    @abstractmethod
    def apply(self, amount): ...


class NoDiscount(Discount):
    def apply(self, amount):
        return 0


class StudentDiscount(Discount):
    def apply(self, amount):
        return 30


def checkout(amount, discount):
    return amount - discount.apply(amount)


print(checkout(500, StudentDiscount()), checkout(500, NoDiscount()))
```

```text
470 500
```

> **Predict first:** `StudentDiscount` has no `__init__` and not a single field. What does it know that an ordinary function would not?

Anna covered everything except the formula.

“I wanted to pass the discount around. Without the object, what do I hand the checkout?”

> What does a function name without parentheses give you? Try two different totals.

“I can pass the rule itself and call it later. A number would only answer for one purchase.”

**In short.** If a class has only one method and no state, in Python a plain function replaces it: you can pass it as an argument and put it into a dictionary. A closure or `functools.partial` remembers the settings. A class is needed when there is state or several related actions.

<details markdown="1">
<summary>Check yourself</summary>

Nothing. Only one line does the work, and the rest is there to carry it to `checkout`. In Python you can pass a function without a wrapper.

</details>

## Where classes with one method come from

In Java, a **functional interface** is an interface with one abstract method: `Runnable.run()`, `Comparator.compare()`, `Command.execute()`. To pass behavior there, you write a class that implements it.

In Python, functions are first-class objects: you can store them in variables, pass them, return them and create them on the fly. So "an interface with one method" is simply **something you can call**. You can describe such a contract in three ways:

> **Predict first:** below, a function, an object and a `lambda` are passed to the same `checkout`. Does `checkout` have to change for each case?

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

## A function that remembers

A "10 percent" discount knows the number 10, so above it became an object. Does memory always need a class?

> **Predict first:** `send` takes only the text. How will it know the channel when `make_notifier` has already finished?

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

## Which patterns become functions

This is why some patterns shrink to functions in Python:

| Pattern | Classic form (Java, C++) | Functional equivalent in Python | Chapter |
|---|---|---|---|
| **Strategy** | an interface + a class for each strategy | a function as an argument: `Callable`, `key=` in `sorted` | [open](../behavioral/strategy.md) |
| **Command** | the interface `Command.execute()` | a closure, `functools.partial`, `lambda` | [open](../behavioral/command.md) |
| **Decorator** | a wrapper class with the same interface | a higher-order function and the `@` syntax | [open](../structural/decorator.md) |
| **Observer** | the interface `Observer.update()` | a list of callback functions (callbacks) | [open](../behavioral/observer.md) |
| **Factory Method** | an abstract `Creator` and subclasses | a class or a function passed as a factory | [open](../creational/factory_method.md) |
| **Template Method** | an abstract class with steps | a skeleton function that takes the steps as functions | [open](../behavioral/template_method.md) |
| **Dependency Injection** | a dependency container | a dependency function as a parameter, `partial` at startup | [open](../architecture/composition_root.md) |

## When you still need a class

> **Predict first:** a payment can charge money and refund it, and both actions need to know the transaction number. Two functions or one class?

You need classes when a "strategy" has **state** and **several related methods** (for example, `pay()` and `refund()` of one provider), or when it is important that the contract is checked at creation (ABC). For one action without state, use a function.

## Check your understanding

<details markdown="1">
<summary>How does <code>Percent(10)</code> differ from <code>partial(percent, 10)</code> for the function <code>checkout</code>?</summary>

For `checkout` there is no difference: both can be called with an amount. For a person there is: an object lets you read `percent`, add methods and check the type.

</details>

<details markdown="1">
<summary>You passed <code>student()</code> instead of <code>student</code>. What happens?</summary>

The function is called at once, without its argument, and Python raises a `TypeError`. You have to pass the function itself, without brackets.

</details>

<details markdown="1">
<summary>Why describe the contract with <code>Callable</code> if Python does not check it?</summary>

For the reader, the IDE and mypy: they see a function that does not fit before you run it. At run time nothing changes.

</details>

**Change one requirement.** The discount must work only until 18:00. Is a function enough? And if you also have to explain to the cashier why the discount was refused?

**What comes next.** The foundations are in place. The first group of patterns answers the question of [who creates objects and how](../creational/index.md).

<!-- links -->

## Related pages and links

- **In this book:** [Strategy Pattern in Python: Example Instead of if/elif](../behavioral/strategy.md) · [Command Pattern in Python: Undo and History Example](../behavioral/command.md) · [OOP Principles in Python: Examples, Composition or Inheritance](oop_principles.md)
- **Python Fundamentals:** [Functions as first-class objects](https://nikoriak.dev/python-fundamentals/en/03_functions/04_function_objects/) · [Callback — who decides what counts?](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_callback/) · [Pure functions and immutable orders](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_05_pure_functions/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [functional programming](https://docs.python.org/3/howto/functional.html)
