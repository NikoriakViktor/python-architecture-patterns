---
title: "Dependency Injection in Python: Composition Root Example"
description: "Dependency injection in Python without a framework: a Composition Root in bootstrap.py, Protocol, replacing an adapter in tests, Service Locator."
---

# Dependency Injection in Python: Composition Root Example

In Anna’s practice scenario, Olena gets a message at three in the morning: "T-1: your driver is test". Anna ran the tests before going to bed. "The test was checking the text of the message," she says. "And who sent it?" asks Maksym. "And who decided that it must go to Telegram?"

Anna typed `test=True` and stopped.

“I’ll add a test flag. Forget it once and Olena wakes up again. How can I test sending without any way to contact her?”

> Give the test a blank sheet. What would you like to read on it afterwards?

“The recipient and the text. I’ll supply something that only records those. The real sender can be wired in when the live app starts.”

**In short.** Dependency injection means that a function gets its dependencies as parameters and does not create them itself. A Composition Root is the one place where real dependencies are created and passed in, usually the file `bootstrap.py`. Tests pass fake ones, so they send no real messages. You do not need a library for this.

A **Composition Root** is the one place in a program that creates the real dependencies and hands them to the code that uses them. In the Cosmic Python book it is the module `bootstrap.py`.

The examples on this page continue one another: run them from top to bottom.

## The naive attempt: a function creates what it needs

```python
class TelegramNotifier:
    def send(self, recipient, message):
        print(f"[telegram → {recipient}] {message}")       # in real life this is a network request
        return True


def driver_assigned(order_ref, driver, customer):
    notifier = TelegramNotifier()                           # the decision is hidden inside
    notifier.send(customer, f"{order_ref}: your driver is {driver}")


driver_assigned("T-1", "test", "Olena")     # this is the "test"
```

```text
[telegram → Olena] T-1: your driver is test
```

The function decided two different things: *what* to tell the customer and *how* to send it. The test wanted to check only the first and got the second as well.

The first thought is to add `if TESTING:` inside. Then such an `if` appears in every function that sends something, and production code knows about tests.

> 🤔 **Predict first:** if the function does not create the notifier itself, where does it come from? And how many places in the program should know the word `Telegram`?

## The solution: a port, adapters and one place that wires them

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Entry["entry point<br>FastAPI · CLI · test"] --> Boot["bootstrap()"]
    Boot -->|"creates"| Real["TelegramNotifier"]
    Boot -->|"or"| Fake["FakeNotifier"]
    Boot -->|"partial(..., notifier=...)"| Handler["driver_assigned"]
    Handler -->|"knows only the port"| Port["Notifier"]

    class Entry step
    class Boot warning
    class Real,Fake decision
    class Handler,Port success
```

```python
from functools import partial
from typing import Protocol, runtime_checkable


@runtime_checkable
class Notifier(Protocol):                         # the port
    def send(self, recipient: str, message: str) -> bool: ...


class FakeNotifier:                               # the adapter for tests
    def __init__(self):
        self.sent = []

    def send(self, recipient, message):
        self.sent.append((recipient, message))
        return True


def driver_assigned(order_ref, driver, customer, notifier: Notifier):  # the handler
    notifier.send(customer, f"{order_ref}: your driver is {driver}")


def bootstrap(env="prod", notifier=None):         # Composition Root
    notifier = notifier or (TelegramNotifier() if env == "prod" else FakeNotifier())
    assert isinstance(notifier, Notifier)         # a check of the shape
    return {"driver_assigned": partial(driver_assigned, notifier=notifier)}


handlers = bootstrap("prod")
handlers["driver_assigned"]("A-1", "Taras", "Olena")

fake = FakeNotifier()
handlers = bootstrap("test", notifier=fake)       # the same code, another adapter
handlers["driver_assigned"]("T-1", "test", "Olena")
print(fake.sent)
```

```text
[telegram → Olena] A-1: your driver is Taras
[('Olena', 'T-1: your driver is test')]
```

The test now reads `fake.sent` and wakes nobody. One place knows the word `Telegram`: `bootstrap`. An entry point calls it (FastAPI, a CLI, a Celery worker, a test), and the business code knows nothing about the choice of adapter.

## Four levels of polymorphism

In a large project, polymorphism is no longer "`describe()` in three subclasses". It is a way to **swap a whole part of the system**:

| Level | Mechanism | Example |
|---|---|---|
| **Classes** | inheritance, overriding methods | `TaxiDelivery.fare()` |
| **Structural** | `Protocol`: a shape without inheritance, checked by mypy or pyright in CI | `Notifier` with the method `send` |
| **Functional** | `Callable`, `partial`, closures | a tariff as a function, `send_mail` as a parameter |
| **Architectural** | ports and adapters + wiring in one place | `SqlRepository` in production, `FakeRepository` in tests |

The last level is the one that needs a Composition Root: somebody has to connect the parts.

## The trap: a check that looks only at the name

> 🤔 **Predict first:** a new adapter has a method `send` that takes no arguments. Will `assert isinstance(notifier, Notifier)` in `bootstrap` stop it?

```python
class BrokenNotifier:
    def send(self):                               # the wrong signature
        return True


