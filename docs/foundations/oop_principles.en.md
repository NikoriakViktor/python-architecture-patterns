---
title: "OOP Principles in Python: Examples, Composition or Inheritance"
description: "The four OOP principles with Python examples: encapsulation, abstraction, inheritance and polymorphism, and composition instead of inheritance."
---

# OOP Principles in Python: Examples, Composition or Inheritance

In an exercise from Anna’s old notebook, Olena has 100 UAH in her Smachno wallet. Anna stores it in the simplest way, in a dictionary:

```python
wallet = {"balance": 100}

# lunch
wallet["balance"] -= 70
# dinner, in another file of the project
wallet["balance"] -= 70
print(wallet["balance"])
```

```text
-40
```

> **Predict first:** Python made no mistake, but the wallet should have refused the dinner. Where do you put the check: before the first line, before the second, or somewhere else? How many such places will there be in a year?

Anna counted out seventy hryvnias and tried to do it again.

“I’d approve either purchase of seventy on its own. Who sees the thirty left after the first one?”

> Imagine a third debit in a new file. What data must it change?

“The same balance. I’ll have the wallet check that balance before each debit. After a refusal it must still hold thirty.”

**In short.** There are four OOP principles: encapsulation, abstraction, inheritance and polymorphism. Three pieces of advice stand on them, and patterns grow from these: hide what changes; rely on an interface, not on an implementation; choose composition more often than inheritance.

## An object that protects itself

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

> **Predict first:** the second payment was rejected, and assigning the balance directly did not work either. Who is now responsible for the rule "the balance is not negative"?

Patterns are not a set of separate tricks. Almost every one of them applies several principles. If you know the principles, you can "derive" a pattern yourself.

## The four pillars of OOP

All patterns are built from four basic ideas of OOP (the chapters on classes, inheritance, encapsulation and `@property`). Here is each of them with one example from "Smachno + Taxi".

| Pillar | The idea | In "Smachno + Taxi" | Chapter |
|---|---|---|---|
| **Abstraction** | a model keeps only what matters *in this context* | for the dispatch office a car is its capacity and its district; for a repair shop the same car is its mileage and the date of the last service | [Classes](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) |
| **Encapsulation** | an object controls its own state and **never becomes invalid**; from outside you see only the public interface | `Money` cannot be negative; you can change the amount only through methods | [Encapsulation](https://nikoriak.dev/python-fundamentals/en/05_oop/05_encapsulation/), [`@property`](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/) |
| **Inheritance** | a new class gets the interface and the implementation of its parent | `TaxiDelivery(Delivery)` | [Inheritance](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) |
| **Polymorphism** | one call, different behavior depending on the class of the object | `delivery.fare()` for a taxi, a courier and pickup | [Polymorphism](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) |

Inheritance is the strongest relationship between classes: a subclass sees all the details of its parent and breaks when they change. That is why the principles below more often recommend **composition**, and polymorphism is achieved through a shared interface (ABC, `Protocol`, duck typing) and not through deep hierarchies.

## Encapsulate what changes

Find the place in the code that changes most often (tariffs, payment methods, notification channels) and put it behind a stable interface. The rest of the code will stop changing together with it. This is the idea of Strategy, State, Bridge and Factory.

> **Predict first:** in a year "Smachno" changed its tariffs three times, the notification channel twice and the way of adding up an order not once. Which of these is worth moving out, and which should be left alone?

<details markdown="1">
<summary>Check yourself</summary>

The tariffs and the notifications. Leave the order sum as it is: a layer around something that does not change only adds reading.

</details>

## Program to an interface, not to an implementation

The code of the dispatch office should know "there is something with a `send(text)` method", not "there is a class `TelegramBot`". Then you can replace Telegram with SMS, or with a fake in tests ([Testing with pytest](https://nikoriak.dev/python-fundamentals/en/04_program/09_pytest/)), without touching the dispatch office.

```python
class Telegram:
    def send(self, text):
        return f"telegram: {text}"


class Fake:                                     # for tests, without a network
    def send(self, text):
        return f"recorded: {text}"


def notify_driver(channel, order_id):           # knows only about the method send
    return channel.send(f"order {order_id}")


print(notify_driver(Telegram(), 7), "|", notify_driver(Fake(), 7))
```

```text
telegram: order 7 | recorded: order 7
```

## Composition over inheritance

Maria works as a courier on a bicycle. The first thought is `class BikeCourier(Courier)`. For a car, `CarCourier`; on foot, `WalkingCourier`.

> **Predict first:** it started to rain, and Maria moved to a car in the middle of her shift. How does a `BikeCourier` object become a `CarCourier`? And how many classes will there be if couriers can also be "ours" and "partner"?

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

The second part of the question is visible too: three kinds of transport times two kinds of couriers would give six subclasses. With composition there are five independent pieces, and a new transport adds one, not two.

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

## Check your understanding

<details markdown="1">
<summary>A class has <code>get_balance()</code> and <code>set_balance()</code> with no check at all. Is this encapsulation?</summary>

Only on the surface. Nobody protects the rule: `set_balance(-40)` works. Encapsulation begins with an invariant, not with access methods.

</details>

<details markdown="1">
<summary>When is inheritance still a good choice?</summary>

When the subclass really is its parent in every situation and keeps all its promises. The Liskov principle in the [chapter on SOLID](solid.md) gives an exact check.

</details>

<details markdown="1">
<summary>Why does <code>Fake</code> work without a common parent class with <code>Telegram</code>?</summary>

The function needs only the method `send`. In Python that is enough: what matters is what an object can do, not where it comes from.

</details>

**Change one requirement.** A wallet may go down to minus 50 UAH, but only for regular customers. Where do you write this rule so that no other file knows about it?

**What comes next.** Robert Martin gathered these ideas into five checks. Let us see how code [breaks without each of them](solid.md).

<!-- links -->

## Related pages and links

- **In this book:** [SOLID Principles in Python Explained with Examples](solid.md) · [Functions Instead of Classes in Python: Callable and partial](functions_instead_of_classes.md) · [Strategy Pattern in Python: Example Instead of if/elif](../behavioral/strategy.md)
- **Python Fundamentals:** [Composition — combine delivery and discounts](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/) · [Encapsulation and valid order states](https://nikoriak.dev/python-fundamentals/en/05_oop/05_encapsulation/) · [Inheritance and polymorphism in delivery quotes](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html)
