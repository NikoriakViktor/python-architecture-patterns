---
title: "OOP principles behind design patterns"
description: "The four pillars of OOP, encapsulating what changes, programming to an interface and composition over inheritance, with Python examples."
---

# OOP principles behind design patterns

Patterns are not a set of separate tricks. Almost every one of them applies several principles. If you know the principles, you can "derive" a pattern yourself.

## The four pillars of OOP

All patterns are built from four basic ideas of OOP (the chapters on classes, inheritance, encapsulation and `@property`). Here is each of them with one example from "Smachno + Taxi".

| Pillar | The idea | In "Smachno + Taxi" | Chapter |
|---|---|---|---|
| **Abstraction** | a model keeps only what matters *in this context* | for the dispatch office a car is its capacity and its district; for a repair shop the same car is its mileage and the date of the last service | [Classes](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) |
| **Encapsulation** | an object controls its own state and **never becomes invalid**; from outside you see only the public interface | `Money` cannot be negative; you can change the amount only through methods | [Encapsulation](https://nikoriak.dev/python-fundamentals/en/05_oop/05_encapsulation/), [`@property`](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/) |
| **Inheritance** | a new class gets the interface and the implementation of its parent | `TaxiDelivery(Delivery)` | [Inheritance](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) |
| **Polymorphism** | one call, different behavior depending on the class of the object | `delivery.fare()` for a taxi, a courier and pickup | [Polymorphism](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) |

Encapsulation is not "a getter and a setter for every field". Its goal is an **invariant**: a rule that is always true for the object.

```python
class Wallet:
    def __init__(self, balance=0):
        self._balance = balance

    @property
    def balance(self):                       # reading is allowed
        return self._balance

    def pay(self, amount):                   # changing: only through the rule
        if amount > self._balance:
            raise ValueError(f"not enough money: {self._balance} < {amount}")
        self._balance -= amount


wallet = Wallet(100)
wallet.pay(70)
try:
    wallet.pay(70)
except ValueError as error:
    print("ValueError:", error)
try:
    wallet.balance = 10**6                   # you cannot get around the rule
except AttributeError:
    print("AttributeError: the balance cannot be assigned directly")
print(wallet.balance)
```

```text
ValueError: not enough money: 30 < 70
AttributeError: the balance cannot be assigned directly
30
```

Inheritance is the strongest relationship between classes: a subclass sees all the details of its parent and breaks when they change. That is why the principles below more often recommend **composition**, and polymorphism is achieved through a shared interface (ABC, `Protocol`, duck typing) and not through deep hierarchies.

## Encapsulate what changes

Find the place in the code that changes most often (tariffs, payment methods, notification channels) and put it behind a stable interface. The rest of the code will stop changing together with it. This is the idea of Strategy, State, Bridge and Factory.

## Program to an interface, not to an implementation

The code of the dispatch office should know "there is something with a `send(text)` method", not "there is a class `TelegramBot`". Then you can replace Telegram with SMS, or with a fake in tests ([Testing with pytest](https://nikoriak.dev/python-fundamentals/en/04_program/09_pytest/)), without touching the dispatch office.

## Composition over inheritance

Inheritance is the tightest relationship between classes: a subclass depends on all the details of its parent, and you cannot change the behavior while the program is running. Composition ("has a" instead of "is a") gives you flexibility.

```python
class Car:
    def move(self):
        return "goes by road"


class Bike:
    def move(self):
        return "goes by the bike lane"


class Courier:                       # has a vehicle, is not a vehicle
    def __init__(self, name, transport):
        self.name = name
        self.transport = transport

    def deliver(self):
        return f"{self.name} {self.transport.move()}"


maria = Courier("Maria", Bike())
print(maria.deliver())
maria.transport = Car()              # switched to a car, with no new class
print(maria.deliver())
```

```text
Maria goes by the bike lane
Maria goes by road
```

With inheritance you would need the classes `BikeCourier` and `CarCourier`, and an object could not switch from one to the other.

```mermaid
classDiagram
    direction LR
    class Courier {
        +str name
        +deliver() str
    }
    class Transport {
        <<interface>>
        +move() str
    }
    Courier o-- Transport
    Transport <|.. Car
    Transport <|.. Bike
```

## What Python gives you out of the box

| Python feature | Chapter of the book | Which pattern it simplifies |
|---|---|---|
| functions are objects, closures | [First-class functions](https://nikoriak.dev/python-fundamentals/en/03_functions/04_function_objects/) | Strategy, Command, Observer, Factory |
| decorators `@` | [Decorators](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/) | Decorator, Proxy |
| generators, `__iter__` / `__next__` | [Iterators and generators](https://nikoriak.dev/python-fundamentals/en/03_functions/07_iterators_generators/), [Advanced iteration](https://nikoriak.dev/python-fundamentals/en/03_functions/09_iterators_advanced/) | Iterator |
| modules (imported only once) | [Modules and the standard library](https://nikoriak.dev/python-fundamentals/en/04_program/01_modules_stdlib/) | Singleton |
| `copy.copy` / `copy.deepcopy` | [Inheritance](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) | Prototype |
| `abc.ABC`, `typing.Protocol`, duck typing | [Inheritance](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) | all patterns with an "interface" |
| `@dataclass`, default arguments | [`@property`, dunder methods](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/) | Builder |
| `functools.singledispatch`, `match` | — | Visitor |
| context managers, `with` | [Context managers](https://nikoriak.dev/python-fundamentals/en/04_program/07_context_managers/) | Template Method, Unit of Work |

<!-- links -->

## Related pages and links

- **In this book:** [SOLID principles in Python with examples](solid.md) · [Functions instead of classes in Python patterns](functions_instead_of_classes.md) · [Strategy pattern in Python](../behavioral/strategy.md)
- **Python Fundamentals:** [Composition — combine delivery and discounts](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/) · [Encapsulation and valid order states](https://nikoriak.dev/python-fundamentals/en/05_oop/05_encapsulation/) · [Inheritance and polymorphism in delivery quotes](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html)
