---
title: "Singleton Pattern in Python: Five Ways and Their Problems"
description: "Singleton in Python in five ways: a module, __new__, a decorator, a metaclass and a cache. Threads, tests and why it is often an antipattern."
---

# Singleton Pattern in Python: Five Ways and Their Problems

## Monday. Where did the sixth kit go? { #reserve }

[On Friday Maksym got her tea without lemon.](prototype.md#week) They watched two short films. After the second Anna leaned over.

“Shall we go?”

“What about the third one?”

“I want to talk to you about the second while I can still remember it.”

They talked all the way to Anna’s gate. On Monday morning Maksym sent her a photograph of a bench on their street.

*That’s how she was sitting in the film. She could see who came out of the building after all.*

Anna was about to argue when Solomiia pulled up a chair.

“Can I run a test on your machine? For some reason it only works when it’s alone.”

They went back to [the six kits and the one to keep in reserve](../foundations/four_questions.md#layers). Marta Petrivna wanted to compare two options using the same figures. Release the lot and six were available. Keep one at the warehouse and five were available. Both options were still on paper.

“I asked the agent on Friday to give everyone the same settings,” Anna said. “That way the screen and the printout would always agree. Why should I have to say how many to keep back twice?”

Solomiia ran the regular case. Six. She tried the reserve case. Five. Back to the regular case.

Five.

“You’ve deducted a kit somewhere.”

“Look at the number I’m passing in.”

Six every time. Anna ran the regular test in a fresh process. It passed. She ran both, regular first, then reserve. Both passed. She reversed the order. The second test failed.

“We could always run the regular one first,” Solomiia suggested.

Anna looked at her closely.

“Are you serious?”

“I want to hear why we shouldn’t.”

Anna underlined both calls to `available(6)`.

“Suppose I give you this line on a slip of paper. Can you tell me what you’ll get?”

“Can you?”

Anna turned the slip over.

“I’d need to know what somebody did earlier. Where on this slip does it say I have to know who was here before me?”

> Pause here. The stock count hasn’t changed. What could the previous test have left behind? How could you prove it without changing the order of the tests?

Solomiia fetched the kitchen scales. She set an empty mug on them and pressed Tare. The display read zero. She lifted the mug off and handed it to Anna.

“Weigh it.”

Anna put it back. Zero.

“You’ve already allowed for my mug. Give me a second.”

She took the mug off, zeroed the empty scales and put it back on.

“Two hundred and forty grams. Same mug both times. Where did you press Tare in the program?”

### Find the line whose effect outlived its test

Run this in normal Python mode with assertions enabled. We catch the last failure deliberately so you can also see the result of the identity check with `is`. In this exercise stock is six and the reserve is either zero or one.

```python
class Policy:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.reserve = 0
        return cls._instance


def available(stock):
    return stock - Policy().reserve


def test_regular():
    assert available(6) == 6


def test_reserve():
    Policy().reserve = 1
    assert available(6) == 5


test_regular()
test_reserve()
try:
    test_regular()
except AssertionError:
    print("expected 6, got", available(6))

print(Policy() is Policy())
```

```text
expected 6, got 5
True
```

“There.” Anna put her finger on `Policy().reserve = 1`. “I thought those parentheses got me fresh settings every time. But here the second call gives me the very same object. The test finished. The one stayed behind.”

“Shall we set it back to zero at the end?”

“What if the assertion fails before we get there? And why should the next test have to trust me to tidy up?”

She wrote `available(6, policy)` on the slip.

“For one report I want the screen and the printer to use the same rule. For two experiments I want two different rules. I said ‘one for everyone’ and never stopped to ask who everyone was.”

### Putting a name to it

**Singleton** limits the number of instances to one and provides a shared access point. Here the class stores its first instance in `_instance`. This sequential example runs in one interpreter. Another process can have its own instance.

Anna found two separate problems.

- **Hidden dependency.** The signature `available(stock)` gives no clue that the reserve rule also affects the answer. Even an immutable rule can be hidden this way.
- **Shared mutable state.** One test can change the conditions of the next. An ordinary dictionary can have the same effect if both tests receive the same dictionary and one mutates it.

### Will it work in both orders?

Run this block separately. Anna supplies the rule from outside. That’s [dependency injection](../foundations/four_questions.md#dependency). Each test sets up its own conditions.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Policy:
    reserve: int = 0


def available(stock, policy):
    return stock - policy.reserve


def test_regular():
    assert available(6, Policy()) == 6


def test_reserve():
    assert available(6, Policy(reserve=1)) == 5


for run in [(test_regular, test_reserve), (test_reserve, test_regular)]:
    for test in run:
        test()
    print("OK")
```

```text
OK
OK
```

**Test the idea.** Create one `policy = Policy(1)` and pass it to both calculations for the screen and the printout. Do you need to forbid all other instances for these two calls to share a rule? Now ask the agent to restore the old signature `available(stock)`. What would you ask before accepting the change?

### Try other settings

| Situation | What would you want to know? |
|---|---|
| Two photographers share a printer. The first printed in black and white | How would you print in colour regardless of the previous job? |
| Two communities view a rainfall map. One selects the last hour, the other the last day | What can everyone share? What belongs to each view? |
| Two cashiers on different computers sell the last seat at a short film | Will one object in each program help? Where should the booking decision happen? |

<details markdown="1">
<summary>Check your reasoning</summary>

The printer can be shared while each job specifies its own colour mode. Both maps can use the same observations while each view selects its own time window. The cashiers need an [atomic operation](../architecture/unit_of_work.md#olena) shared across both tills, such as inserting a booking with a unique constraint on the screening and seat together. Two local singletons cannot enforce that.

</details>

Anna handed the scales back to Solomiia. Maksym’s bench was still on her screen.

*Were you standing or sitting when you took that?*

A minute later a second photo arrived. From the bench a parked van blocked the doorway.

*Anna, I’m going to miss my tram now.*

*At least I know who I want to watch the second film with again.*

## From Anna’s old notebook. Two rates at Smachno

In an earlier exercise Iryna changed the rate from 12 to 14 UAH per kilometre. The basket already sees the new rate. The receipt calculation still uses the old one. Both are quoting the same unconfirmed purchase here. An issued receipt should keep the amount agreed at the time, even if today’s rate changes.

```python
class PlainSettings:
    def __init__(self):
        print("reading the file…")
        self.tariffs = {"km": 12}


basket = PlainSettings()
receipt = PlainSettings()
# the new price
basket.tariffs["km"] = 14
print("basket:", 5 * basket.tariffs["km"], "| receipt:", 5 * receipt.tariffs["km"])
```

```text
reading the file…
reading the file…
basket: 70 | receipt: 60
```

> How could the basket and receipt calculation share an agreed rate while still letting us compare it with another?

Create the settings once when preparing a quote and pass them to both functions. Below we examine the alternative where the class itself limits how many instances exist.

## A class that does not create a second object

The classic form uses `__new__`. Learn it so that you can recognize it in other people's code:

```python
class Settings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:                 # create it only once
            cls._instance = super().__new__(cls)
            cls._instance.tariffs = {"km": 12, "night": 1.5}
        return cls._instance


a = Settings()
b = Settings()
a.tariffs["km"] = 14
print(a is b, b.tariffs["km"])
```

> 🤔 **Predict first:** we change the tariff through `a`. Which tariff does `b` see?

```text
True 14
```

<details markdown="1">
<summary>Check yourself</summary>

14\. The second `Settings()` returned the same object, so `a` and `b` are two names for one set of settings.

</details>

!!! warning "Trap: `__init__` is called every time"

    `__new__` returns the same object, but after it Python calls `__init__` **every time**. If the initialization is in `__init__`, the second call overwrites the state from the first one:

```python
class Settings:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, city="Kyiv"):
        print(f"__init__({city!r})")
        self.city = city                          # ❌ overwritten on every call


a = Settings("Kyiv")
b = Settings("Lviv")
print(a is b, a.city)
```

```text
__init__('Kyiv')
__init__('Lviv')
True Lviv
```

This is why people initialize only in `__new__` (as above) or add a flag: `if getattr(self, "_initialized", False): return`. Both options are one more reason to prefer a module or `@cache`.

The Pythonic form is a module (the file `settings.py`) or a cached function:

```python
from functools import cache


@cache
def get_settings():                       # sequential calls reuse the cached result
    print("reading settings from the file…")
    return {"km": 12, "night": 1.5}


get_settings()["km"] = 14
print(get_settings()["km"], get_settings() is get_settings())
```

```text
reading settings from the file…
14 True
```

> 🤔 **Predict first:** the class got a subclass for tests. Whose instance will it get, if the parent has already been created?

## The inheritance trap

`_instance` is an attribute of the **parent** class. A subclass inherits it, so it may get the parent's instance:

```python
class Settings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


class TestSettings(Settings):
    pass


prod = Settings()
test = TestSettings()                 # we expect TestSettings…
print(type(test).__name__, test is prod)
```

```text
Settings True
```

Python found `TestSettings._instance` in the parent, so the subclass returned an object that is not its own. The cure is to store the instances separately for each class, as in the metaclass below.

## A singleton through a metaclass

A class is an object too: it is an instance of its metaclass, `type` (see [Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/)). The expression `Settings()` is a call to `type.__call__`, which in turn calls `__new__` and `__init__`. If we intercept `__call__`, we control creation from outside the class, and the class itself stays ordinary:

```python
class SingletonMeta(type):
    _instances = {}                               # separate for each class

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class Settings(metaclass=SingletonMeta):
    def __init__(self, city="Kyiv"):
        print(f"__init__({city!r})")              # runs once
        self.city = city


class TestSettings(Settings):
    pass


a, b = Settings("Kyiv"), Settings("Lviv")
t = TestSettings("test")
print(a is b, a.city, type(t).__name__, t is a)
```

```text
__init__('Kyiv')
__init__('test')
True Kyiv TestSettings False
```

Both traps are gone: `__init__` does not run again, and the subclass has its own instance. The "only one instance" logic lives in the metaclass, separate from the business logic of the class.

## Borg (Monostate): different objects, shared state

This is an alternative from Alex Martelli: let there be as many objects as you like, but all of them share **one attribute dictionary**, `__dict__`. What matters is not that there is one object (`is`), but that there is one state.

```python
class Borg:
    _shared_state = {}

    def __new__(cls, *args, **kwargs):
        obj = super().__new__(cls)            # without *args: object.__new__ does not accept them
        obj.__dict__ = cls._shared_state      # one dictionary for all instances
        return obj


class Dispatcher(Borg):
    pass


b1, b2 = Borg(), Dispatcher()
b1.shift = "night"
print(b2.shift, b1 is b2)
```

```text
night False
```

## A thread-safe singleton

The check `if cls._instance is None` followed by the creation is **check-then-act**. It is the same kind of race condition as the one with the last ticket in the chapter [on threads](https://nikoriak.dev/python-fundamentals/en/07_concurrency/02_threading/). Two threads can see `None` at the same time, and each will create its own "only" instance:

> 🤔 **Predict first:** five threads ask at the same moment: "Is there an instance yet?" How many of them hear "no"?

In this experiment a barrier holds all five workers just after they see an empty slot in `Pool`. This forces a particular race so we can reproduce it. `SafePool` uses a lock for creation. We keep the objects alive while comparing their identities.

```python
import threading
from concurrent.futures import ThreadPoolExecutor


class Pool:
    _instance = None
    _gate = threading.Barrier(5)

    def __new__(cls):
        if cls._instance is None:
            cls._gate.wait(timeout=10)
            cls._instance = super().__new__(cls)
        return cls._instance


class SafePool:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:             # quick check without the lock
            with cls._lock:
                if cls._instance is None:     # second check, now under the lock
                    cls._instance = super().__new__(cls)
        return cls._instance


for cls in (Pool, SafePool):
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(cls) for _ in range(5)]
        instances = [job.result() for job in futures]
    ids = {id(obj) for obj in instances}
    print(f"{cls.__name__}: {'one instance' if len(ids) == 1 else 'SEVERAL instances'}")
```

```text
Pool: SEVERAL instances
SafePool: one instance
```

The second check under the lock (**double-checked locking**) is needed because, while a thread was waiting for the lock, another one may have already created the instance. A module and `@cache` are simpler here: Python itself protects a module import with its own lock. For `@cache` this is not guaranteed: in a race the function may run twice, so heavy initialization from several threads also goes under a `Lock`.

## The ways to do it in Python: which one to choose

| Way | How | Advantages | Disadvantages |
|---|---|---|---|
| **Module** | an object at the top level of the file `settings.py` | the simplest, idiomatic, the import is thread-safe | created during import, even if nobody needs it |
| **`@cache` on a function** | `get_settings()` | lazy; easy to replace in tests (`get_settings.cache_clear()`, DI) | a function, not a class |
| **`__new__`** | `_instance` in the class | the classic form, easy to recognize | the `__init__` and inheritance traps, a race between threads |
| **Metaclass** | `metaclass=SingletonMeta` | clean separation; a separate instance for each class | metaclasses are hard to read |
| **Borg** | a shared `__dict__` | you can inherit from it and create as many objects as you like | `is` returns `False`, which surprises the reader |

!!! warning "Singletons and tests"

    A singleton carries state from one test to another: test A changed the tariff, and test B fails "all by itself". This is why FastAPI code gets its settings through `Depends(get_settings)`: a test can replace the dependency. This is **Dependency Injection**, the best cure for unnecessary singletons.

Refactoring from a singleton to a passed dependency is one change in the signature:

```python
from functools import cache


@cache
def get_settings():
    return {"km": 12}


def delivery_price_hidden(km):                # ❌ the dependency is hidden inside
    return km * get_settings()["km"]


def delivery_price(km, settings):             # ✅ the dependency is a parameter
    return km * settings["km"]


print(delivery_price_hidden(5))
print(delivery_price(5, get_settings()))      # in production
print(delivery_price(5, {"km": 20}))          # in a test, without any mocks
```

```text
60
60
100
```

## Singleton: roles and diagram

| Card | |
|---|---|
| **Intent** | A class has exactly **one** instance and a global point of access to it |
| **Task in "Smachno + Taxi"** | The service settings (tariffs, API keys) are read from a file once, and all parts of the program must see the same values |
| **Participants** | `Singleton` (stores the only instance and returns it instead of creating a new one) |
| **When to use it** | there really is one such resource per process: settings, a connection pool, a logger |
| **When not to use it** | almost every time you just want "to reach it easily from anywhere": this is a global variable that hides dependencies and breaks tests (the state survives between tests) |
| **The Pythonic way** | Ordinary imports under the same name reuse the module in the interpreter’s `sys.modules`. `@cache` stores a result per call key. |

**The canonical GoF structure**, with the roles named as in the books:

```mermaid
classDiagram
    class Singleton {
        -Singleton unique_instance$
        -singleton_data
        -Singleton()
        +get_instance()$ Singleton
        +singleton_operation()
    }
    Singleton --> Singleton : unique_instance
```

**In "Smachno + Taxi":**

```mermaid
classDiagram
    class Settings {
        -Settings _instance$
        +dict tariffs
        +__new__(cls) Settings
    }
    Settings --> Settings : _instance
```

## Check your understanding

<details markdown="1">
<summary>Why can a test fail although its code is correct?</summary>

An earlier test changed the shared settings, and the change outlived it. Pass the settings as a parameter, or clear the cache between tests.

</details>

<details markdown="1">
<summary>Why does <code>SafePool</code> check <code>_instance</code> twice?</summary>

The first check is fast and needs no lock. While a thread was waiting for the lock, another one may have created the object, so the check is repeated inside.

</details>

<details markdown="1">
<summary>Where do you start if the whole program really needs one value?</summary>

With a module or a function with `@cache`. You need the classic `__new__` form mainly to recognize it in other people's code.

</details>

**Change one requirement.** "Smachno" opens in Lviv with its own tariffs, and one process serves both cities. What happens to the singleton, and what happens to the `settings` parameter?

**What comes next.** Five patterns, and all of them "create something". How not to mix them up: [a comparison on one example](comparison.md).

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method vs Abstract Factory vs Builder in Python](comparison.md) · [Dependency Injection in Python: Composition Root Example](../architecture/composition_root.md) · [Flyweight Pattern in Python: Example That Saves Memory](../structural/flyweight.md)
- **Python Fundamentals:** [Dependency injection — test an SMS gateway offline](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_dependency_injection/) · [Threads — two cashiers and one last ticket](https://nikoriak.dev/python-fundamentals/en/07_concurrency/02_threading/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [`threading`](https://docs.python.org/3/library/threading.html) · [the Python data model](https://docs.python.org/3/reference/datamodel.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/singleton)