print(isinstance(BrokenNotifier(), Notifier), isinstance(object(), Notifier))
handlers = bootstrap("prod", notifier=BrokenNotifier())
try:
    handlers["driver_assigned"]("A-2", "Taras", "Olena")
except TypeError as error:
    print("TypeError:", error)
```

```text
True False
TypeError: BrokenNotifier.send() takes 1 positional argument but 3 were given
```

It will not. `isinstance` with `@runtime_checkable` checks only the **presence** of the method, not its parameters. It rejects an object without `send`, but you see a wrong signature only at the call. mypy or pyright does the full check before the program runs, which is why they belong in CI.

## The trap: Service Locator

It is tempting to make it simpler: put the dependencies into a global dictionary and take them wherever they are needed.

```python
import inspect

CONTAINER = {}


def driver_assigned_locator(order_ref, driver, customer):
    CONTAINER["notifier"].send(customer, f"{order_ref}: your driver is {driver}")


print(list(inspect.signature(driver_assigned).parameters))
print(list(inspect.signature(driver_assigned_locator).parameters))
try:
    driver_assigned_locator("A-3", "Taras", "Olena")
except KeyError as error:
    print("KeyError:", error)
```

```text
['order_ref', 'driver', 'customer', 'notifier']
['order_ref', 'driver', 'customer']
KeyError: 'notifier'
```

The first signature says honestly that the function needs a `notifier`. The second hides it, and you learn about a forgotten dependency at the call, possibly from a customer. Besides, two tests that write to one global dictionary will get in each other's way.

| | Pass as an argument | Service Locator |
|---|---|---|
| The dependency is visible in the signature | yes | no |
| A forgotten dependency | an error at wiring time | an error at call time |
| Tests side by side | each with its own adapter | share global state |

## In real projects

- **FastAPI.** `Depends(...)` plays the role of the Composition Root, and in tests [`app.dependency_overrides`](https://fastapi.tiangolo.com/advanced/testing-dependencies/) swaps the adapter. [News Hub](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/) explains how `Depends` works (in Ukrainian).
- **Django.** The settings choose the adapter. `EMAIL_BACKEND` is exactly this pattern: SMTP in the program, and during tests Django itself installs an [in-memory backend](https://docs.djangoproject.com/en/stable/topics/testing/tools/#email-services), and the letters are collected in `mail.outbox`.
- **Not only notifications.** Everything that lives outside the program is passed in the same way: the database, the payment service, the clock, a language model.

## When you do not need it

A script of a hundred lines with one external service does not need a `bootstrap.py`: a function parameter with a default value is enough. A separate wiring module is justified when there are several entry points and each would wire the same dependencies in its own way.

## Check your understanding

<details markdown="1">
<summary>Why does <code>bootstrap</code> return a <code>partial</code> instead of asking the entry point to pass <code>notifier</code> in every call?</summary>

Then the route would have to know about the notifier and keep it. With `partial` it gets a ready function with three business arguments.

</details>

<details markdown="1">
<summary>Where else, apart from <code>bootstrap</code>, may <code>TelegramNotifier</code> be imported?</summary>

In the tests of the adapter itself. If a use case or a model imports it, the boundary is gone, and the next test wakes somebody up again.

</details>

<details markdown="1">
<summary>The night tariff depends on the hour. How do you test it in the daytime?</summary>

The clock is the same kind of dependency. The function takes `now` or a `clock` as a parameter, `bootstrap` passes the real clock, and a test passes any hour.

</details>

**Change one requirement.** Customers from Poland must get an SMS and not a Telegram message. What changes in `driver_assigned`, and what in `bootstrap`?

**What comes next.** So far the classes and the tables were ready, and we connected them. The next four chapters show where they come from, starting with the [tables](schema_design.md).

<!-- links -->

## Related pages and links

- **In this book:** [Clean Architecture in Python: Example with Ports and Adapters](../foundations/clean_architecture.md) · [All together](all_together.md) · [Singleton](../creational/singleton.md)
- **Python Fundamentals:** [Dependency injection and a test double](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_dependency_injection/)
- **News Hub (FastAPI):** [Залежності: Depends](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/) (in Ukrainian)
- **Python documentation:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [`functools.partial`](https://docs.python.org/3/library/functools.html#functools.partial) · [`unittest.mock`](https://docs.python.org/3/library/unittest.mock.html)
- **Read more:** [Architecture Patterns with Python: Dependency Injection (and Bootstrapping)](https://www.cosmicpython.com/book/chapter_13_dependency_injection.html)
