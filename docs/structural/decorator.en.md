---
title: "Decorator pattern in Python"
description: "The Decorator pattern in Python: add behaviour with wrappers, why their order matters and how it differs from the @decorator syntax."
---

# Decorator pattern in Python

| Card | |
|---|---|
| **Intent** | Add responsibilities to an object dynamically by wrapping it in an object with **the same interface** |
| **Task in "Smachno + Taxi"** | The price of a ride: a base tariff, and on top of it a night surcharge, a child seat, "a pet in the car". There are dozens of combinations, and you cannot write a class for each one |
| **Participants** | `Component` (the interface: `cost()`, `describe()`); `ConcreteComponent` (the base ride); `Decorator` (holds another `Component` and has the same interface); `ConcreteDecorator` (an extra) |
| **When to use it** | behavior has to be added and combined at run time; inheritance would cause an explosion of classes |
| **When not to use it** | there is only one addition and it is permanent: put it in the class |
| **The Pythonic way** | for **functions**, `@` decorators ([Decorators](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/)): logging, caching, retries, access checks |

!!! note "Two kinds of &quot;decorators&quot;"

    The Decorator pattern wraps an **object** in an object with the same interface. The `@decorator` syntax in Python wraps a **function** in a function. The idea is the same (a wrapper that adds behavior and delegates the rest), but these are different mechanisms. You can also apply `@` to a class, and you can implement the pattern without `@`.

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Component {
        <<interface>>
        +operation()
    }
    class Decorator {
        -Component wrapped
        +operation()
    }
    Component <|.. ConcreteComponent
    Component <|.. Decorator
    Decorator o-- Component : wraps
    Decorator <|-- ConcreteDecoratorA
    Decorator <|-- ConcreteDecoratorB
```

**In "Smachno + Taxi":**

```mermaid
classDiagram
    direction LR
    class Ride {
        <<interface>>
        +cost() int
        +describe() str
    }
    class BaseRide {
        +int km
    }
    class Extra {
        -Ride ride
    }
    Ride <|.. BaseRide
    Ride <|.. Extra
    Extra o-- Ride
    Extra <|-- Night
    Extra <|-- ChildSeat
    Extra <|-- Pet
```

```mermaid
sequenceDiagram
    participant C as Client
    participant P as Pet
    participant N as Night
    participant B as BaseRide
    C->>P: cost()
    P->>N: cost()
    N->>B: cost()
    B-->>N: 120
    N-->>P: 180 (×1.5)
    P-->>C: 230 (+50)
```

```python
class BaseRide:
    def __init__(self, km):
        self.km = km

    def cost(self):
        return self.km * 12

    def describe(self):
        return f"ride {self.km} km"


class Extra:                                    # base decorator
    def __init__(self, ride):
        self.ride = ride                        # the same interface inside


class Night(Extra):
    def cost(self):
        return round(self.ride.cost() * 1.5)

    def describe(self):
        return self.ride.describe() + " + night"


class ChildSeat(Extra):
    def cost(self):
        return self.ride.cost() + 30

    def describe(self):
        return self.ride.describe() + " + seat"


class Pet(Extra):
    def cost(self):
        return self.ride.cost() + 50

    def describe(self):
        return self.ride.describe() + " + pet"


ride = Pet(Night(BaseRide(10)))                 # the order of wrappers affects the price
print(ride.describe(), "=", ride.cost())
print(ChildSeat(BaseRide(10)).cost())
```

> 🤔 **Predict first:** `Pet(Night(BaseRide(10)))` costs 230. How much does `Night(Pet(BaseRide(10)))` cost?

```text
ride 10 km + night + pet = 230
150
```

<details markdown="1">
<summary>Check yourself</summary>

255\. Now the night rate multiplies the pet fee too: (120 + 50) × 1.5. You can swap the wrappers, but the order changes the price.

</details>

**The Pythonic way:** a decorator function adds behavior to a **function**. Here it retries when an external API fails:

```python
from functools import wraps


def retry(times):
    def decorator(func):
        @wraps(func)                            # keep the name and the docstring
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError as error:
                    print(f"attempt {attempt}: {error}")
            raise RuntimeError("no attempts left")
        return wrapper
    return decorator


calls = iter([ConnectionError("timeout"), ConnectionError("timeout"), "7 drivers nearby"])


@retry(times=3)
def free_drivers():
    result = next(calls)
    if isinstance(result, Exception):
        raise result
    return result


print(free_drivers(), "|", free_drivers.__name__)
```

```text
attempt 1: timeout
attempt 2: timeout
7 drivers nearby | free_drivers
```

## Check your understanding

<details markdown="1">
<summary>Why does <code>Night</code> hold a ride instead of inheriting from <code>BaseRide</code>?</summary>

This way it wraps anything with `cost` and `describe`: a base ride or one that is already wrapped. Inheritance would need a class for every combination.

</details>

<details markdown="1">
<summary>Can you read <code>ride.km</code> on a wrapped ride?</summary>

No, you get `AttributeError`: `Extra` passes on only `cost` and `describe`. You can delegate the rest with `__getattr__`.

</details>

<details markdown="1">
<summary>What about <code>Night(Night(BaseRide(10)))</code>?</summary>

270: the surcharge is applied twice. The pattern itself does not protect you. Check such a rule where the wrappers are put together.

</details>

<!-- links -->

## Related pages and links

- **In this book:** [Proxy pattern in Python](proxy.md) · [Adapter vs Decorator vs Proxy vs Facade](comparison.md) · [Chain of Responsibility pattern in Python](../behavioral/chain_of_responsibility.md)
- **Python Fundamentals:** [Decorator — record a successful quote](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_decorator/) · [Decorators and the missing receipt](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/)
- **News Hub (FastAPI):** [Middleware: Layers around the App](https://nikoriak.dev/news_hub/en/06_middleware_cache_jobs/middleware/)
- **Python documentation:** [decorator](https://docs.python.org/3/glossary.html#term-decorator) · [`functools`](https://docs.python.org/3/library/functools.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/decorator)
