---
title: "Composition Root and bootstrap.py in Python"
description: "The Composition Root in Python: where to assemble dependencies, bootstrap.py and replacing adapters in tests."
---

# Composition Root and bootstrap.py in Python

In a large project, polymorphism is no longer "`describe()` in three subclasses" but a way to **replace a whole part of the system**. There are four such levels:

| Level | Mechanism | Example |
|---|---|---|
| **Classes** | inheritance, overriding methods | `TaxiDelivery.fare()` |
| **Structural** | `Protocol`: a shape without inheritance, checked by mypy/pyright in CI | `Notifier` with a method `send` |
| **Functional** | `Callable`, `partial`, closures | a tariff as a function, `send_mail` as a parameter |
| **Architectural** | ports and adapters + assembly in one place | `SqlRepository` in production, `FakeRepository` in tests |

The last level needs a place where the parts are **connected**: the **Composition Root**. In Cosmic Python this is the module `bootstrap.py`. The entry point (FastAPI, a CLI, a Celery worker) calls it, and it creates the adapters from the settings and builds them into the handlers with `partial`. The business code knows nothing about this.

```python
from functools import partial
from typing import Protocol, runtime_checkable


@runtime_checkable
class Notifier(Protocol):                         # port
    def send(self, recipient: str, message: str) -> bool: ...


class TelegramNotifier:                           # adapter for production
    def send(self, recipient, message):
        print(f"[telegram → {recipient}] {message}")
        return True


class FakeNotifier:                               # adapter for tests
    def __init__(self):
        self.sent = []

    def send(self, recipient, message):
        self.sent.append((recipient, message))
        return True


def driver_assigned(order_ref, driver, customer, notifier: Notifier):  # handler
    notifier.send(customer, f"{order_ref}: your driver is {driver}")


def bootstrap(env="prod", notifier=None):         # Composition Root
    notifier = notifier or (TelegramNotifier() if env == "prod" else FakeNotifier())
    assert isinstance(notifier, Notifier)         # @runtime_checkable: a check of the shape
    return {"driver_assigned": partial(driver_assigned, notifier=notifier)}


handlers = bootstrap("prod")
handlers["driver_assigned"]("A-1", "Taras", "Olena")

fake = FakeNotifier()
handlers = bootstrap("test", notifier=fake)       # the same code, another adapter
handlers["driver_assigned"]("A-2", "Maria", "Ihor")
print(fake.sent)
```

```text
[telegram → Olena] A-1: your driver is Taras
[('Ihor', 'A-2: your driver is Maria')]
```

`isinstance(x, Notifier)` with `@runtime_checkable` checks only that the methods **exist**, not their signatures. The full check is done by mypy. In FastAPI the role of the composition root is played by `Depends(...)`, with `app.dependency_overrides` in tests; in Django, by the settings in `settings.py`.

<!-- links -->

## Related pages and links

- **In this book:** [Clean architecture in Python: layers, ports and adapters](../foundations/clean_architecture.md) · [Singleton in Python: five ways and their problems](../creational/singleton.md)
- **Python Fundamentals:** [Dependency injection — test an SMS gateway offline](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_dependency_injection/)
- **News Hub (FastAPI):** [Залежності: Depends](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/) (in Ukrainian)
- **Python documentation:** [`unittest.mock`](https://docs.python.org/3/library/unittest.mock.html)
- **Read more:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
