---
title: "Decorator Pattern in Python: Example and @decorator"
description: "The Decorator pattern in Python: add behavior with wrappers, the order of wrappers, UML and how it differs from the @decorator syntax."
---

# Decorator Pattern in Python: Example and @decorator

**In short.** A decorator adds behavior to an object by wrapping it into another object with the same interface. Wrappers can be stacked, and the order matters. The `@decorator` syntax in Python is the same idea for functions: logging, a cache, retries.

A night ride costs one and a half times more. A pet in the car costs 50 UAH extra. Anna made a subclass for each case, and combined them for both together.

```python
class Ride:
    def __init__(self, km):
        self.km = km

    def cost(self):
        return self.km * 12


class PetRide(Ride):
    def cost(self):
        return super().cost() + 50


class NightRide(Ride):
    def cost(self):
        return round(super().cost() * 1.5)


class NightPetRide(NightRide, PetRide):
    pass


print(NightRide(10).cost(), PetRide(10).cost(), NightPetRide(10).cost())
```

```text
180 170 255
```

> 🤔 **Predict first:** Iryna expected 180 + 50 = 230, and got 255. Where is the order of the surcharges written? And how many classes will there be when a child seat is added?

<details markdown="1">
<summary>Check yourself</summary>

The order is hidden in the line `class NightPetRide(NightRide, PetRide)`. Three surcharges give seven combinations, that is, seven classes, and four give fifteen.

</details>

A surcharge is not really a ride. It is **put on top of** a ride. So let each one hold a ride inside, ask for its price and add its own part.

## Wrappers that can be stacked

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

Every wrapper has the same methods as the ride, so the next one does not notice the difference. This is a **decorator**. The order is now visible at the place of the call.

## The same idea for functions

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

!!! note "Two kinds of &quot;decorators&quot;"

    The Decorator pattern wraps an **object** in an object with the same interface. The `@decorator` syntax in Python wraps a **function** in a function. The idea is the same (a wrapper that adds behavior and delegates the rest), but these are different mechanisms. You can also apply `@` to a class, and you can implement the pattern without `@`.

## Decorator: roles and diagram

| Card | |
|---|---|
| **Intent** | Add responsibilities to an object dynamically by wrapping it in an object with **the same interface** |
| **Task in "Smachno + Taxi"** | The price of a ride: a base tariff, and on top of it a night surcharge, a child seat, "a pet in the car". There are dozens of combinations, and you cannot write a class for each one |
| **Participants** | `Component` (the interface: `cost()`, `describe()`); `ConcreteComponent` (the base ride); `Decorator` (holds another `Component` and has the same interface); `ConcreteDecorator` (an extra) |
| **When to use it** | behavior has to be added and combined at run time; inheritance would cause an explosion of classes |
| **When not to use it** | there is only one addition and it is permanent: put it in the class |
| **The Pythonic way** | for **functions**, `@` decorators ([Decorators](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/)): logging, caching, retries, access checks |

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

**Change one requirement.** A promo code takes off 20 UAH, but the price cannot go below 60. One wrapper or two, and in which order?

**What comes next.** A decorator wraps one object. And if you need to hide five at once: [facade](facade.md).

<!-- links -->

## Related pages and links

- **In this book:** [Proxy Pattern in Python: Cache and Access Control Example](proxy.md) · [Adapter vs Decorator vs Proxy vs Facade in Python](comparison.md) · [Chain of Responsibility Pattern in Python: Example and UML](../behavioral/chain_of_responsibility.md)
- **Python Fundamentals:** [Decorator — record a successful quote](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_decorator/) · [Decorators and the missing receipt](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/)
- **News Hub (FastAPI):** [Middleware: Layers around the App](https://nikoriak.dev/news_hub/en/06_middleware_cache_jobs/middleware/)
- **Python documentation:** [decorator](https://docs.python.org/3/glossary.html#term-decorator) · [`functools`](https://docs.python.org/3/library/functools.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/decorator)
